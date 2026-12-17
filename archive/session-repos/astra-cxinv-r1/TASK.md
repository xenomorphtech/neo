# TASK — cxinv: learned inversion of the reduced-round ARX compression function

## The instance

One 64-byte message block `W[0..15]` (words `0..ROUNDS-1` uniform, the rest zero) is
compressed `ROUNDS` times from a uniform chaining value `H`:

    S = H + C_R(H, W)          (Davies–Meyer feed-forward; standard IV, K, padding)

    model input     [BOS] H (32 bytes) S (32 bytes)                  65 tokens
    model output    W[0] .. W[ROUNDS-1]  (4·ROUNDS bytes, BE)        4·ROUNDS tokens
    metric          val_bpb = bits/byte of the output given the input (uniform = 8.000)
    proof metrics   valid_rate  — greedy output W' satisfies  H + C_R(H, W') == S
                   exact_rate  — W' == W (all words)
                   word_true_rate, byte_acc, per-word bpb (diagnostics)

`ROUNDS` is the only switch; one branch/worktree per value (`cxinv/r4`, `cxinv/r8`,
`cxinv/r9`, `cxinv/r10`, …).  Model class: a GPT (nanochat-style) with the standard
next-token loss on the output positions only.

## Structure (all verified by `prepare.py`'s self-test)

1. **ROUNDS ≤ 8: unique, walk-invertible.**  With the chaining value known, every
   message word is a deterministic function of (H, S).  Backward walk (`walk_invert`
   in `prepare.py`): use `T1_t = a_{t+1} − T2_t`, the shifts `a_u=b_{u+1}=c_{u+2}=d_{u+3}`,
   `e_u=f_{u+1}=g_{u+2}=h_{u+3}`, `h_u = d_{u−4} + T1_{u−4}` (initial words for u < 4),
   `d_u = e_{u+1} − T1_u`, then `W_t = T1_t − h_t − Σ1(e_t) − Ch(e_t,f_t,g_t) − K_t`.
   A perfect model reaches exact_rate = 1 and val_bpb = 0.  The whole difficulty is
   *learning 32-bit modular arithmetic and the walk from data* — there is nothing
   under-determined to hide behind.
2. **ROUNDS = 8+k: k free 32-bit words.**  The walk stalls on exactly the d-register
   words at times 4..4+k−1; every assignment of them yields a valid preimage, so each
   instance has 2^(32k) preimages and no W word is individually determined.  The Bayes
   floor is 8·k/R bpb (R=9: 0.889, R=10: 1.600, R=12: 2.667).  A correct model must
   *choose* a consistent core and walk the rest — valid_rate is the metric.
3. **Zero skill = 8.000 bpb**, byte_acc = 1/256 = 0.0039, valid_rate ≈ 2^−256.
   Every decimal of movement in valid_rate is real inversion.

## Positive control

`cxinv/r4` (and lower) should be easy for a 5-minute transformer: if the harness
cannot push valid_rate toward 1 at 4 rounds, a failure at 8 is the harness, not the
function.
