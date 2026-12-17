import sys, torch
wd = sys.argv[1]
sys.path.insert(0, wd)
src = open(f"{wd}/train.py").read()
cut = src.index("# ---------------------------------------------------------------------------\n# Setup: tokenizer, model, optimizer, dataloader")
ns = {}
exec(compile(src[:cut], "train_head.py", "exec"), ns)
AlignedGPT, GPTConfig = ns["AlignedGPT"], ns["GPTConfig"]
from prepare import MAX_SEQ_LEN, PREFIX_TOKENS, ROUNDS
cfg = GPTConfig(sequence_len=MAX_SEQ_LEN, vocab_size=260, n_layer=10, n_head=3, n_kv_head=3, n_embd=192)
torch.manual_seed(0)
with torch.device("meta"):
    m = AlignedGPT(cfg)
m.to_empty(device="cpu")
m.init_weights()
P, nb, R = PREFIX_TOKENS, m.n_out_bytes, m.R
print(f"ROUNDS={ROUNDS} R={R} nb={nb} params={sum(p.numel() for p in m.parameters()):,}")
# word/bit mapping
w = m._words(torch.tensor([[1, 2, 3, 4]])); print("words(01020304) =", hex(int(w[0, 0])))
b = m._bits(w)[0, 0]; print("bit0..7 =", b[:8].tolist(), "(LSB byte 0x04 -> bit2 set)", "bit8..15 =", b[8:16].tolist(), "(0x03 -> bits 0,1 set)")
x = torch.randint(0, 256, (3, MAX_SEQ_LEN)); x[:, 0] = 256
y = torch.randint(0, 256, (3, MAX_SEQ_LEN)); y[:, :P - 1] = -1
ac = lambda: torch.autocast(device_type="cpu", dtype=torch.bfloat16)
with ac(): loss = m(x, y)
with ac(): ln = m(x, y, reduction="none")
with ac(): logits = m(x)
print("loss nats/byte", round(float(loss), 4), "->", round(float(loss) / torch.log(torch.tensor(2.0)).item(), 4), "bits; none", tuple(ln.shape), "logits", tuple(logits.shape))
lp = logits[:, P - 1:, :].gather(-1, y[:, P - 1:, None]).squeeze(-1)
print("max |logp + byte loss| =", round(float((lp + ln.view(3, MAX_SEQ_LEN)[:, P - 1:]).abs().max()), 5))
opt = m.setup_optimizer()
print("param groups:", [(g["kind"], g["lr"], len(g["params"])) for g in opt.param_groups], "all covered:", sum(len(g["params"]) for g in opt.param_groups) == len(list(m.parameters())))
with ac(): loss = m(x, y)
loss.backward()
print("grads ok:", all(p.grad is not None for p in m.parameters()))
print("no-grad params:", [n for n, p in m.named_parameters() if p.grad is None])
# aux E-target check: last new E word == e-register of (S - H) = S[4] - H[4] mod 2^32
if hasattr(m, "_e_targets"):
    with torch.no_grad():
        e_bits = m._e_targets(x, y)                      # (B, R, 32)
        e_last = (e_bits[:, -1, :] * (2 ** torch.arange(32))).sum(-1)
        Hw, Sw = m._words(x[:, 1:33]), m._words(x[:, 33:65])
        want = (Sw[:, 4] - Hw[:, 4]) % 2**32
        print("E_R == S[4]-H[4]:", bool(torch.equal(e_last, want)))
    with ac(): loss = m(x, y)
    print("loss with aux (nats/byte):", round(float(loss), 4))
if hasattr(m, "_e_targets"):
    from prepare import load_pool
    seq = load_pool("val")[:3]
    xr = torch.from_numpy(seq[:, :-1].astype(np.int64)) if False else torch.from_numpy(seq[:, :-1].astype("int64"))
    yr = torch.from_numpy(seq[:, 1:].astype("int64")); yr[:, :P - 1] = -1
    with torch.no_grad():
        e_bits = m._e_targets(xr, yr)
        e_last = (e_bits[:, -1, :].double() * (2.0 ** torch.arange(32))).sum(-1).long()
        Hw, Sw = m._words(xr[:, 1:33]), m._words(xr[:, 33:65])
        want = (Sw[:, 4] - Hw[:, 4]) % 2**32
        print("REAL instances: E_R == S[4]-H[4]:", bool(torch.equal(e_last, want)), "| first E word of round 0 vs walk: n/a")
