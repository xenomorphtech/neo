"""E1 task 0: where the per-nonce index byte of BIP-327 (MuSig2) / BIP-445 (FROST) NonceGen lands
in the SHA-256 block structure of hash_MuSig/nonce.

NonceGen (BIP-327):  rand = sk XOR hash_MuSig/aux(rand')   (rand' fresh per session)
   k_i = int(hash_MuSig/nonce(rand || b1(len pk) || pk || b1(len aggpk) || aggpk || m_prefixed
                              || b4(len extra_in) || extra_in || b1(i-1))) mod n,  i = 1, 2
So k_1, k_2 are the same tagged hash on inputs differing in ONE BIT of the final data byte
(0x00 vs 0x01), processed from a chaining value that is secret and fresh (block 1 holds rand).
Every other word of every block is public; the 15 non-difference words of the last block and the
position of the difference (offset 0..55 via len(extra_in)) are attacker-influenceable.

Run: python3 -I layouts.py   -- checks the spec-derived NonceGen against the first two official
vectors (bip-0327/vectors/nonce_gen_vectors.json) and prints the block/word/bit of the index byte.
"""
import hashlib

N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141


def tagged(tag: str, x: bytes) -> bytes:
    th = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(th + th + x).digest()


def nonce_inputs(rand_, sk, pk, aggpk, msg, extra, aux_tag="MuSig/aux"):
    rand = bytes(a ^ b for a, b in zip(sk, tagged(aux_tag, rand_))) if sk else rand_
    mp = b"\x00" if msg is None else b"\x01" + len(msg).to_bytes(8, "big") + msg
    body = (rand + bytes([len(pk)]) + pk + bytes([len(aggpk)]) + aggpk + mp
            + len(extra).to_bytes(4, "big") + extra)
    return [body + bytes([i]) for i in (0, 1)]


def noncegen(**kw) -> bytes:
    ks = [int.from_bytes(tagged("MuSig/nonce", x), "big") % N for x in nonce_inputs(**kw)]
    return b"".join(k.to_bytes(32, "big") for k in ks)


def index_byte_position(total_len_without_tag: int, tag_blocks: int = 1):
    """(block index incl. tag block, byte offset in block, schedule word, bit, total blocks)."""
    full = 64 * tag_blocks + total_len_without_tag
    i_off = full - 1
    blk, off = divmod(i_off, 64)
    w, b = divmod(off, 4)
    blocks = (full + 9 + 63) // 64
    return blk, off, w, 8 * (3 - b), blocks


H = bytes.fromhex
PK = H("024D4B6CD1361032CA9BD2AEB9D900AA4D45D9EAD80AC9423374C451A7254D0766")
VECTORS = [  # bip-0327/vectors/nonce_gen_vectors.json, test cases 1 and 2 (secnonce[0:64])
    dict(rand_=H("0F" * 32), sk=H("02" * 32), pk=PK, aggpk=H("07" * 32), msg=H("01" * 32), extra=H("08" * 32),
         exp="B114E502BEAA4E301DD08A50264172C84E41650E6CB726B410C0694D59EFFB6495B5CAF28D045B973D63E3C99A44B807BDE375FD6CB39E46DC4A511708D0E9D2"),
    dict(rand_=H("0F" * 32), sk=H("02" * 32), pk=PK, aggpk=H("07" * 32), msg=b"", extra=H("08" * 32),
         exp="E862B068500320088138468D47E0E6F147E01B6024244AE45EAC40ACE5929B9F0789E051170B9E705D0B9EB49049A323BBBBB206D8E05C19F46C6228742AA7A9"),
]

if __name__ == "__main__":
    ok = True
    for c in VECTORS:
        c = dict(c); exp = c.pop("exp")
        got = noncegen(**c).hex().upper()
        ok &= got == exp
        blk, off, w, bit, nb = index_byte_position(len(nonce_inputs(**c)[0]))
        print(f"vector {'match' if got == exp else 'MISMATCH'} | msg {len(c['msg'])}B extra {len(c['extra'])}B: "
              f"{nb} blocks; index byte in block {blk} offset {off} = W_{w} bit {bit} (XOR wt 1, modular +2^{bit})")
    # common deployments (not vector-checked, same formula)
    for name, pkl, apl, ml, el in [("MuSig2 pk33 aggpk32 m32 extra0", 33, 32, 32, 0),
                                   ("MuSig2 pk33 aggpk32 m0 extra0", 33, 32, 0, 0)]:
        body = 32 + 1 + pkl + 1 + apl + 1 + 8 + ml + 4 + el + 1
        blk, off, w, bit, nb = index_byte_position(body)
        print(f"{name}: {nb} blocks; index byte in block {blk} offset {off} = W_{w} bit {bit}")
    # FROST BIP-445: rand' || b1(len sid') || sid'(4) || b1(len pubshare) || pubshare(33) || b1(len tpk) || tpk(32) || m_prefixed || b4(len extra) || extra || b1(i-1)
    body = 32 + 1 + 4 + 1 + 33 + 1 + 32 + 1 + 8 + 32 + 4 + 0 + 1
    blk, off, w, bit, nb = index_byte_position(body)
    print(f"FROST (BIP-445) sid pubshare33 tpk32 m32 extra0: {nb} blocks; index byte in block {blk} offset {off} = W_{w} bit {bit} (layout from spec text, no vector check)")
    raise SystemExit(0 if ok else 1)
