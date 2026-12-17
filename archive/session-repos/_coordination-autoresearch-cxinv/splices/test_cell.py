import sys, torch, torch.nn.functional as F
wd = sys.argv[1]
sys.path.insert(0, wd)
src = open(f"{wd}/train.py").read()
cut = src.index("# ---------------------------------------------------------------------------\n# Setup: tokenizer, model, optimizer, dataloader")
ns = {}
exec(compile(src[:cut], "train_head.py", "exec"), ns)
SubCell = ns["SubCell"]
torch.manual_seed(0)
cell = SubCell(32)
opt = torch.optim.AdamW(cell.parameters(), lr=2e-3)
N = 4096
i = torch.arange(32)
for step in range(1, 1501):
    X = torch.randint(0, 2**32, (N,), dtype=torch.int64)
    Y = torch.randint(0, 2**32, (N,), dtype=torch.int64)
    e, stages = cell(X, Y)
    diff_bits, targets = SubCell.labels(X, Y)
    loss = F.binary_cross_entropy_with_logits(e, diff_bits) + sum(F.binary_cross_entropy_with_logits(z, t) for z, t in zip(stages, targets)) / 6
    opt.zero_grad(); loss.backward(); opt.step()
    if step in (100, 300, 600, 1000, 1500):
        with torch.no_grad():
            X = torch.randint(0, 2**32, (4096,), dtype=torch.int64); Y = torch.randint(0, 2**32, (4096,), dtype=torch.int64)
            e, _ = cell(X, Y); db, _ = SubCell.labels(X, Y)
            acc = ((e > 0).float() == db).float().mean(0)           # per-bit accuracy (32,)
            exact = ((e > 0).float() == db).all(1).float().mean()
            print(f"step {step:4d}: loss {loss.item():.4f}  bit acc lo8 {acc[:8].mean():.4f} mid8 {acc[8:16].mean():.4f} hi16 {acc[16:].mean():.4f}  exact-word {exact.item():.4f}")
