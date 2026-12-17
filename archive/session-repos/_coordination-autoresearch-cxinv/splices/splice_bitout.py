"""Splice BitOutGPT into train.py on the current branch (bit-level AR output)."""
import sys
p = sys.argv[1]
s = open(p).read()

CLS = '''

class BitOutGPT(GPT):
    """Byte-level prefix ([BOS] H S) and a bit-level autoregressive output: each output byte
    is 8 bit positions (MSB first).  Bits of the same byte do not attend to each other, so the
    byte distribution is a product of per-bit Bernoullis conditioned on the previous bytes:
    (a) training gets a per-bit cross-entropy signal before any byte is exact, and (b) one
    forward yields every byte's logits for greedy decoding.  The per-byte loss is the sum of
    its 8 bit cross-entropies (nats per byte) -- exactly the chain-rule byte cross-entropy."""

    def __init__(self, config):
        super().__init__(config)
        d = config.n_embd
        self.n_out_bytes = config.sequence_len - (PREFIX_TOKENS - 1)          # = 4 * ROUNDS
        self.L = PREFIX_TOKENS + 8 * self.n_out_bytes
        self.lm_head = nn.Linear(d, 1, bias=False)                        # one logit per bit position
        # children of wte so they land in the optimizer's embedding group
        self.transformer.wte.bit_emb = nn.Embedding(2, d)                 # value of an output bit
        self.transformer.wte.slot_emb = nn.Parameter(torch.zeros(8, d))   # bit slot within the byte
        self.attn_mask = torch.zeros(self.L, self.L, dtype=torch.bool)

    def _build_mask(self):
        dev = self.lm_head.weight.device
        pos = torch.arange(self.L, device=dev)
        is_bit = pos >= PREFIX_TOKENS
        byte_idx = (pos - PREFIX_TOKENS).clamp(min=0) // 8
        eye = torch.eye(self.L, dtype=torch.bool, device=dev)
        mask = (~is_bit[:, None] & ~is_bit[None, :]) | \\
               (is_bit[:, None] & (~is_bit[None, :] | (byte_idx[None, :] < byte_idx[:, None]) | eye))
        self.attn_mask = mask

    @torch.no_grad()
    def init_weights(self):
        super().init_weights()                     # also casts wte (and its children) to bf16
        torch.nn.init.normal_(self.transformer.wte.bit_emb.weight, mean=0.0, std=1.0 / 8 ** 0.5)
        torch.nn.init.zeros_(self.transformer.wte.slot_emb)
        self._build_mask()

    def forward(self, idx, targets=None, reduction='mean'):
        B, T = idx.size()
        P, nb = PREFIX_TOKENS, self.n_out_bytes
        dev = idx.device
        ar8 = torch.arange(8, device=dev)
        if targets is not None:
            bytes_out = targets[:, P - 1:]                              # teacher forcing (B, nb)
        else:
            bytes_out = torch.cat([idx[:, P:], torch.zeros(B, 1, dtype=idx.dtype, device=dev)], 1)
        bits = ((bytes_out[:, :, None] >> (7 - ar8)) & 1).reshape(B, nb * 8)
        ext = torch.cat([idx[:, :P], bits], 1)                          # ids for the value embeddings
        x = torch.empty(B, self.L, self.config.n_embd, device=dev, dtype=self.transformer.wte.weight.dtype)
        x[:, :P] = self.transformer.wte(idx[:, :P])
        x[:, P:] = self.transformer.wte.bit_emb(bits) + self.transformer.wte.slot_emb[ar8].repeat(nb, 1)
        x = norm(x)
        x0 = x
        cos_sin = self.cos[:, :self.L], self.sin[:, :self.L]
        for i, block in enumerate(self.transformer.h):
            x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0
            ve = self.value_embeds[str(i)](ext) if str(i) in self.value_embeds else None
            x = block(x, ve, cos_sin, self.attn_mask)
        x = norm(x)
        z = self.lm_head(x[:, P:]).float().squeeze(-1)                  # (B, 8nb) bit logits
        if targets is not None:
            bce = F.binary_cross_entropy_with_logits(z, bits.float(), reduction='none')
            byte_loss = bce.view(B, nb, 8).sum(-1)                      # nats per byte
            if reduction == 'mean':
                return byte_loss.mean()
            out = torch.zeros(B, T, device=dev)
            out[:, P - 1:] = byte_loss
            return out.reshape(-1)
        byte_bits = (torch.arange(256, device=dev)[:, None] >> (7 - ar8)) & 1          # (256, 8)
        lp1 = F.logsigmoid(z).view(B, nb, 1, 8)
        lp0 = F.logsigmoid(-z).view(B, nb, 1, 8)
        lp = torch.where(byte_bits[None, None, :, :] == 1, lp1, lp0).sum(-1)           # (B, nb, 256)
        logits = torch.full((B, T, self.config.vocab_size), -1e9, device=dev)
        logits[:, P - 1:, :256] = lp
        return logits

'''

marker = "# ---------------------------------------------------------------------------\n# Optimizer (MuonAdamW, single GPU only)"
assert s.count(marker) == 1
s = s.replace(marker, CLS.lstrip("\n") + "\n" + marker)
assert s.count("    model = GPT(config)\n") == 1
s = s.replace("    model = GPT(config)\n", "    model = BitOutGPT(config)   # bit-level AR output\n")
s = s.replace("TOTAL_BATCH_SIZE = 2**14 # ~16K tokens per optimizer step (= 128 records)",
              "TOTAL_BATCH_SIZE = 2**13 # ~64 instances per optimizer step (bit-level sequences are 3.3x longer)")
s = s.replace("DEVICE_BATCH_SIZE = 64  # per-device batch size (reduce if OOM); 6 GB GPU",
              "DEVICE_BATCH_SIZE = 32  # per-device batch size (reduce if OOM); 6 GB GPU")
s = s.replace("from prepare import (MAX_SEQ_LEN, TIME_BUDGET, Tokenizer, make_dataloader,\n                     evaluate_bpb, evaluate_breakdown, evaluate_preimages, PREFIX_TOKENS, ROUNDS)",
              "from prepare import (MAX_SEQ_LEN, TIME_BUDGET, Tokenizer, make_dataloader,\n                     evaluate_bpb, evaluate_breakdown, evaluate_preimages, PREFIX_TOKENS, ROUNDS)\n\nBIT_OUT = True  # use BitOutGPT (bit-level autoregressive output)")
s = s.replace("    model = BitOutGPT(config)   # bit-level AR output\n", "    model = BitOutGPT(config) if BIT_OUT else GPT(config)\n")
open(p, "w").write(s)
print("ok")
