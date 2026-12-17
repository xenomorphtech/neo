"""Faithful BIP-327 (MuSig2) module with a pluggable hash function.

Every algorithm of bip-0327.mediawiki ("Algorithms" section) is implemented verbatim — KeySort, KeyAgg
(+ HashKeys, GetSecondKey, KeyAggCoeff), ApplyTweak, GetXonlyPubkey/GetPlainPubkey, NonceGen, NonceAgg,
GetSessionValues, GetSessionKeyAggCoeff, Sign, PartialSigVerify, PartialSigAgg, DeterministicSign, plus the
BIP-340 verify used for the final signature — with one substitution point: `hash_sha256(data)`.  At the
default it is hashlib.sha256 and the module reproduces every official test vector
(bip-0327/vectors/*.json, see vectors.py).  For the reduced-round study the substitution is
`sha256_rounds(data, rounds=R)` (experiments/sha256_rounds.py): every SHA-256 call of the scheme —
tagged hashes (MuSig/aux, MuSig/nonce, KeyAgg list, KeyAgg coefficient, MuSig/noncecoef,
BIP0340/challenge), including the tag hashing — is then the R-round compression.  Nothing else changes.

Point arithmetic: secp256k1 in Jacobian coordinates (one inversion per multiplication), affine tuples
(x, y) as the public representation, None for infinity — the conventions of the BIP-327 reference code.
"""
from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(os.path.dirname(HERE), "experiments")
if EXP not in sys.path:
    sys.path.insert(0, EXP)
import sha256_rounds as SR  # noqa: E402  (R-round compression, ground-truth generator of the program)

# --- secp256k1 --------------------------------------------------------------------------------
P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

Point = tuple[int, int] | None


def _inv(a: int) -> int:
    return pow(a, P - 2, P)


def _to_jac(Pt: Point):
    if Pt is None:
        return (1, 1, 0)
    return (Pt[0], Pt[1], 1)


def _to_aff(Pt):
    X, Y, Z = Pt
    if Z == 0:
        return None
    Zi = _inv(Z)
    Zi2 = Zi * Zi % P
    return (X * Zi2 % P, Y * Zi2 % P * Zi % P)


def _jdouble(Pt):
    X1, Y1, Z1 = Pt
    if Z1 == 0 or Y1 == 0:
        return (1, 1, 0)
    Ysq = Y1 * Y1 % P
    S = 4 * X1 * Ysq % P
    Zsq = Z1 * Z1 % P
    M = 3 * X1 * X1 % P                      # a = 0 for secp256k1
    X3 = (M * M - 2 * S) % P
    Y3 = (M * (S - X3) - 8 * Ysq * Ysq) % P
    Z3 = 2 * Y1 * Z1 % P
    return (X3, Y3, Z3)


def _jadd(Pt, Qt):
    if Pt[2] == 0:
        return Qt
    if Qt[2] == 0:
        return Pt
    X1, Y1, Z1 = Pt
    X2, Y2, Z2 = Qt
    Z1sq, Z2sq = Z1 * Z1 % P, Z2 * Z2 % P
    U1, U2 = X1 * Z2sq % P, X2 * Z1sq % P
    S1, S2 = Y1 * Z2sq * Z2 % P, Y2 * Z1sq * Z1 % P
    if U1 == U2:
        if S1 != S2:
            return (1, 1, 0)
        return _jdouble(Pt)
    H = (U2 - U1) % P
    Rr = (S2 - S1) % P
    Hsq = H * H % P
    Hcu = Hsq * H % P
    U1Hsq = U1 * Hsq % P
    X3 = (Rr * Rr - Hcu - 2 * U1Hsq) % P
    Y3 = (Rr * (U1Hsq - X3) - S1 * Hcu) % P
    Z3 = H * Z1 * Z2 % P
    return (X3, Y3, Z3)


def point_add(P1: Point, P2: Point) -> Point:
    return _to_aff(_jadd(_to_jac(P1), _to_jac(P2)))


def point_mul(P1: Point, n: int) -> Point:
    if P1 is None or n % N == 0:
        return None
    n %= N
    acc, base = (1, 1, 0), _to_jac(P1)
    while n:
        if n & 1:
            acc = _jadd(acc, base)
        base = _jdouble(base)
        n >>= 1
    return _to_aff(acc)


def point_negate(P1: Point) -> Point:
    if P1 is None:
        return None
    return (P1[0], (P - P1[1]) % P)


def bytes_from_int(x: int) -> bytes:
    return x.to_bytes(32, "big")


