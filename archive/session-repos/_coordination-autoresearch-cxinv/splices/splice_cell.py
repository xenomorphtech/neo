"""Splice the shared subtractor cell (astra round 2, Q2) into the aligned model (authoring worktree).
Applied on exp/r8-aligned (plain).  Replaces the midpoint aux head with the cell."""
import sys
p = sys.argv[1]
s = open(p).read()

CLS = '''

class SubCell(nn.Module):
    """Minimal shared 32-bit subtractor (astra round 2, Q2): three tiny MLPs and five fixed gathers.
    leaf: per-bit borrow-out logits given incoming borrow 0/1 from the bit pair (x_i, y_i);
    merge: parallel-prefix composition of the current group (high) with the adjacent lower group at
    distance d = 1,2,4,8,16; diff: difference bit from (x_i, y_i, incoming borrow probability).
    Labels come from the batch: borrow out of bits lo..i for incoming 0 (U < V) and 1 (U <= V)."""

    def __init__(self, hidden=32):
        super().__init__()
        self.leaf = nn.Sequential(nn.Linear(2, hidden), nn.SiLU(), nn.Linear(hidden, 2))
        self.merge = nn.Sequential(nn.Linear(4, hidden), nn.SiLU(), nn.Linear(hidden, 2))
        self.diff = nn.Sequential(nn.Linear(3, hidden), nn.SiLU(), nn.Linear(hidden, 1))

    def forward(self, X, Y):
        """X, Y: (N,) int64 words.  Returns diff-bit logits (N, 32) and the stage logits list."""
        i = torch.arange(32, device=X.device)
        bits = lambda U: ((U[:, None] >> i) & 1).float()
        xy = torch.stack([bits(X), bits(Y)], -1)                               # (N, 32, 2)
        z = self.leaf(xy)                                                       # (N, 32, 2)
        stages = [z]
        for d in (1, 2, 4, 8, 16):
            pr = torch.sigmoid(z)
            joined = torch.cat([pr[:, d:, :], pr[:, :-d, :]], -1)               # high group first, low group second
            z = torch.cat([z[:, :d, :], self.merge(joined)], 1)
            stages.append(z)
        out0 = torch.sigmoid(z[..., 0])                                         # borrow out of bits 0..i, incoming 0
        incoming = torch.cat([torch.zeros_like(out0[:, :1]), out0[:, :-1]], 1)
        e = self.diff(torch.cat([xy, incoming[..., None]], -1)).squeeze(-1)    # (N, 32) diff bit logits
        return e, stages

    @staticmethod
    def labels(X, Y):
        """(N,) words -> (diff bits (N,32), [stage targets (N,32,2) for widths 1,2,4,8,16,32])."""
        i = torch.arange(32, device=X.device)
        diff = ((X - Y) % (2 ** 32))
        diff_bits = ((diff[:, None] >> i) & 1).float()
        targets = []
        for k in range(6):
            w = torch.clamp(torch.full_like(i, 2 ** k), max=i + 1)             # width of the group ending at i
            lo = i + 1 - w
            mask = (torch.ones_like(i) << (i + 1 - lo)) - 1
            U = (X[:, None] >> lo) & mask
            V = (Y[:, None] >> lo) & mask
            targets.append(torch.stack([(U < V), (U <= V)], -1).float())       # (N, 32, 2)
        return diff_bits, targets

'''
marker = "# ---------------------------------------------------------------------------\n# Optimizer (MuonAdamW, single GPU only)"
assert s.count(marker) == 1
s = s.replace(marker, CLS.lstrip("\n") + "\n" + marker)

# wiring in AlignedGPT
old = "        self.lm_head = nn.Linear(d, self.R, bias=False)                       # R bit logits per column\n        self.bit_emb = nn.Parameter(torch.zeros(32, d))\n"
new = "        self.lm_head = nn.Linear(d, self.R, bias=False)                       # R bit logits per column\n        self.cell = SubCell(32)\n        self.cell_proj = nn.Linear(4, d, bias=False)                            # cell E bits (4 words) -> trunk channels\n        self.register_buffer(\"aux_lambda\", torch.tensor(0.5), persistent=False)\n        self.bit_emb = nn.Parameter(torch.zeros(32, d))\n"
assert s.count(old) == 1; s = s.replace(old, new)
old = "        for blk in self.transformer.h:                                         # no value embeddings in this model\n            blk.attn.ve_gate = None\n"
new = "        for blk in self.transformer.h:                                         # no value embeddings in this model\n            blk.attn.ve_gate = None\n        self.cell_pairs = [(7 - t) for t in range(4)]                           # R = 4: E_{t+1} = S[7-t] - H[7-t]\n"
assert s.count(old) == 1; s = s.replace(old, new)

