"""Exact total-variation distances for the parity-normalised scalar k (D7.4, `Neo/KLaw.lean`).

P[k = x] = (2 + [x < r] + [n - x < r]) / 2^257 for 1 <= x < n, P[k = n] = 1/2^257 (k' = 0, pi = 1),
P[k = 0] = 1/2^257 (k' = 0, pi = 0).  Uniform on Z_n has mass 1/n on {0, ..., n-1}.
"""
from fractions import Fraction as F

n = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
N = 2 ** 256
r = N - n
q = 2 ** 257

pos = 2 * (r - 1) * (F(3, q) - F(1, n))                        # x in [1,r) and x in (n-r, n): delta = 1
neg = (n - 1 - 2 * (r - 1)) * (F(1, n) - F(2, q)) + (F(1, n) - F(1, q))   # delta = 0, including x = 0
tv = (pos + neg) / 2 + F(1, 2 * q)                                # plus the mass at k = n
tv0 = F(r * (n - r), n * N)                                       # TV of k' = int(rand) mod n
print(f"TV(k,  U(Z_n)) = {float(tv):.6e} = 2^{tv.numerator.bit_length() - tv.denominator.bit_length()}")
print(f"TV(k', U(Z_n)) = {float(tv0):.6e} = 2^{tv0.numerator.bit_length() - tv0.denominator.bit_length()}")
print("ratio (exact):", tv / tv0)
