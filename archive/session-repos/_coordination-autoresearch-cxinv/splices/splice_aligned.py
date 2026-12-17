"""Splice AlignedGPT (astra proposal: bit-aligned columns) into train.py (authoring worktree)."""
import sys
p = sys.argv[1]
s = open(p).read()

CLS = '''

class ClippedAdamW(torch.optim.AdamW):
    """AdamW with global-norm clipping at 1.0 (astra recipe)."""

    @torch.no_grad()
    def step(self, closure=None):
        torch.nn.utils.clip_grad_norm_([p for g in self.param_groups for p in g["params"]], 1.0)
        super().step(closure)


class AlignedGPT(nn.Module):
    """Bit-aligned column model.  Position i = bit significance i (LSB first).  Input channels per
    column: for each of the 16 operand words (8 H, 8 S) the bit at i and its rotated copies
    (0,6,11,25 for the Sigma1 set; 2,13,22 for Sigma0) -- a rotation becomes a wire.  Full attention
    over the 32 columns, no RoPE, no value embeddings, no causal mask: a prefix-only predictor that
    emits all R message words at once.  Readout: R bit logits per column -> (B, R, 32); each word's
    distribution is a product of per-bit Bernoullis, so its cross-entropy is the sum of its 32 bit
    cross-entropies (nats).  Targets never enter the input path."""

    ROTS = (0, 6, 11, 25, 2, 13, 22)

    def __init__(self, config):
        super().__init__()
        self.config = config
        d = config.n_embd
        self.n_out_bytes = config.sequence_len - (PREFIX_TOKENS - 1)          # = 4 * ROUNDS
        self.R = self.n_out_bytes // 4
        self.transformer = nn.ModuleDict({
            "wte": nn.Linear(16 * len(self.ROTS), d, bias=False),            # continuous bit projection
            "h": nn.ModuleList([Block(config, i) for i in range(config.n_layer)]),
        })
        self.lm_head = nn.Linear(d, self.R, bias=False)                       # R bit logits per column
        self.bit_emb = nn.Parameter(torch.zeros(32, d))
        self.resid_lambdas = nn.Parameter(torch.ones(config.n_layer))
        self.x0_lambdas = nn.Parameter(torch.zeros(config.n_layer))
        self.value_embeds = nn.ModuleDict()
        hd = d // config.n_head
        self.register_buffer("full_mask", torch.ones(32, 32, dtype=torch.bool), persistent=False)
        self.register_buffer("nope_cos", torch.ones(1, 32, 1, hd // 2, dtype=torch.bfloat16), persistent=False)
        self.register_buffer("nope_sin", torch.zeros(1, 32, 1, hd // 2, dtype=torch.bfloat16), persistent=False)

    @torch.no_grad()
    def init_weights(self):
        d = self.config.n_embd
        dev = self.lm_head.weight.device
        torch.nn.init.normal_(self.transformer.wte.weight, mean=0.0, std=d ** -0.5)
        torch.nn.init.normal_(self.bit_emb, mean=0.0, std=0.02)
        torch.nn.init.normal_(self.lm_head.weight, mean=0.0, std=0.001)
        sc = 3 ** 0.5 * d ** -0.5
        for block in self.transformer.h:
            torch.nn.init.uniform_(block.attn.c_q.weight, -sc, sc)
            torch.nn.init.uniform_(block.attn.c_k.weight, -sc, sc)
            torch.nn.init.uniform_(block.attn.c_v.weight, -sc, sc)
            torch.nn.init.zeros_(block.attn.c_proj.weight)
            torch.nn.init.uniform_(block.mlp.c_fc.weight, -sc, sc)
            torch.nn.init.zeros_(block.mlp.c_proj.weight)
        self.resid_lambdas.fill_(1.0)
        self.x0_lambdas.fill_(0.1)
        hd = d // self.config.n_head
        self.full_mask = torch.ones(32, 32, dtype=torch.bool, device=dev)        # rebuilt after to_empty()
        self.nope_cos = torch.ones(1, 32, 1, hd // 2, dtype=torch.bfloat16, device=dev)
        self.nope_sin = torch.zeros(1, 32, 1, hd // 2, dtype=torch.bfloat16, device=dev)

    def num_scaling_params(self):
        tot = sum(p.numel() for p in self.parameters())
        return {"wte": self.transformer.wte.weight.numel(), "value_embeds": 0, "lm_head": self.lm_head.weight.numel(),
                "transformer_matrices": sum(p.numel() for p in self.transformer.h.parameters()),
                "scalars": self.resid_lambdas.numel() + self.x0_lambdas.numel() + self.bit_emb.numel(), "total": tot}

    def estimate_flops(self):
        return 6 * sum(p.numel() for p in self.transformer.h.parameters()) + \
            12 * self.config.n_head * (self.config.n_embd // self.config.n_head) * 32 * self.config.n_layer

    def setup_optimizer(self, **_):
        mats = [p for n, p in self.named_parameters() if p.dim() >= 2 and "lm_head" not in n and "bit_emb" not in n]
        heads = list(self.lm_head.parameters()) + [self.bit_emb]
        groups = [
            dict(kind='adamw', params=mats, lr=0.001, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.01),
            dict(kind='adamw', params=heads, lr=0.002, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),
            dict(kind='adamw', params=[self.resid_lambdas, self.x0_lambdas], lr=0.005, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),
        ]
        opt = ClippedAdamW(groups)
        for g in opt.param_groups:
            g["initial_lr"] = g["lr"]
        return opt

    @staticmethod
    def _words(bytes_):
        """(B, n) int64 bytes -> (B, n//4) int64 words, big-endian."""
        b = bytes_.reshape(bytes_.shape[0], -1, 4)
        return (b[..., 0] << 24) | (b[..., 1] << 16) | (b[..., 2] << 8) | b[..., 3]

    @staticmethod
    def _bits(words):
        """(B, k) words -> (B, k, 32) bits, LSB first."""
        return (words[:, :, None] >> torch.arange(32, device=words.device)) & 1

    def forward(self, idx, targets=None, reduction='mean'):
        B, T = idx.size()
        P, R = PREFIX_TOKENS, self.R
        dev = idx.device
        words = torch.cat([self._words(idx[:, 1:33]), self._words(idx[:, 33:65])], 1)      # (B, 16)
        bits = self._bits(words).float() * 2 - 1                                          # (B, 16, 32) signed
        feats = torch.cat([torch.roll(bits, shifts=-r, dims=-1) for r in self.ROTS], 1)    # (B, 112, 32)
        x = self.transformer.wte(feats.transpose(1, 2)) + self.bit_emb                     # (B, 32, d)
        x = norm(x)
        x0 = x
        cos_sin = (self.nope_cos, self.nope_sin)                                         # RoPE disabled (cos=1, sin=0)
        for i, block in enumerate(self.transformer.h):
            x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0
            x = block(x, None, cos_sin, self.full_mask)
        x = norm(x)
        z = self.lm_head(x).transpose(1, 2).float()                                      # (B, R, 32) bit logits
        if targets is not None:
            wtrue = self._bits(self._words(targets[:, P - 1:])).float()                  # (B, R, 32)
            bce = F.binary_cross_entropy_with_logits(z, wtrue, reduction='none')         # (B, R, 32)
            word_loss = bce.sum(-1)                                                      # nats per word
            if reduction == 'mean':
                return word_loss.sum(-1).mean() / self.n_out_bytes                       # nats per byte
            out = torch.zeros(B, T, device=dev)
            out[:, P - 1:] = (word_loss / 4)[:, :, None].expand(B, R, 4).reshape(B, self.n_out_bytes)
            return out.reshape(-1)
        byte_bits = (torch.arange(256, device=dev)[:, None] >> torch.arange(8, device=dev)) & 1   # (256, 8)
        lp1, lp0 = F.logsigmoid(z), F.logsigmoid(-z)
        logits = torch.full((B, T, self.config.vocab_size), -1e9, device=dev)
        cols = P - 1 + 4 * torch.arange(R, device=dev)
        for j in range(4):                                                              # byte j (BE) = word bits 24-8j .. 31-8j
            idxs = 24 - 8 * j + torch.arange(8, device=dev)
            l1 = lp1[:, :, idxs][:, :, None, :]
            l0 = lp0[:, :, idxs][:, :, None, :]
            logits[:, cols + j, :256] = torch.where(byte_bits[None, None] == 1, l1, l0).sum(-1)
        return logits

'''

