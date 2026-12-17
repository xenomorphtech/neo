"""Reference derivations, native batch acceleration, and generated self-tests."""
from pathlib import Path
import ctypes
import hashlib
import hmac
import subprocess
import numpy as np
from sha256_rounds import sha256_rounds as H
from keccakf import keccak_hash

ROOT = Path(__file__).resolve().parent


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b, strict=True))


def mac(key, message, rounds):
    key = key.ljust(64, b'\0')
    return H(xor(key, b'\x5c'*64) + H(xor(key, b'\x36'*64) + message, rounds), rounds)


def derive(kind, sec, aux, p, i, rounds):
    if (len(sec), len(aux), len(p)) != (32, 32, 112) or i not in (0, 1):
        raise ValueError('expected 32-byte sec and aux, 112-byte P, index 0 or 1')
    if not 1 <= rounds <= (24 if kind == 'D' else 64):
        raise ValueError('round count out of range')
    m = p + bytes([i])
    if kind == 'A':
        ta, tn = H(b'aux', rounds), H(b'tag2', rounds)
        x = xor(sec, H(ta + ta + aux, rounds))
        return H(tn + tn + x + m, rounds)
    key = xor(sec, aux)
    if kind == 'B':
        return mac(key, m, rounds)
    if kind == 'C':
        return H(H(key, rounds) + m, rounds)
    if kind == 'C-expand':
        return mac(H(key, rounds), m + b'\x01', rounds)
    if kind == 'D':
        return keccak_hash(key + m, rounds)
    raise ValueError(kind)


_LIB = None


def native():
    global _LIB
    if _LIB is None:
        source, library = ROOT/'engine.c', ROOT/'_engine.so'
        if not library.exists() or source.stat().st_mtime_ns > library.stat().st_mtime_ns:
            subprocess.run(['cc', '-O3', '-std=c99', '-Wall', '-Wextra', '-Werror',
                            '-fPIC', '-shared', str(source), '-o', str(library)], check=True,
                           cwd=ROOT)
        _LIB = ctypes.CDLL(str(library))
        ptr = ctypes.POINTER(ctypes.c_uint8)
        _LIB.batch.argtypes = [ctypes.c_int, ctypes.c_int, ptr, ctypes.c_size_t,
                               ptr, ptr, ctypes.c_int, ptr]
        _LIB.batch.restype = None
    return _LIB


def batch(kind, rounds, secrets, aux, p, counters=None):
    secrets = np.ascontiguousarray(secrets, dtype=np.uint8).reshape(-1, 32)
    if len(aux) != 32 or len(p) != 112 or not len(secrets):
        raise ValueError('invalid batch inputs')
    if not 1 <= rounds <= (24 if kind == 'D' else 64):
        raise ValueError('invalid rounds')
    n = len(secrets) if counters is None else counters
    if n < 1:
        raise ValueError('empty batch')
    out = np.empty((n, 2, 32) if counters is None else (n, 32), dtype=np.uint8)
    aux_a, p_a = np.frombuffer(aux, dtype=np.uint8), np.frombuffer(p, dtype=np.uint8)
    ptr = ctypes.POINTER(ctypes.c_uint8)
    arrays = [x.ctypes.data_as(ptr) for x in (secrets, aux_a, p_a, out)]
    native().batch({'A': 0, 'B': 1, 'C': 2, 'D': 3, 'C-expand': 4}[kind], rounds,
                   arrays[0], n, arrays[1], arrays[2], int(counters is not None), arrays[3])
    return out


def fixtures(j=0):
    return tuple(hashlib.shake_256(f'fixture-{j}-{name}'.encode()).digest(size)
                 for name, size in [('sec', 32), ('aux', 32), ('P', 112)])


def self_tests(c_kind='C'):
    """Print each result; return False on any failure, including inconsistent requirements."""
    ok = True
    def check(name, condition):
        nonlocal ok
        print(f'{"PASS" if condition else "FAIL"} {name}', flush=True)
        ok &= bool(condition)
    for j in range(3):
        sec, aux, p = fixtures(j)
        h = lambda x: hashlib.sha256(x).digest()
        for i in (0, 1):
            ta, tn = h(b'aux'), h(b'tag2')
            a = h(tn+tn+xor(sec, h(ta+ta+aux))+p+bytes([i]))
            check(f'A full fixture {j} index {i}', derive('A', sec, aux, p, i, 64) == a)
            check(f'B full fixture {j} index {i}', derive('B', sec, aux, p, i, 64) ==
                  hmac.new(xor(sec, aux), p+bytes([i]), hashlib.sha256).digest())
            prk = h(xor(sec, aux))
            expected = (h(prk+p+bytes([i])) if c_kind == 'C' else
                        hmac.new(prk, p+bytes([i])+b'\x01', hashlib.sha256).digest())
            check(f'{c_kind} full fixture {j} index {i}',
                  derive(c_kind, sec, aux, p, i, 64) == expected)
            check(f'D full fixture {j} index {i}', derive('D', sec, aux, p, i, 24) ==
                  hashlib.sha3_256(xor(sec, aux)+p+bytes([i])).digest())
    # Padding boundaries and multi-block absorption.
    for n in (0, 1, 55, 56, 63, 64, 65, 119, 120, 135, 136, 137, 271, 272):
        data = hashlib.shake_256(str(n).encode()).digest(n)
        check(f'hash boundary {n}', H(data, 64) == hashlib.sha256(data).digest())
        check(f'sponge boundary {n}', keccak_hash(data, 24) == hashlib.sha3_256(data).digest())
    sec, aux, p = fixtures(7)
    secrets = np.frombuffer(sec, dtype=np.uint8).reshape(1, 32)
    for kind in ('A', 'B', 'C', 'C-expand', 'D'):
        for r in ((1, 2, 3, 8, 16, 24) if kind == 'D' else (2, 4, 5, 6, 16, 24, 64)):
            got = batch(kind, r, secrets, aux, p)[0]
            check(f'native {kind} R={r}', all(bytes(got[i]) == derive(kind, sec, aux, p, i, r)
                                            for i in (0, 1)))
            got = batch(kind, r, secrets, aux, p, counters=3)
            check(f'native counter {kind} R={r}', all(bytes(got[j]) ==
                  derive(kind, sec, aux, j.to_bytes(8, 'big')+p[8:], 0, r) for j in range(3)))
    return ok


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--c-kind', choices=('C', 'C-expand'), default='C')
    parser.add_argument('--check-original-requirements', action='store_true')
    args = parser.parse_args()
    ok = self_tests(args.c_kind)
    if args.check_original_requirements:
        sec, aux, p = fixtures()
        actual = derive('C', sec, aux, p, 0, 64)
        expected = hmac.new(hashlib.sha256(xor(sec, aux)).digest(), p+b'\0\1', hashlib.sha256).digest()
        passed = actual == expected
        print(f'{"PASS" if passed else "FAIL"} original C formula versus required expand self-test')
        ok &= passed
    raise SystemExit(0 if ok else 1)
