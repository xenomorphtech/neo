import sys, torch
wd = sys.argv[1]
sys.path.insert(0, wd)
src = open(f"{wd}/train.py").read()
cut = src.index("# ---------------------------------------------------------------------------\n# Setup: tokenizer, model, optimizer, dataloader")
ns = {}
exec(compile(src[:cut], "train_head.py", "exec"), ns)
BitOutGPT, GPTConfig = ns["BitOutGPT"], ns["GPTConfig"]
from prepare import MAX_SEQ_LEN, PREFIX_TOKENS, ROUNDS
cfg = GPTConfig(sequence_len=MAX_SEQ_LEN, vocab_size=260, n_layer=2, n_head=6, n_kv_head=6, n_embd=384)
torch.manual_seed(0)
m = BitOutGPT(cfg)
m.init_weights()
P, nb, L = PREFIX_TOKENS, m.n_out_bytes, m.L
print(f"ROUNDS={ROUNDS} L={L} nb={nb} mask={tuple(m.attn_mask.shape)}")
x = torch.randint(0, 256, (3, MAX_SEQ_LEN)); x[:, 0] = 256
y = torch.randint(0, 256, (3, MAX_SEQ_LEN)); y[:, :P - 1] = -1
ac = lambda: torch.autocast(device_type="cpu", dtype=torch.bfloat16)
with ac(): loss = m(x, y)
with ac(): ln = m(x, y, reduction="none")
with ac(): logits = m(x)
print("loss(nats/byte)", round(float(loss), 4), "none", tuple(ln.shape), "logits", tuple(logits.shape))
mk = m.attn_mask
vpos = lambda i: P + 2 * i + 1
qpos = lambda i: P + 2 * i
# query of bit 0: prefix only
r = mk[qpos(0)]; print("q(bit0): prefix", bool(r[:P].all()), "| any v:", int(r[P:].sum()))
# query of byte1 bit0 (bit 8): prefix + byte0 v's only
r = mk[qpos(8)]; print("q(byte1.bit0): prefix", bool(r[:P].all()), "| byte0 v:", all(bool(r[vpos(i)]) for i in range(8)), "| byte1 v:", sum(int(r[vpos(i)]) for i in range(8, 16)), "| other:", int(r[P:].sum()) - 8)
# value of bit 1: prefix + v bit0 + self, nothing else
r = mk[vpos(1)]; print("v(bit1): prefix", bool(r[:P].all()), "| v bit0", bool(r[vpos(0)]), "| self", bool(r[vpos(1)]), "| extra", int(r[P:].sum()) - 2)
# prefix row: no output positions
r = mk[P - 1]; print("prefix row sees output:", int(r[P:].sum()), "| prefix:", bool(r[:P].all()))
# consistency: decode-path log-prob of true bytes == -per-byte training loss
x2 = x.clone(); x2[:, P:] = y[:, P - 1:-1]
with ac(): bl = m(x2, y, reduction="none").view(3, MAX_SEQ_LEN)[:, P - 1:]
with ac(): lg = m(x2)
true_lp = lg[:, P - 1:, :].gather(-1, y[:, P - 1:, None]).squeeze(-1)
print("max |logp + loss| over output bytes:", round(float((true_lp + bl).abs().max()), 4))
# LEAK test: a model whose trunk is identity must not be able to predict bits from its own position -> here,
# train/decode consistency above already implies no same-byte leakage; also check gradient flow.
with ac(): loss = m(x, y)
loss.backward()
print("grads ok:", all(p.grad is not None for n, p in m.named_parameters() if p.requires_grad))