marker = "# ---------------------------------------------------------------------------\n# Optimizer (MuonAdamW, single GPU only)"
assert s.count(marker) == 1
s = s.replace(marker, CLS.lstrip("\n") + "\n" + marker)
assert s.count("    model = GPT(config)\n") == 1
s = s.replace("    model = GPT(config)\n", "    model = AlignedGPT(config)   # bit-aligned column model (astra proposal)\n")
s = s.replace("ASPECT_RATIO = 64       # model_dim = depth * ASPECT_RATIO", "ASPECT_RATIO = 19.2     # model_dim = depth * ASPECT_RATIO (10 x 19.2 -> 192)")
s = s.replace("DEPTH = 6               # number of transformer layers", "DEPTH = 10              # number of transformer layers")
s = s.replace("TOTAL_BATCH_SIZE = 2**14 # ~16K tokens per optimizer step (= 128 records)", "TOTAL_BATCH_SIZE = 2**14 # 128 records x 96 byte tokens = one update per batch")
s = s.replace("DEVICE_BATCH_SIZE = 64  # per-device batch size (reduce if OOM); 6 GB GPU", "DEVICE_BATCH_SIZE = 128 # per-device batch size (records); the column model is tiny")
s = s.replace("WARMUP_RATIO = 0.0      # fraction of time budget for LR warmup", "WARMUP_RATIO = 0.05     # fraction of time budget for LR warmup")
s = s.replace("WARMDOWN_RATIO = 0.5    # fraction of time budget for LR warmdown", "WARMDOWN_RATIO = 0.25   # hold to 75%, then decay")
s = s.replace("FINAL_LR_FRAC = 0.0     # final LR as fraction of initial", "FINAL_LR_FRAC = 0.1     # final LR as fraction of initial")
open(p, "w").write(s)
print("ok")
