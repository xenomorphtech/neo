"""Add an optional midpoint auxiliary head supervised on the new E-register words (astra run 2)."""
import sys
p = sys.argv[1]
s = open(p).read()

# 1. flag + import of the round-constant table
s = s.replace("from prepare import (MAX_SEQ_LEN, TIME_BUDGET, Tokenizer, make_dataloader,\n                     evaluate_bpb, evaluate_breakdown, evaluate_preimages, PREFIX_TOKENS, ROUNDS)",
              "from prepare import (MAX_SEQ_LEN, TIME_BUDGET, Tokenizer, make_dataloader,\n                     evaluate_bpb, evaluate_breakdown, evaluate_preimages, PREFIX_TOKENS, ROUNDS, _K as _KTAB)\n\nAUX_E = True   # astra run 2: supervise the new E-register words at the midpoint of the trunk")

# 2. aux head in __init__
old = "        self.lm_head = nn.Linear(d, self.R, bias=False)                       # R bit logits per column\n        self.bit_emb = nn.Parameter(torch.zeros(32, d))\n        self.resid_lambdas = nn.Parameter(torch.ones(config.n_layer))\n        self.x0_lambdas = nn.Parameter(torch.zeros(config.n_layer))\n        self.value_embeds = nn.ModuleDict()\n        hd = d // config.n_head\n        self.register_buffer(\"full_mask\""
new = "        self.lm_head = nn.Linear(d, self.R, bias=False)                       # R bit logits per column\n        self.aux_head = nn.Linear(d, self.R, bias=False)                      # midpoint E-register logits\n        self.bit_emb = nn.Parameter(torch.zeros(32, d))\n        self.resid_lambdas = nn.Parameter(torch.ones(config.n_layer))\n        self.x0_lambdas = nn.Parameter(torch.zeros(config.n_layer))\n        self.value_embeds = nn.ModuleDict()\n        self.mid = config.n_layer // 2\n        hd = d // config.n_head\n        self.register_buffer(\"full_mask\""
assert s.count(old) == 1; s = s.replace(old, new)

# 3. init of aux head + optimizer group
old = "        torch.nn.init.normal_(self.lm_head.weight, mean=0.0, std=0.001)\n        sc = 3 ** 0.5 * d ** -0.5\n        for block in self.transformer.h:\n            torch.nn.init.uniform_(block.attn.c_q.weight, -sc, sc)\n            torch.nn.init.uniform_(block.attn.c_k.weight, -sc, sc)\n            torch.nn.init.uniform_(block.attn.c_v.weight, -sc, sc)\n            torch.nn.init.zeros_(block.attn.c_proj.weight)\n            torch.nn.init.uniform_(block.mlp.c_fc.weight, -sc, sc)\n            torch.nn.init.zeros_(block.mlp.c_proj.weight)\n        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        hd = d // self.config.n_head\n        self.full_mask"
new = "        torch.nn.init.normal_(self.lm_head.weight, mean=0.0, std=0.001)\n        torch.nn.init.normal_(self.aux_head.weight, mean=0.0, std=0.001)\n        sc = 3 ** 0.5 * d ** -0.5\n        for block in self.transformer.h:\n            torch.nn.init.uniform_(block.attn.c_q.weight, -sc, sc)\n            torch.nn.init.uniform_(block.attn.c_k.weight, -sc, sc)\n            torch.nn.init.uniform_(block.attn.c_v.weight, -sc, sc)\n            torch.nn.init.zeros_(block.attn.c_proj.weight)\n            torch.nn.init.uniform_(block.mlp.c_fc.weight, -sc, sc)\n            torch.nn.init.zeros_(block.mlp.c_proj.weight)\n        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        hd = d // self.config.n_head\n        self.full_mask"
assert s.count(old) == 1; s = s.replace(old, new)
old = "        mats = [p for n, p in self.named_parameters() if p.dim() >= 2 and \"lm_head\" not in n and \"bit_emb\" not in n]\n        heads = list(self.lm_head.parameters()) + [self.bit_emb]"
new = "        mats = [p for n, p in self.named_parameters() if p.dim() >= 2 and \"lm_head\" not in n and \"aux_head\" not in n and \"bit_emb\" not in n]\n        heads = list(self.lm_head.parameters()) + list(self.aux_head.parameters()) + [self.bit_emb]"
assert s.count(old) == 1; s = s.replace(old, new)
old = "        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        hd = d // self.config.n_head\n        self.full_mask = torch.ones(32, 32, dtype=torch.bool, device=dev)"
new = "        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        self.aux_lambda = torch.tensor(0.5, device=dev)\n        hd = d // self.config.n_head\n        self.full_mask = torch.ones(32, 32, dtype=torch.bool, device=dev)"
assert s.count(old) == 1, "init_weights anchor"
s = s.replace(old, new)