def int_from_bytes(b: bytes) -> int:
    return int.from_bytes(b, "big")


def is_infinite(P1: Point) -> bool:
    return P1 is None


def x(P1: Point) -> int:
    return P1[0]


def y(P1: Point) -> int:
    return P1[1]


def has_even_y(P1: Point) -> bool:
    return y(P1) % 2 == 0


def lift_x(b: bytes) -> Point:
    x = int_from_bytes(b)
    if x >= P:
        return None
    y_sq = (pow(x, 3, P) + 7) % P
    y = pow(y_sq, (P + 1) // 4, P)
    if pow(y, 2, P) != y_sq:
        return None
    return (x, y if y % 2 == 0 else P - y)


def cpoint(x: bytes) -> Point:
    if len(x) != 33:
        raise ValueError("x is not a 33-byte array")
    Pt = lift_x(x[1:33])
    if Pt is None:
        raise ValueError("x is not a valid compressed point")
    if x[0] == 2:
        return Pt
    if x[0] == 3:
        return point_negate(Pt)
    raise ValueError("invalid prefix")


def cpoint_ext(x: bytes) -> Point:
    if x == bytes(33):
        return None
    return cpoint(x)


def xbytes(P1: Point) -> bytes:
    if P1 is None:
        raise ValueError("xbytes of infinity")
    return bytes_from_int(x(P1))


def cbytes(P1: Point) -> bytes:
    if P1 is None:
        raise ValueError("cbytes of infinity")
    return (b"\x02" if has_even_y(P1) else b"\x03") + xbytes(P1)


def cbytes_ext(P1: Point) -> bytes:
    if P1 is None:
        return bytes(33)
    return cbytes(P1)


# --- hash substitution point --------------------------------------------------------------------
# Contract of the substitution point: `hash_sha256(data) -> bytes` (32 bytes). Default: SHA-256.
# The reduced-round study sets it to `sha256_rounds(data, rounds=R)`.
_hash = lambda data: hashlib.sha256(data).digest()  # noqa: E731


def set_hash(fn) -> None:
    """Substitute the SHA-256 of *every* hash in the scheme (e.g. sha256_rounds(data, rounds=R))."""
    global _hash
    _hash = fn


def hash_sha256(data: bytes) -> bytes:
    return _hash(data)


def tagged_hash(tag: str, msg: bytes) -> bytes:
    tag_digest = hash_sha256(tag.encode())
    return hash_sha256(tag_digest + tag_digest + msg)


def bytes_xor(a: bytes, b: bytes) -> bytes:
    return bytes(a ^ b for a, b in zip(a, b))


def individual_pubkey(seckey: bytes) -> bytes:
    d = int_from_bytes(seckey)
    if not (0 < d < N):
        raise ValueError("The secret key must be an integer in the range 1..n-1.")
    return cbytes(point_mul(G, d))


class InvalidContributionError(Exception):
    """Raised if a party (signer or nonce aggregator) sends invalid values; `signer` is the 0-based
    index of the offending signer (None for the nonce aggregator), `contrib` one of "pubkey",
    "pubnonce", "aggnonce", "aggothernonce", "psig" (BIP-327: "fail and blame signer i")."""

    def __init__(self, signer, contrib):
        super().__init__(f"invalid {contrib} from signer {signer}")
        self.signer = signer
        self.contrib = contrib


# --- key aggregation ----------------------------------------------------------------------------
def key_sort(pubkeys: list[bytes]) -> list[bytes]:
    return sorted(pubkeys)


def hash_keys(pubkeys: list[bytes]) -> bytes:
    return tagged_hash("KeyAgg list", b"".join(pubkeys))


def get_second_key(pubkeys: list[bytes]) -> bytes:
    for pk in pubkeys[1:]:
        if pk != pubkeys[0]:
            return pk
    return bytes(33)


def key_agg_coeff_internal(pubkeys: list[bytes], pk_: bytes, pk2: bytes) -> int:
    L = hash_keys(pubkeys)
    if pk_ == pk2:
        return 1
    return int_from_bytes(tagged_hash("KeyAgg coefficient", L + pk_)) % N


def key_agg_coeff(pubkeys: list[bytes], pk_: bytes) -> int:
    pk2 = get_second_key(pubkeys)
    return key_agg_coeff_internal(pubkeys, pk_, pk2)


def key_agg(pubkeys: list[bytes]):
    pk2 = get_second_key(pubkeys)
    Q = None
    for i in range(len(pubkeys)):
        try:
            Pi = cpoint(pubkeys[i])
        except ValueError:
            raise InvalidContributionError(i, "pubkey")
        ai = key_agg_coeff_internal(pubkeys, pubkeys[i], pk2)
        Q = point_add(Q, point_mul(Pi, ai))
    if Q is None:                                # negligible probability; the reference asserts
        raise ValueError("aggregate public key is the point at infinity")
    return (Q, 1, 0)                             # keyagg_ctx = (Q, gacc, tacc)


def get_xonly_pubkey(keyagg_ctx) -> bytes:
    Q = keyagg_ctx[0]
    return xbytes(Q)


def get_plain_pubkey(keyagg_ctx) -> bytes:
    Q = keyagg_ctx[0]
    return cbytes(Q)


def apply_tweak(keyagg_ctx, tweak: bytes, is_xonly: bool):
    if len(tweak) != 32:
        raise ValueError("The tweak must be a 32-byte array.")
    (Q, gacc, tacc) = keyagg_ctx
    if is_xonly and not has_even_y(Q):
        g = N - 1
    else:
        g = 1
    t = int_from_bytes(tweak)
    if t >= N:
        raise ValueError("The tweak must be less than n.")
    Q_ = point_add(point_mul(Q, g), point_mul(G, t))
    if Q_ is None:
        raise ValueError("The result of tweaking cannot be infinity.")
    gacc_ = g * gacc % N
    tacc_ = (t + g * tacc) % N
    return (Q_, gacc_, tacc_)


def key_agg_and_tweak(pubkeys: list[bytes], tweaks: list[bytes], is_xonly: list[bool]):
    if len(tweaks) != len(is_xonly):
        raise ValueError("The `tweaks` and `is_xonly` arrays must have the same length.")
    keyagg_ctx = key_agg(pubkeys)
    for i in range(len(tweaks)):
        keyagg_ctx = apply_tweak(keyagg_ctx, tweaks[i], is_xonly[i])
    return keyagg_ctx


# --- nonces -------------------------------------------------------------------------------------
def nonce_hash(rand: bytes, pk: bytes, aggpk: bytes, i: int, msg_prefixed: bytes, extra_in: bytes) -> int:
    buf = rand + bytes([len(pk)]) + pk + bytes([len(aggpk)]) + aggpk + msg_prefixed
    buf += len(extra_in).to_bytes(4, "big") + extra_in + bytes([i - 1])
    return int_from_bytes(tagged_hash("MuSig/nonce", buf))


def nonce_gen_internal(rand_: bytes, sk: bytes | None, pk: bytes, aggpk: bytes | None,
                       msg: bytes | None, extra_in: bytes | None):
    if len(pk) != 33:
        raise ValueError("pk must be a 33-byte public key.")
    if sk is not None:
        rand = bytes_xor(sk, tagged_hash("MuSig/aux", rand_))
    else:
        rand = rand_
    if aggpk is None:
        aggpk = bytes()
    if msg is None:
        msg_prefixed = b"\x00"
    else:
        msg_prefixed = b"\x01" + len(msg).to_bytes(8, "big") + msg
    if extra_in is None:
        extra_in = bytes()
    k_1 = nonce_hash(rand, pk, aggpk, 1, msg_prefixed, extra_in) % N
    k_2 = nonce_hash(rand, pk, aggpk, 2, msg_prefixed, extra_in) % N
    if k_1 == 0 or k_2 == 0:                      # BIP: fail if k_1 = 0 or k_2 = 0 (negligible)
        raise ValueError("nonce value is zero")
    secnonce = bytes_from_int(k_1) + bytes_from_int(k_2) + pk
    pubnonce = cbytes(point_mul(G, k_1)) + cbytes(point_mul(G, k_2))
    return secnonce, pubnonce


def nonce_gen(sk: bytes | None, pk: bytes, aggpk: bytes | None, msg: bytes | None,
              extra_in: bytes | None):
    if sk is not None and len(sk) != 32:
        raise ValueError("The optional byte array sk must have length 32.")
    if aggpk is not None and len(aggpk) != 32:
        raise ValueError("The optional byte array aggpk must have length 32.")
    secnonce, pubnonce = nonce_gen_internal(os.urandom(32), sk, pk, aggpk, msg, extra_in)
    return bytearray(secnonce), pubnonce


def nonce_agg(pubnonces: list[bytes]) -> bytes:
    aggnonce = bytes()
    for j in (1, 2):
        R_j = None
        for i in range(len(pubnonces)):
            try:
                R_ij = cpoint(pubnonces[i][(j - 1) * 33:j * 33])
            except ValueError:
                raise InvalidContributionError(i, "pubnonce")
            R_j = point_add(R_j, R_ij)
        aggnonce += cbytes_ext(R_j)
    return aggnonce


# --- session ------------------------------------------------------------------------------------
def get_session_values(aggnonce: bytes, pubkeys: list[bytes], tweaks: list[bytes], is_xonly: list[bool],
                       msg: bytes):
    (Q, gacc, tacc) = key_agg_and_tweak(pubkeys, tweaks, is_xonly)
    b = int_from_bytes(tagged_hash("MuSig/noncecoef", aggnonce + xbytes(Q) + msg)) % N
    try:
        R_1 = cpoint_ext(aggnonce[0:33])
        R_2 = cpoint_ext(aggnonce[33:66])
    except ValueError:
        raise InvalidContributionError(None, "aggnonce")     # nonce aggregator sent invalid nonces
    Rpr = point_add(R_1, point_mul(R_2, b))
    R = G if is_infinite(Rpr) else Rpr
    e = int_from_bytes(tagged_hash("BIP0340/challenge", xbytes(R) + xbytes(Q) + msg)) % N
    return (Q, gacc, tacc, b, R, e)


def get_session_key_agg_coeff(pubkeys: list[bytes], Pt: Point) -> int:
    pk = cbytes(Pt)
    if pk not in pubkeys:
        raise ValueError("The signer's pubkey must be included in the list of pubkeys.")
    return key_agg_coeff(pubkeys, pk)


def sign(secnonce: bytearray, sk: bytes, aggnonce: bytes, pubkeys: list[bytes], tweaks: list[bytes],
         is_xonly: list[bool], msg: bytes) -> bytes:
    """BIP-327 Sign, in the exact order of the reference implementation: secnonce[0:64] is zeroed
    first (so a second call with the same secnonce fails), then the ranges are checked."""
    if len(secnonce) != 97:
        raise ValueError("secnonce must be a 97-byte array")
    (Q, gacc, _, b, R, e) = get_session_values(aggnonce, pubkeys, tweaks, is_xonly, msg)
    k_1_ = int_from_bytes(bytes(secnonce[0:32]))
    k_2_ = int_from_bytes(bytes(secnonce[32:64]))
    secnonce[0:64] = bytearray(64)
    if not 0 < k_1_ < N:
        raise ValueError("first secnonce value is out of range.")
    if not 0 < k_2_ < N:
        raise ValueError("second secnonce value is out of range.")
    k_1 = k_1_ if has_even_y(R) else N - k_1_
    k_2 = k_2_ if has_even_y(R) else N - k_2_
    d_ = int_from_bytes(sk)
    if not 0 < d_ < N:
        raise ValueError("secret key value is out of range.")
    Pt = point_mul(G, d_)
    pk = cbytes(Pt)
    if pk != bytes(secnonce[64:97]):
        raise ValueError("Public key does not match nonce_gen argument")
    a = get_session_key_agg_coeff(pubkeys, Pt)
    g = 1 if has_even_y(Q) else N - 1
    d = g * gacc % N * d_ % N
    s = (k_1 + b * k_2 + e * a * d) % N
    psig = bytes_from_int(s)
    pubnonce = cbytes(point_mul(G, k_1_)) + cbytes(point_mul(G, k_2_))
    # Optional correctness check of the reference; the reduced-round study calls sign() without it
    # (partial_sig_verify_internal is available separately).
    return psig


def sign_checked(secnonce: bytearray, sk: bytes, aggnonce: bytes, pubkeys: list[bytes],
                 tweaks: list[bytes], is_xonly: list[bool], msg: bytes) -> bytes:
    """sign() plus the reference's final PartialSigVerifyInternal assertion."""
    pubnonce = cbytes(point_mul(G, int_from_bytes(bytes(secnonce[0:32])))) + \
        cbytes(point_mul(G, int_from_bytes(bytes(secnonce[32:64]))))
    pk = bytes(secnonce[64:97])
    psig = sign(secnonce, sk, aggnonce, pubkeys, tweaks, is_xonly, msg)
    if not partial_sig_verify_internal(psig, pubnonce, pk, aggnonce, pubkeys, tweaks, is_xonly, msg):
        raise ValueError("partial signature verification failed")
    return psig


def partial_sig_verify_internal(psig: bytes, pubnonce: bytes, pk: bytes, aggnonce: bytes,
                                pubkeys: list[bytes], tweaks: list[bytes], is_xonly: list[bool],
                                msg: bytes) -> bool:
    (Q, gacc, _, b, R, e) = get_session_values(aggnonce, pubkeys, tweaks, is_xonly, msg)
    s = int_from_bytes(psig)
    if s >= N:
        return False
    Rstar1 = cpoint(pubnonce[0:33])
    Rstar2 = cpoint(pubnonce[33:66])
    Restar = point_add(Rstar1, point_mul(Rstar2, b))
    Re = Restar if has_even_y(R) else point_negate(Restar)
    Pt = cpoint(pk)
    a = get_session_key_agg_coeff(pubkeys, Pt)
    g = 1 if has_even_y(Q) else N - 1
    g_ = g * gacc % N
    return point_mul(G, s) == point_add(Re, point_mul(Pt, e * a * g_ % N))


def partial_sig_verify(psig: bytes, pubnonces: list[bytes], pubkeys: list[bytes], tweaks: list[bytes],
                       is_xonly: list[bool], msg: bytes, i: int) -> bool:
    if len(pubnonces) != len(pubkeys):
        raise ValueError("The `pubnonces` and `pubkeys` arrays must have the same length.")
    if len(tweaks) != len(is_xonly):
        raise ValueError("The `tweaks` and `is_xonly` arrays must have the same length.")
    aggnonce = nonce_agg(pubnonces)
    return partial_sig_verify_internal(psig, pubnonces[i], pubkeys[i], aggnonce, pubkeys,
                                       tweaks, is_xonly, msg)


def partial_sig_agg(psigs: list[bytes], aggnonce: bytes, pubkeys: list[bytes], tweaks: list[bytes],
                    is_xonly: list[bool], msg: bytes) -> bytes:
    (Q, _, tacc, _, R, e) = get_session_values(aggnonce, pubkeys, tweaks, is_xonly, msg)
    s = 0
    for i in range(len(psigs)):
        si = int_from_bytes(psigs[i])
        if si >= N:
            raise InvalidContributionError(i, "psig")
        s = (s + si) % N
    g = 1 if has_even_y(Q) else N - 1
    s = (s + e * g % N * tacc) % N
    return xbytes(R) + bytes_from_int(s)


# --- BIP-340 verification of the final signature ------------------------------------------------
def schnorr_verify(msg: bytes, pubkey: bytes, sig: bytes) -> bool:
    if len(pubkey) != 32 or len(sig) != 64:
        raise ValueError("The public key and signature must be 32 and 64 bytes, respectively.")
    Pt = lift_x(pubkey)
    r = int_from_bytes(sig[0:32])
    s = int_from_bytes(sig[32:64])
    if r >= P or s >= N:
        return False
    e = int_from_bytes(tagged_hash("BIP0340/challenge", sig[0:32] + pubkey + msg)) % N
    Rr = point_add(point_mul(G, s), point_negate(point_mul(Pt, e)))
    if is_infinite(Rr) or not has_even_y(Rr) or x(Rr) != r:
        return False
    return True


# --- deterministic sign (modification of NonceGen, BIP-327 "DeterministicSign") -----------------
def det_nonce_hash(sk_: bytes, aggothernonce: bytes, aggpk: bytes, msg: bytes, i: int) -> int:
    buf = sk_ + aggothernonce + aggpk + len(msg).to_bytes(8, "big") + msg + bytes([i - 1])
    return int_from_bytes(tagged_hash("MuSig/deterministic/nonce", buf))


def deterministic_sign(sk: bytes, aggothernonce: bytes, pubkeys: list[bytes], tweaks: list[bytes],
                       is_xonly: list[bool], msg: bytes, rand: bytes | None):
    if rand is not None:
        sk_ = bytes_xor(sk, tagged_hash("MuSig/aux", rand))
    else:
        sk_ = sk
    aggpk = get_xonly_pubkey(key_agg_and_tweak(pubkeys, tweaks, is_xonly))
    k_1 = det_nonce_hash(sk_, aggothernonce, aggpk, msg, 1) % N
    k_2 = det_nonce_hash(sk_, aggothernonce, aggpk, msg, 2) % N
    if k_1 == 0 or k_2 == 0:
        raise ValueError("nonce value is zero")
    pubnonce = cbytes(point_mul(G, k_1)) + cbytes(point_mul(G, k_2))
    pk = individual_pubkey(sk)
    secnonce = bytearray(bytes_from_int(k_1) + bytes_from_int(k_2) + pk)
    try:
        aggnonce = nonce_agg([pubnonce, aggothernonce])
    except InvalidContributionError:
        raise InvalidContributionError(None, "aggothernonce")
    psig = sign_checked(secnonce, sk, aggnonce, pubkeys, tweaks, is_xonly, msg)
    return pubnonce, psig