# init: cell MLPs default init is fine; rebuild aux_lambda
old = "        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        hd = d // self.config.n_head\n        self.full_mask"
new = "        self.resid_lambdas.fill_(1.0)\n        self.x0_lambdas.fill_(0.1)\n        self.aux_lambda = torch.tensor(0.5, device=dev)\n        torch.nn.init.normal_(self.cell_proj.weight, mean=0.0, std=d ** -0.5)\n        for mod in self.cell.modules():                                          # re-init after to_empty()\n            if isinstance(mod, nn.Linear):\n                mod.reset_parameters()\n        hd = d // self.config.n_head\n        self.full_mask"
assert s.count(old) == 1; s = s.replace(old, new)

# optimizer: cell params are matrices (dim>=2) -> mats group; fine. bias params (dim 1) are not in mats!
old = "        mats = [p for n, p in self.named_parameters() if p.dim() >= 2 and \"lm_head\" not in n and \"bit_emb\" not in n]\n        heads = list(self.lm_head.parameters()) + [self.bit_emb]\n        groups = [\n            dict(kind='adamw', params=mats, lr=0.001, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.01),\n            dict(kind='adamw', params=heads, lr=0.002, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),\n            dict(kind='adamw', params=[self.resid_lambdas, self.x0_lambdas], lr=0.005, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),\n        ]"
new = "        named = dict(self.named_parameters())\n        mats = [p for n, p in named.items() if p.dim() >= 2 and \"lm_head\" not in n and \"bit_emb\" not in n]\n        heads = list(self.lm_head.parameters()) + [self.bit_emb]\n        biases = [p for n, p in named.items() if p.dim() == 1 and n.startswith(\"cell.\")]\n        groups = [\n            dict(kind='adamw', params=mats, lr=0.001, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.01),\n            dict(kind='adamw', params=heads, lr=0.002, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),\n            dict(kind='adamw', params=biases, lr=0.001, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),\n            dict(kind='adamw', params=[self.resid_lambdas, self.x0_lambdas], lr=0.005, betas=(0.9, 0.98), eps=1e-10, weight_decay=0.0),\n        ]"
assert s.count(old) == 1; s = s.replace(old, new)

# forward: run the cell on the four (S[7-t], H[7-t]) pairs, add to the input projection, losses in training
old = "        feats = torch.cat([torch.roll(bits, shifts=-r, dims=-1) for r in self.ROTS], 1)    # (B, 112, 32)\n        x = self.transformer.wte(feats.transpose(1, 2)) + self.bit_emb                     # (B, 32, d)\n"
new = "        feats = torch.cat([torch.roll(bits, shifts=-r, dims=-1) for r in self.ROTS], 1)    # (B, 112, 32)\n        Hw, Sw = words[:, :8], words[:, 8:]\n        cols = torch.tensor(self.cell_pairs, device=dev)\n        X = Sw[:, cols].reshape(-1)                                                    # (4B,)\n        Y = Hw[:, cols].reshape(-1)\n        e_cell, stages = self.cell(X, Y)                                                # (4B, 32), list of (4B, 32, 2)\n        e_feat = (2 * torch.sigmoid(e_cell) - 1).view(B, 4, 32).transpose(1, 2)          # (B, 32, 4)\n        x = self.transformer.wte(feats.transpose(1, 2)) + self.cell_proj(e_feat) + self.bit_emb\n"
assert s.count(old) == 1; s = s.replace(old, new)
old = "            if reduction == 'mean':\n                return word_loss.sum(-1).mean() / self.n_out_bytes                       # nats per byte\n"
new = "            if reduction == 'mean':\n                loss = word_loss.sum(-1).mean() / self.n_out_bytes                       # nats per byte\n                diff_bits, targets = SubCell.labels(X, Y)\n                bce_diff = F.binary_cross_entropy_with_logits(e_cell, diff_bits)\n                bce_group = sum(F.binary_cross_entropy_with_logits(zs, tg) for zs, tg in zip(stages, targets)) / len(stages)\n                loss = loss + self.aux_lambda.to(loss.dtype) * 8.0 * (bce_diff + bce_group) / 2\n                return loss\n"
assert s.count(old) == 1; s = s.replace(old, new)

# lambda annealing in the loop
old = "    progress = min(total_training_time / TIME_BUDGET, 1.0)\n    lrm = get_lr_multiplier(progress)"
new = "    progress = min(total_training_time / TIME_BUDGET, 1.0)\n    if hasattr(model, \"aux_lambda\"):\n        getattr(model, \"_orig_mod\", model).aux_lambda.fill_(0.5 if progress < 2.0 / 3.0 else max(0.1, 0.5 - (progress - 2.0 / 3.0) * 1.2))\n    lrm = get_lr_multiplier(progress)"
assert s.count(old) == 1; s = s.replace(old, new)
open(p, "w").write(s)
print("ok")