# 4. E-target helper (forward rounds in int64 on the true H, W)
old = "    def forward(self, idx, targets=None, reduction='mean'):\n        B, T = idx.size()\n        P, R = PREFIX_TOKENS, self.R\n        dev = idx.device\n        words = torch.cat("
new = '''    def _e_targets(self, idx, targets):
        """New E-register words E_1..E_R as (B, R, 32) bits, from the true (H, W) by running the
        forward rounds in int64 (labels only; never on the prediction path)."""
        P, R = PREFIX_TOKENS, self.R
        Hw, Ww = self._words(idx[:, 1:33]), self._words(targets[:, P - 1:])        # (B, 8), (B, R)
        a, b, c, d, e, f, g, h = [t.clone() for t in Hw.t()]
        M = 0xFFFFFFFF
        rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & M
        Es = []
        for t in range(R):
            T1 = (h + (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) + ((e & f) ^ ((~e) & g)) + int(_KTAB[t]) + Ww[:, t]) & M
            T2 = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))
            a, b, c, d, e, f, g, h = (T1 + T2) & M, a, b, c, (d + T1) & M, e, f, g
            Es.append(e)                                                           # E_{t+1}
        return self._bits(torch.stack(Es, 1)).float()

    def forward(self, idx, targets=None, reduction='mean'):
        B, T = idx.size()
        P, R = PREFIX_TOKENS, self.R
        dev = idx.device
        words = torch.cat('''
assert s.count(old) == 1; s = s.replace(old, new)

# 5. midpoint tap + aux loss (training path only)
old = "        for i, block in enumerate(self.transformer.h):\n            x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0\n            x = block(x, None, cos_sin, self.full_mask)\n        x = norm(x)\n        z = self.lm_head(x).transpose(1, 2).float()                                      # (B, R, 32) bit logits\n        if targets is not None:\n            wtrue = self._bits(self._words(targets[:, P - 1:])).float()                  # (B, R, 32)\n            bce = F.binary_cross_entropy_with_logits(z, wtrue, reduction='none')         # (B, R, 32)\n            word_loss = bce.sum(-1)                                                      # nats per word\n            if reduction == 'mean':\n                return word_loss.sum(-1).mean() / self.n_out_bytes                       # nats per byte"
new = "        for i, block in enumerate(self.transformer.h):\n            x = self.resid_lambdas[i] * x + self.x0_lambdas[i] * x0\n            x = block(x, None, cos_sin, self.full_mask)\n            if i == self.mid:\n                z_e = self.aux_head(norm(x)).transpose(1, 2).float()                     # (B, R, 32) E logits\n        x = norm(x)\n        z = self.lm_head(x).transpose(1, 2).float()                                      # (B, R, 32) bit logits\n        if targets is not None:\n            wtrue = self._bits(self._words(targets[:, P - 1:])).float()                  # (B, R, 32)\n            bce = F.binary_cross_entropy_with_logits(z, wtrue, reduction='none')         # (B, R, 32)\n            word_loss = bce.sum(-1)                                                      # nats per word\n            if reduction == 'mean':\n                loss = word_loss.sum(-1).mean() / self.n_out_bytes                       # nats per byte\n                if AUX_E:\n                    e_true = self._e_targets(idx, targets)                               # (B, R, 32)\n                    aux = F.binary_cross_entropy_with_logits(z_e, e_true, reduction='mean')\n                    loss = loss + self.aux_lambda.to(loss.dtype) * 8.0 * aux\n                return loss"
assert s.count(old) == 1; s = s.replace(old, new)

# 6. lambda schedule attribute (set per step by the loop via a property hook; default 0.5)
old = "        self.mid = config.n_layer // 2\n"
new = "        self.mid = config.n_layer // 2\n        self.register_buffer(\"aux_lambda\", torch.tensor(0.5), persistent=False)      # 0.5 -> 0.1 over the last third (0-d CPU tensor: no recompiles)\n"
assert s.count(old) == 1; s = s.replace(old, new)

# 7. loop: anneal lambda with progress (after progress is computed)
old = "    progress = min(total_training_time / TIME_BUDGET, 1.0)\n    lrm = get_lr_multiplier(progress)"
new = "    progress = min(total_training_time / TIME_BUDGET, 1.0)\n    if hasattr(model, \"aux_lambda\"):\n        getattr(model, \"_orig_mod\", model).aux_lambda.fill_(0.5 if progress < 2.0 / 3.0 else max(0.1, 0.5 - (progress - 2.0 / 3.0) * 1.2))\n    lrm = get_lr_multiplier(progress)"
assert s.count(old) == 1; s = s.replace(old, new)
open(p, "w").write(s)
print("ok")
