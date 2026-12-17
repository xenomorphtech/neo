"""Replace the BitOutGPT class in train.py (authoring worktree) with the leak-free two-position design."""
import re, sys
p = sys.argv[1]
s = open(p).read()
NEW = '''class BitOutGPT(GPT):
    """Byte-level prefix ([BOS] H S) and a bit-level autoregressive output.  Each output bit
    occupies TWO positions: a *query* position (constant slot code; its output logit predicts
    the bit) and a *value* position (input token = the bit; seen by later positions).  A query
    position attends to the prefix and to the value positions of EARLIER bytes only, so
      * the target never sits in the prediction position's own residual stream,
      * the byte distribution is a product of per-bit Bernoullis given the previous bytes,
      * training (teacher-forced bits) and single-pass greedy decoding see the same conditioning.
    Per-byte loss = sum of its 8 bit cross-entropies (nats per byte) = chain-rule byte CE."""

    def __init__(self, config):
        super().__init__(config)
        d = config.n_embd
        self.n_out_bytes = config.sequence_len - (PREFIX_TOKENS - 1)          # = 4 * ROUNDS
        self.n_bits = 8 * self.n_out_bytes
        self.L = PREFIX_TOKENS + 2 * self.n_bits
        self.lm_head = nn.Linear(d, 1, bias=False)                             # one logit per query position
        # children of wte so they land in the optimizer's embedding group
        self.transformer.wte.bit_emb = nn.Embedding(2, d)                      # value of an output bit
        self.transformer.wte.slot_emb = nn.Parameter(torch.zeros(8, d))        # bit slot (value positions)
        self.transformer.wte.q_emb = nn.Parameter(torch.zeros(8, d))           # bit slot (query positions)
        self.attn_mask = torch.zeros(self.L, self.L, dtype=torch.bool)

    def _build_mask(self):
        dev = self.lm_head.weight.device
        P = PREFIX_TOKENS
        pos = torch.arange(self.L, device=dev)
        is_prefix = pos < P
        is_q = (pos >= P) & ((pos - P) % 2 == 0)
        is_v = (pos >= P) & ((pos - P) % 2 == 1)
        bit = (pos - P).clamp(min=0) // 2
        byte = bit // 8
        eye = torch.eye(self.L, dtype=torch.bool, device=dev)
        m = is_prefix[:, None] & is_prefix[None, :]
        m |= is_q[:, None] & (is_prefix[None, :] | (is_v[None, :] & (byte[None, :] < byte[:, None])))
        m |= is_v[:, None] & (is_prefix[None, :] | (is_v[None, :] & (bit[None, :] < bit[:, None])) | eye)
        self.attn_mask = m

    @torch.no_grad()
    def init_weights(self):
        super().init_weights()                     # also casts wte (and its children) to bf16
        torch.nn.init.normal_(self.transformer.wte.bit_emb.weight, mean=0.0, std=1.0 / 8 ** 0.5)
        torch.nn.init.normal_(self.transformer.wte.q_emb, mean=0.0, std=1.0 / 8 ** 0.5)
        torch.nn.init.zeros_(self.transformer.wte.slot_emb)
        self._build_mask()

    def forward(self, idx, targets=None, reduction='mean'):
        B, T = idx.size()
        P, nb, nbits = PREFIX_TOKENS, self.n_out_bytes, self.n_bits
        dev = idx.device
        ar8 = torch.arange(8, device=dev)
        if targets is not None:
            bytes_out = targets[:, P - 1:]                              # teacher forcing (B, nb)
        else:
            bytes_out = torch.cat([idx[:, P:], torch.zeros(B, 1, dtype=idx.dtype, device=dev)], 1)
        bits = ((bytes_out[:, :, None] >> (7 - ar8)) & 1).reshape(B, nbits)
        ext = torch.cat([idx[:, :P], torch.stack([torch.zeros_like(bits), bits], -1).reshape(B, 2 * nbits)], 1)
        x = torch.empty(B, self.L, self.config.n_embd, device=dev, dtype=self.transformer.wte.weight.dtype)
        x[:, :P] = self.transformer.wte(idx[:, :P])
        slot = ar8.repeat(nb)                                          # (nbits,)
        x[:, P::2] = self.transformer.wte.q_emb[slot]                  # query positions
        x[:, P + 1::2] = self.transformer.wte.bit_emb(bits) + self.transformer.wte.slot_emb[slot]
        x = norm(x)
        x0 = x
        cos_sin = self.cos[:, :self.L], self.sin[:, :self.L]
        for i, block in enumerate(self.transformer.h):
            x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0
            ve = self.value_embeds[str(i)](ext) if str(i) in self.value_embeds else None
            x = block(x, ve, cos_sin, self.attn_mask)
        x = norm(x)
        z = self.lm_head(x[:, P::2]).float().squeeze(-1)               # (B, nbits) bit logits
        if targets is not None:
            bce = F.binary_cross_entropy_with_logits(z, bits.float(), reduction='none')
            byte_loss = bce.view(B, nb, 8).sum(-1)                     # nats per byte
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
start = s.index("class BitOutGPT(GPT):")
end = s.index("# ---------------------------------------------------------------------------\n# Optimizer (MuonAdamW, single GPU only)")
s = s[:start] + NEW + s[end:]
open(p, "w").write(s)
print("replaced", end - start, "chars with", len(NEW))
