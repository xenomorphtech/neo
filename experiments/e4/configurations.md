# E4 — Deployed configurations: which model statement is live where

Sources (all read on 2026-12-16 from the primary text; file:line given):
* **BIP-340** `archive/bip-0340.mediawiki` lines 145–161 (Default Signing; aux discussion).
* **BIP-327** `~/.hermes/cache/scratch/bip-0327.mediawiki` lines 364–390 (NonceGen), 580–600 (modifications).
* **libsecp256k1** `include/secp256k1_schnorrsig.h` lines 108–125 (`secp256k1_schnorrsig_sign32`).

Preconditions named in phase 2/3: **P-rep** = repeated or deterministic aux (`Δh = 0` between two
signatures of one key); **P-tweak** = small additive tweak of the signing key (`δ = 2^j`-shaped, public);
**P-pad** = signing a message and its pad-extension; **P-pair** = two nonces from one `NonceGen` call
 differing in one byte (BIP-327 by construction); **P-msg** = attacker-chosen messages to sign (E1).

| Implementation / mode | what `a` is | P-rep | P-tweak | P-pad | P-pair | P-msg | live reduction and cost |
|---|---|---|---|---|---|---|---|---|
| BIP-340 default, fresh 32-byte `a` (recommended) | fresh RNG | no | depends on key derivation | if the adversary chooses both messages | no | usually yes (signer signs attacker-supplied messages) | D3 R1 only if a pad-extension pair is signed; E1's chosen-message setting; both at the 64-round floor (nothing measurable). |
| BIP-340 with `a = 0^32` (explicitly allowed, line 161) | constant | **yes** | as above | as above | no | as above | D4 small-tweak weight-1 difference becomes live **if** the key is tweaked; D3 R1 live on pad-extension. Both absorbed at R ≤ 7 (D4 floor) / R = 3 (D3). |
| BIP-340 with counter `a` (allowed, line 161) | counter | no (non-repeating) | as above | as above | no | as above | P-rep not met; T6/D7.1 cover the deterministic case fully. |
| libsecp256k1 `secp256k1_schnorrsig_sign32(..., NULL)` | `NULL` ≡ all-zero (header lines 113–115) | **yes** | as above | as above | no | as above | same row as `a = 0^32`: the reference library makes deterministic mode a one-argument choice. |
| BIP-32 unhardened / BIP-86 / Taproot tweaks | any `a` | as signer | **no**: tweak = HMAC/`hash_TapTweak` output, full 256-bit, `E[wt((d+δ)⊕d) ≈ 128]`, and `d+δ ≥ n` for ≈ 90 % of keys (REPORT §9) | as signer | n/a | as signer | D4's weight-1 family is *not* reachable through deployed derivations; only a "key + small counter" derivation would create it. |
| MuSig2 `NonceGen` (BIP-327 lines 364–390) | fresh RNG, XOR-masked with `sk` (line 373, same construction as BIP-340 line 150) | per-session | n/a | n/a | **by construction**: `k₁, k₂` share the first two hash blocks and differ in the last byte `i−1 ∈ {0,1}` (line 384); the attacker influences `m`, `extra_in`, hence the position of that byte in the final block | if the signer signs attacker-chosen messages | **E1 layout C**: secret uniform state, related final blocks, output offset predictable with probability p ⇒ correlation inside `s = k₁ + b·k₂`; cost = p (E1 search in progress). |
| MuSig2 `CounterNonceGen` (lines 591–595) | atomic counter, `sk` mandatory | per-session | n/a | n/a | as above | as above | same as `NonceGen` for P-pair. |
| MuSig2 `DeterministicSign` (lines 596–599) | none; requires `aggothernonce` | **yes** (per `aggothernonce`, last signer only) | n/a | n/a | as above | as above | P-rep met modulo the aggregate nonce; T6 applies to the `rand` input; P-pair unchanged. |

Reading:

1. **The one precondition that is met by construction in a deployed scheme is P-pair (MuSig2).** It is not
   a hypothesis about how the signer is used; it is the specification. E1 layout C is therefore the only
   phase-3 question whose answer applies unconditionally to a deployed configuration.
2. **P-rep is met whenever a signer uses the explicitly allowed deterministic mode** (`a = 0^32`, or
   `NULL` in libsecp256k1). In that mode the BIP's own security argument (T6, D7.1) is the live
   statement, and D4's tweak difference becomes live *if* the key is also tweaked — which deployed
   derivations do not do with small δ.
3. **P-tweak is not met by any deployed derivation** (BIP-32 HMAC output, Taproot `hash_TapTweak`): full-width
   tweaks give weight ≈ 128 and wrap for ≈ 90 % of keys (REPORT §9). D4's weight-1 finding applies to a
   "key + small counter" derivation, which is a design possibility, not a deployed one.
4. **P-pad is met only if an adversary can make a signer sign both `m` and `m ‖ pad(m) ‖ w`** — unusual,
   and harmless at 64 rounds (D3 Lemma 11: continuation map affine only to R = 3).
5. **P-msg is the normal case** (signers sign what it is asked to sign): E1 is the right direction, and its
   cost, whatever the search returns, is the honest number for every deployed row.

Design note (as it would appear in a "Security considerations" paragraph; no recommendation beyond the
results):

> *Related keys.* If the same secret key is normalised and also used under an additive tweak `δ` of low Hamming-run shape (e.g. `δ = 2^j`), with the same auxiliary randomness, the two nonce-hash inputs differ by an XOR difference of expected weight 2 in one word with probability ½. The random-oracle model makes the two nonces independent regardless; in the real construction every statistic loses this difference after seven rounds of compression (REPORT §9, §11). Deployed derivations (BIP-32, Taproot) produce full-width tweaks, for which no low-weight difference arises.
>
> *Continuation.* Signing both `m` and `m ‖ pad(m) ‖ w` makes the second nonce a public deterministic function of the first (REPORT §10, R1). The random-oracle model has no such identity (`Neo/Continuity.lean`); the identity becomes unexploitable after three rounds of the continuation block (REPORT §10, Lemma 11).
>
> *MuSig2.* The two nonces of one signer are outputs of one hash on inputs differing in one byte. Their independence is an assumption of the MuSig2 proof; it holds for the real hash if the compression behaves as a PRF under one-block related-message queries from a uniform state (E1, reduction in progress).
