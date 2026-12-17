# Theory task: what a low-entropy mask leaves visible in the first modular sums when it is combined by XOR instead of concatenation

You are a mathematician writing exact derivations with exhaustive small-width checks. Work only
inside this git repository; read only files in it: `arxw.py` (width-parameterised ARX map,
`--selftest`), `WIDTH.md`. Web search is allowed; phrase queries as pure mathematics or author names
("xor then modular addition signed difference", "carry chain transfer matrix", "Lipmaa Moriai"),
never with application or product names. Interpreter: `/home/sdancer/neo/.venv/bin/python`. Commit as
you go. Deliverables: `DERIVATION.md`, `interface.py`, `results/*.json`. Budget: 60 minutes. Nothing
longer than ~5 s in the foreground.

## Object
One ARX round (arxw) on a state `S` with a block whose first eight words are formed in one of three
ways from a fixed public value `D ∈ (Z/2^u)^8` and a second value `H ∈ (Z/2^u)^8`:
- **X-composition:** `t = D ⊕ H`;
- **C-composition:** `t = D` and `H` is appended elsewhere (not read by the round);
- **M-composition:** `t = D ⊕ H` where `H` is itself the output of a two-layer iterated map on `D`
  (`H = C(C(IV, (D ⊕ opad) ‖ …) , …)` — the prefix/suffix form; specify it as
  `H = compress(compress(IV, D ⊕ opad, R), ipad_word_repeated, R)` with public constants `opad`,
  `ipad`).
The first modular sums that read `t` are `t1 = h + Σ1(e) + Ch(e,f,g) + K + t_0` and
`t2 = Σ0(a) + Maj(a,b,c)`, then `a' = t1 + t2`, `e' = d + t1`.

`H` comes from a family: (i) uniform; (ii) a counter `H = enc(c)` with `c` on `2^s` values; (iii) a
repeated value; (iv) the image of a uniform `D` under the normalisation `D ↦ (n − D)` with `n` a
public odd modulus (the additive-inverse map).

## Tasks
1. **Single-addend law.** For a modular addition `x + y` with `x` replaced by `x ⊕ δ`: prove
   `(x ⊕ δ) − x = Σ_{i ∈ supp δ} (1 − 2 x_i)·2^i`, that the sign bits are independent fair coins for
   uniform `x`, and give the distribution's support, `P₂` and top-1 mass as functions of `δ`
   (`2^wt(δ)` equiprobable values). Then for a sum of several addends: the signed offset is the sum of
   the per-addend offsets — state the exact condition under which the sign bits of different addends
   stay independent (they are bits of different words) and when they do not (same word read twice:
   `Σ1(e)` and `Ch(e,f,g)` both read `e`).
2. **Through one round.** For X-composition with `H` uniform: `t` is uniform, the joint law of
   `(t_0, carry chain of t1)` is the uniform one — prove. For the low-entropy families (ii)–(iv):
   the exact distribution of `(t1, t2, a', e')` offsets or values relative to the uniform-`H`
   reference, as a function of the family: which structure of `H` is visible in the sums (e.g. for a
   counter: the set of `t` values has size `2^s`; the sums' distribution is supported on `2^s·(carry
   randomness)` points — count them exactly).
3. **The normalisation map.** For `H = (n − D)` with `n` a public odd `8u`-bit modulus and `D`
   uniform: the XOR change `D ⊕ (n − D)` has expected weight ≈ `6u` (at u = 32: ≈ 191.5); derive the
   exact carry-chain law of `(n − D)` per word (the transfer matrix), then the exact signed offset of
   the round-0 sums through the sign-bit law of Task 1 with `δ = D ⊕ (n − D)`: its support size, top-1
   mass, and the per-word structure. Compare with C-composition (where `t = D` is unchanged and the
   difference lives in the unread part) and M-composition.
4. **Exact at small width.** Implement `interface.py`: for `u = 4, 5` (and `u = 6` by class counting
   if affordable) enumerate exhaustively the joint law of `(a', e')` for the three compositions and
   the four families; report total variation between compositions at the same family, and between
   each family and the uniform-`H` reference. Width-32 by sampling `2^20` for the sampled rows.
5. **Statement.** Write the exact statement of when the X-composition is inert (the output law
   depends on `H` only through the law of `t`) and when it is not, as a theorem with the family as
   hypothesis; and the Lean-ready formulation.

Label every number exact / sampled. No application or product names anywhere in the repository.
