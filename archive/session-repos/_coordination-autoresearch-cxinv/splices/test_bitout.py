import sys, torch
sys.path.insert(0, "/home/sdancer/autoresearch-cxinv/r4")
src = open("/home/sdancer/autoresearch-cxinv/r4/train.py").read()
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
print("L", L, "nb", nb, "mask", tuple(m.attn_mask.shape))
x = torch.randint(0, 256, (3, MAX_SEQ_LEN)); x[:, 0] = 256
y = torch.randint(0, 256, (3, MAX_SEQ_LEN)); y[:, :P - 1] = -1
ac = lambda: torch.autocast(device_type="cpu", dtype=torch.bfloat16)
with ac(): loss = m(x, y)
with ac(): ln = m(x, y, reduction="none")
with ac(): logits = m(x)
print("loss", float(loss), "none", tuple(ln.shape), "logits", tuple(logits.shape))
mk = m.attn_mask
row = mk[P]  # first bit position (byte 0, bit 0)
print("bit pos sees prefix:", bool(row[:P].all()), "| same-byte bits:", row[P:P + 8].tolist(), "| later bytes:", int(row[P + 8:].sum()))
row2 = mk[P + 8]  # byte 1, bit 0
print("byte1 sees byte0 bits:", bool(row2[P:P + 8].all()), "| byte1 own bits:", row2[P + 8:P + 16].tolist())
rowp = mk[P - 1]
print("prefix pos sees bits:", int(rowp[P:].sum()), "| prefix sees prefix:", bool(rowp[:P].all()))
# consistency: decode-path log-prob of the true bytes == -per-byte training loss
x2 = x.clone(); x2[:, P:] = y[:, P - 1:-1]
with ac(): bl = m(x2, y, reduction="none").view(3, MAX_SEQ_LEN)[:, P - 1:]
with ac(): lg = m(x2)
true_lp = lg[:, P - 1:, :].gather(-1, y[:, P - 1:, None]).squeeze(-1)
print("max |logp - (-loss)| over all output bytes:", float((true_lp + bl).abs().max()))
# gradient flows
with ac(): loss = m(x, y)
loss.backward()
print("grads ok:", all(p.grad is not None for n, p in m.named_parameters() if p.requires_grad and "bit_mask" not in n))
