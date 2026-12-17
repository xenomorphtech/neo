"""End-to-end demonstration of what a predictable modular offset k₂ − k₁ = Δ between the two nonces of
one BIP-327 NonceGen call gives a malicious co-signer, at reduced rounds (R-round SHA-256) and in a
small prime-order group (toygroup.py) so that the final combinatorial step is affordable.

Faithful BIP-327 algorithms (bip327.py, all official vectors at SHA-256) with two substitutions:
the hash is the R-round compression and the group has order r ≈ 2^bits.  The adversary is signer 2 of a
2-of-2 MuSig2; the victim is signer 1.

  1. Linked sessions.  For each session the adversary proposes a message m; the victim runs NonceGen.
     The adversary tests R₂·R₁⁻¹ = g^Δ for every scalar candidate Δ of the predicted word-wise offset
     (delta_pair.scalar_candidates).  Hit = linked session.
  2. Lists.  In each linked session the adversary samples its own nonce pairs (r'₁, r'₂), computes the
     public values b, R, e, and the one-nonce challenge c̃ = σ·e·(1+b)⁻¹  (σ = +1 if R has even y, −1
     otherwise).  One list per session.
  3. Target.  R* = (Π_j R₁⁽ʲ⁾)·g^{r*}, a fresh message m*, c* = hash_challenge(xbytes(R*) ‖ xbytes(Q) ‖ m*).
  4. Modular-sum step (ksum.py, Wagner tree): one c̃ per list with Σ_j c̃⁽ʲ⁾ ≡ c* (mod r).
  5. Completion.  The adversary sends the chosen aggnonce in each session; the victim returns its
     BIP-327 partial signature s⁽ʲ⁾.  The adversary forms s̃⁽ʲ⁾ = (σ·s⁽ʲ⁾ − b·Δ)(1+b)⁻¹ and checks the
     collapse  s̃⁽ʲ⁾·G = R₁⁽ʲ⁾ + c̃⁽ʲ⁾·a₁·g'·X₁  — a ONE-nonce Schnorr share whose nonce point does not
     depend on b.
  6. Unauthorised signature.  S* = Σ_j s̃⁽ʲ⁾ + r* + c*·a₂·g'·x₂ (mod r); the pair (R*, S*) verifies as a
     BIP-340 signature under the aggregate x-only key for m*, which the victim never signed.

What is NOT obtained: x₁.  The linked-session data is consistent with every candidate x₁ (every x₁
gives exactly one k₁⁽ʲ⁾ per session), so the construction yields forgeries, not the key.

Run:  python attack.py --rounds 5 --k 16          (R = 5: Δ deterministic, every session linked)
      python attack.py --rounds 6 --k 16          (R = 6: p ≈ 2⁻¹², ~2¹⁶ sessions to find 16 linked ones)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bip327 as M  # noqa: E402
import ksum  # noqa: E402  (Wagner tree + exhaustive references; archive/session-repos/e1-musig-solver)
import sha256_rounds as SR  # noqa: E402
from delta_pair import part_a, scalar_candidates  # noqa: E402
from toygroup import toy_group  # noqa: E402

RESULTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
os.makedirs(RESULTS, exist_ok=True)


def run(rounds: int, k: int, bits: int, factor: float, seed: int, max_sessions: int, log=print):
    t_start = time.time()
    rng = random.Random(seed)
    lam = None
    with toy_group(bits=bits, seed=seed) as T:
        lam = T.r.bit_length()
        M.set_hash(lambda data, R=rounds: SR.sha256_rounds(data, rounds=R))

        # --- parties ------------------------------------------------------------------------
        sk1 = rng.randrange(1, T.r).to_bytes(32, "big")          # victim
        sk2 = rng.randrange(1, T.r).to_bytes(32, "big")          # adversary
        pk1, pk2 = M.individual_pubkey(sk1), M.individual_pubkey(sk2)
        pubkeys = M.key_sort([pk1, pk2])
        order = [0, 1] if pubkeys[0] == pk1 else [1, 0]          # position of victim in pubkeys
        Q = M.key_agg(pubkeys)[0]
        aggpk = M.get_xonly_pubkey(M.key_agg(pubkeys))
        a1, a2 = M.key_agg_coeff(pubkeys, pk1), M.key_agg_coeff(pubkeys, pk2)
        g = 1 if M.has_even_y(Q) else T.r - 1
        gp = g                                            # g' = g·gacc, gacc = 1 (no tweaks)
        X1 = M.cpoint(pk1)
        x2 = int.from_bytes(sk2, "big")
        log(f"group r = {T.r} ({lam} bits); R = {rounds} rounds; k = {k} lists")

        # --- predicted offset (uniform-secret-state model, Part A) ---------------------------
        top = part_a([rounds], N=1 << 20, seed=seed)[rounds]["top"][0]
        vec = [int(x, 16) for x in top["offset_words"]]
        delta256, cands = scalar_candidates(vec)
        log(f"predicted word offset {' '.join(top['offset_words'])}  (model p = {top['p']:.3g}); "
            f"{len(cands)} scalar candidates")

        # --- 1. linked sessions ------------------------------------------------------------
        linked = []
        opened = 0
        t0 = time.time()
        while len(linked) < k and opened < max_sessions:
            opened += 1
            m = rng.randbytes(32)
            secnonce, pubnonce = M.nonce_gen_internal(rng.randbytes(32), sk1, pk1, aggpk, m, None)
            R1 = M.cpoint(pubnonce[0:33])
            R2 = M.cpoint(pubnonce[33:66])
            hit = None
            for d in cands:
                if M.point_mul(M.point_add(R2, M.point_negate(R1)), 1) == M.point_mul(T.g, d):
                    hit = d
                    break
            if hit is not None:
                linked.append({"m": m, "secnonce": secnonce, "pubnonce": pubnonce, "R1": R1, "R2": R2,
                               "delta": hit})
        p_emp = len(linked) / opened
        log(f"linked sessions: {len(linked)}/{opened} opened (p_emp = {p_emp:.4f}); {time.time()-t0:.1f}s")
        if len(linked) < k:
            M.set_hash(lambda data: hashlib.sha256(data).digest())
            return {"rounds": rounds, "k": k, "bits": bits, "linked": len(linked), "opened": opened,
                    "status": "not enough linked sessions"}

        # --- 2. lists ----------------------------------------------------------------------
        L = ksum.required_list_size(lam, k, factor)
        t0 = time.time()
        grind = 0
        for j, s in enumerate(linked):
            lst = []
            while len(lst) < L:
                r1p = rng.randrange(1, T.r)
                r2p = rng.randrange(1, T.r)
                Rp = M.cbytes(M.point_mul(T.g, r1p)) + M.cbytes(M.point_mul(T.g, r2p))
                pns = [s["pubnonce"], Rp] if order[0] == 0 else [Rp, s["pubnonce"]]
                aggnonce = M.nonce_agg(pns)
                b = int.from_bytes(M.tagged_hash("MuSig/noncecoef", aggnonce + aggpk + s["m"]), "big") % T.r
                if b == T.r - 1:
                    continue
                R_1, R_2 = M.cpoint_ext(aggnonce[0:33]), M.cpoint_ext(aggnonce[33:66])
                Rfin = M.point_add(R_1, M.point_mul(R_2, b)) or T.g
                sigma = 1 if M.has_even_y(Rfin) else T.r - 1
                e = int.from_bytes(M.tagged_hash("BIP0340/challenge", M.xbytes(Rfin) + aggpk + s["m"]),
                                   "big") % T.r
                ct = sigma * e % T.r * pow(1 + b, -1, T.r) % T.r
                lst.append((ct, r1p, r2p, aggnonce, b, sigma))
                grind += 1
            s["list"] = lst
        log(f"lists: {k} × {L} = {k*L} samples ({grind} grindings) in {time.time()-t0:.1f}s")

        # --- 3. target ------------------------------------------------------------------------
        # BIP-340 verification requires the final nonce to have even y; the adversary chooses r* so that
        # R* = (Π_j R₁⁽ʲ⁾)·g^{r*} has even parity (expected two tries).
        Rbase = None
        for s in linked:
            Rbase = M.point_add(Rbase, s["R1"])
        while True:
            rstar = rng.randrange(1, T.r)
            Rstar = M.point_add(Rbase, M.point_mul(T.g, rstar))
            if M.has_even_y(Rstar):
                break
        mstar = b"unauthorised message " + rng.randbytes(16).hex().encode()
        cstar = int.from_bytes(M.tagged_hash("BIP0340/challenge", M.xbytes(Rstar) + aggpk + mstar),
                               "big") % T.r

        # --- 4. modular-sum step --------------------------------------------------------------
        t0 = time.time()
        lists = [[ct for (ct, *_rest) in s["list"]] for s in linked]
        idx = ksum.wagner(lists, cstar, T.r)
        t_wagner = time.time() - t0
        if idx is None:
            idx = ksum.solve(lists, cstar, T.r)
        log(f"Wagner: {'solution' if idx else 'FAILURE'} in {t_wagner:.1f}s  "
            f"(Σ c̃ = {hex(sum(l[i] for l, i in zip(lists, idx)) % T.r) if idx else '-'}, c* = {hex(cstar)})")
        if idx is None:
            M.set_hash(lambda data: hashlib.sha256(data).digest())
            return {"rounds": rounds, "k": k, "bits": bits, "linked": k, "opened": opened,
                    "status": "wagner failed", "L": L}

        # --- 5. completion + collapse check -----------------------------------------------------
        stilde_sum = 0
        R1prod = None                                             # identity
        collapse_ok = 0
        for s, i in zip(linked, idx):
            ct, r1p, r2p, aggnonce, b, sigma = s["list"][i]
            psig = M.sign(bytearray(s["secnonce"]), sk1, aggnonce, pubkeys, [], [], s["m"])
            assert M.partial_sig_verify_internal(psig, s["pubnonce"], pk1, aggnonce, pubkeys, [], [], s["m"])
            st = (sigma * int.from_bytes(psig, "big") - b * s["delta"]) % T.r * pow(1 + b, -1, T.r) % T.r
            collapse_ok += int(M.point_mul(T.g, st) == M.point_add(s["R1"], M.point_mul(X1, ct * a1 % T.r * gp % T.r)))
            stilde_sum = (stilde_sum + st) % T.r
            R1prod = M.point_add(R1prod, s["R1"])
        log(f"collapse verified on {collapse_ok}/{k} genuine partial signatures:  s̃·G = R₁ + c̃·a₁·g'·X₁")

        # --- 6. unauthorised signature under the aggregate key ----------------------------------
        Sstar = (stilde_sum + rstar + cstar * a2 % T.r * gp % T.r * x2) % T.r
        sig = M.xbytes(Rstar) + Sstar.to_bytes(32, "big")
        ok = M.schnorr_verify(mstar, aggpk, sig)
        victim_key_part = M.point_add(R1prod, M.point_mul(X1, cstar * a1 % T.r * gp % T.r))
        log(f"Σ s̃·G == Π R₁ · X₁^(c* a₁ g') : {M.point_mul(T.g, stilde_sum) == victim_key_part}")
        log(f"BIP-340 verification of the unauthorised signature under the aggregate key: {ok}")
        log(f"victim key recovered? {False}  (x₁ not computable: the data is consistent with every x₁)")
        M.set_hash(lambda data: hashlib.sha256(data).digest())
        return {
            "rounds": rounds, "k": k, "bits": bits, "lam": lam, "r": str(T.r), "L": L, "grindings": grind,
            "opened": opened, "linked": k, "p_emp": p_emp, "model_p": top["p"],
            "predicted_offset": top["offset_words"], "delta256": f"{delta256:064x}",
            "candidates": len(cands), "wagner_seconds": round(t_wagner, 2),
            "collapse_ok": collapse_ok, "forgery_valid": bool(ok), "victim_key_recovered": False,
            "total_seconds": round(time.time() - t_start, 1),
            "forgery": {"m": mstar.hex(), "R": M.xbytes(Rstar).hex(), "s": f"{Sstar:064x}",
                        "aggpk": aggpk.hex()},
        }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--k", type=int, default=16)
    ap.add_argument("--bits", type=int, default=56)
    ap.add_argument("--factor", type=float, default=2.0)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--max-sessions", type=int, default=1 << 22)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    res = run(args.rounds, args.k, args.bits, args.factor, args.seed, args.max_sessions)
    out = args.out or os.path.join(RESULTS, f"attack_R{args.rounds}_k{args.k}.json")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    print("wrote", out)
