"""Exact GF(2) polynomial equation matrices and packed elimination.

Bits are word-major, least significant bit first. The constant coefficient is
omitted because it cancels in g(F(x)) + g(x). An extra column holds the
constant right hand side, allowing both values of c to be solved together.
"""
from pathlib import Path
import ctypes
import functools
import hashlib
import itertools
import math
import subprocess
import numpy as np

ROOT = Path(__file__).resolve().parent
NATIVE = r'''
#include <cstdint>
#include <vector>
#include <algorithm>
extern "C" void equations(const uint64_t* x, const uint64_t* y,
                          uint64_t* out, int nr, int n, int d, int ncoeff) {
    int nw=(ncoeff+64)/64, idx=n;
    std::vector<int> pairs(d>=2?n*n:0), triples(d>=3?n*n*n:0);
    if(d>=2) for(int i=0;i<n;i++) for(int j=i+1;j<n;j++)
        pairs[i*n+j]=idx++;
    if(d>=3) for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) for(int k=j+1;k<n;k++)
        triples[(i*n+j)*n+k]=idx++;
    for(int r=0;r<nr;r++) {
        uint64_t* row=out+(size_t)r*nw;
        auto emit=[&](uint64_t value) {
            if(n<64) value&=(uint64_t(1)<<n)-1;
            int bits[64], count=0;
            while(value) {
                int b=__builtin_ctzll(value); value&=value-1;
                bits[count++]=b;
                row[b/64]^=uint64_t(1)<<(b%64);
            }
            if(d>=2) for(int i=0;i<count;i++) for(int j=i+1;j<count;j++) {
                int v=pairs[bits[i]*n+bits[j]];
                row[v/64]^=uint64_t(1)<<(v%64);
            }
            if(d>=3) for(int i=0;i<count;i++) for(int j=i+1;j<count;j++) for(int k=j+1;k<count;k++) {
                int v=triples[(bits[i]*n+bits[j])*n+bits[k]];
                row[v/64]^=uint64_t(1)<<(v%64);
            }
        };
        if(d) {emit(x[r]);emit(y[r]);}
        row[ncoeff/64]|=uint64_t(1)<<(ncoeff%64);
    }
}
extern "C" int eliminate(uint64_t* a, int nr, int nc, int* piv) {
    int nw=(nc+63)/64, rank=0, col=0;
    while(col<nc && rank<nr) {
        int start=rank, first=col/64;
        std::vector<int> pc;
        while(col<nc && pc.size()<8 && rank<nr) {
            int found=-1;
            for(int j=rank;j<nr;j++) {
                uint64_t* row=a+(size_t)j*nw;
                for(int k=0;k<(int)pc.size();k++)
                    if((row[pc[k]/64]>>(pc[k]%64))&1) {
                        const uint64_t* p=a+(size_t)(start+k)*nw;
                        for(int w=first;w<nw;w++) row[w]^=p[w];
                    }
                if((row[col/64]>>(col%64))&1) {found=j;break;}
            }
            if(found>=0) {
                if(found!=rank) for(int w=0;w<nw;w++)
                    std::swap(a[(size_t)found*nw+w],a[(size_t)rank*nw+w]);
                pc.push_back(col); piv[rank++]=col;
            }
            col++;
        }
        int k=pc.size();
        if(!k) continue;
        for(int j=k-1;j>=0;j--) for(int i=0;i<j;i++) {
            uint64_t* row=a+(size_t)(start+i)*nw;
            if((row[pc[j]/64]>>(pc[j]%64))&1) {
                const uint64_t* p=a+(size_t)(start+j)*nw;
                for(int w=first;w<nw;w++) row[w]^=p[w];
            }
        }
        int len=nw-first;
        std::vector<uint64_t> table((size_t)(1<<k)*len,0);
        for(int m=1;m<(1<<k);m++) {
            int b=__builtin_ctz((unsigned)m), prev=m&(m-1);
            const uint64_t* p=a+(size_t)(start+b)*nw+first;
            for(int w=0;w<len;w++) table[(size_t)m*len+w]=table[(size_t)prev*len+w]^p[w];
        }
        for(int j=rank;j<nr;j++) {
            uint64_t* row=a+(size_t)j*nw;
            int m=0;
            for(int b=0;b<k;b++) m|=((row[pc[b]/64]>>(pc[b]%64))&1)<<b;
            if(m) {
                const uint64_t* t=table.data()+(size_t)m*len;
                for(int w=0;w<len;w++) row[first+w]^=t[w];
            }
        }
    }
    return rank;
}
'''

@functools.lru_cache(maxsize=1)
def native_library():
    cache = ROOT / '.kernel-cache'
    cache.mkdir(exist_ok=True)
    key = hashlib.sha256(NATIVE.encode()).hexdigest()[:16]
    src, lib = cache / f'gf2_{key}.cpp', cache / f'gf2_{key}.so'
    if not lib.exists():
        src.write_text(NATIVE)
        subprocess.run(['c++', '-O3', '-march=native', '-shared', '-fPIC', str(src), '-o', str(lib)], check=True)
    return ctypes.CDLL(str(lib))


def native():
    f = native_library().eliminate
    f.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    f.restype = ctypes.c_int
    return f


def monomials(n, d):
    return [m for k in range(1, d+1) for m in itertools.combinations(range(n), k)]


def equation_matrix_reference(x, y, n, d):
    """Rows of m(x)+m(y), with final column 1; x,y packed as uint64."""
    mons = monomials(n, d)
    nr, nc = len(x), len(mons)+1
    out = np.zeros((nr, (nc+63)//64), dtype=np.uint64)
    xb = ((x[:, None] >> np.arange(n, dtype=np.uint64)) & 1).astype(np.uint8)
    yb = ((y[:, None] >> np.arange(n, dtype=np.uint64)) & 1).astype(np.uint8)
    for base in range(0, nc, 64):
        width = min(64, nc-base)
        bits = np.zeros((nr, 64), dtype=np.uint8)
        for j in range(width):
            if base+j == len(mons):
                bits[:, j] = 1
            else:
                m = mons[base+j]
                vx, vy = xb[:, m[0]].copy(), yb[:, m[0]].copy()
                for v in m[1:]:
                    vx &= xb[:, v]; vy &= yb[:, v]
                bits[:, j] = vx ^ vy
        out[:, base//64] = np.packbits(bits, axis=1, bitorder='little').copy().view('<u8')[:, 0]
    return out


def equation_matrix(x, y, n, d):
    """Build packed monomial differences by enumerating set-bit combinations."""
    if not 1 <= n <= 64 or not 0 <= d <= 3:
        raise ValueError('requires 1 <= n <= 64 and 0 <= d <= 3')
    x = np.ascontiguousarray(x, dtype=np.uint64)
    y = np.ascontiguousarray(y, dtype=np.uint64)
    if x.ndim != 1 or y.shape != x.shape:
        raise ValueError('x and y must be equal-length one-dimensional arrays')
    nc = sum(math.comb(n,k) for k in range(1,d+1))
    out = np.zeros((len(x),(nc+64)//64), dtype=np.uint64)
    f = native_library().equations
    f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p,
                  ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int]
    f.restype = None
    f(x.ctypes.data,y.ctypes.data,out.ctypes.data,len(x),n,d,nc)
    return out


def solve(x, y, n, d, bases=True):
    mat = equation_matrix(x, y, n, d)
    nc = sum(math.comb(n, k) for k in range(1, d+1))
    piv = np.empty(nc+1, dtype=np.int32)
    rank_aug = native()(mat.ctypes.data, len(mat), nc+1, piv.ctypes.data)
    piv = list(map(int, piv[:rank_aug]))
    inconsistent = nc in piv
    rank = rank_aug - int(inconsistent)
    result = {'columns_without_constant': nc, 'equations_used': len(x),
              'rank': rank, 'augmented_rank': rank_aug,
              'dimension_beyond_constants': nc-rank,
              'anti_consistent': not inconsistent}
    if bases:
        rows = [int.from_bytes(row.tobytes(), 'little') for row in mat[:rank]]
        pcols = piv[:rank]
        free = sorted(set(range(nc))-set(pcols))
        def lift(v, rhs):
            for p, row in reversed(list(zip(pcols, rows))):
                if ((row & v).bit_count() & 1) ^ (((row>>nc)&1)*rhs):
                    v ^= 1<<p
            return hex(v)
        result['basis'] = [lift(1<<f, 0) for f in free]
        result['anti_particular'] = lift(0, 1) if not inconsistent else None
    return result


def eval_polynomials(x, basis, n, d):
    mons = monomials(n, d)
    out = []
    for b in basis:
        b = int(b, 16) if isinstance(b, str) else b
        v = np.zeros(len(x), dtype=np.uint8)
        while b:
            low = b & -b; j = low.bit_length()-1; b ^= low
            m = mons[j]
            term = np.ones(len(x), dtype=np.uint8)
            for bit in m:
                term &= ((x >> np.uint64(bit)) & np.uint64(1)).astype(np.uint8)
            v ^= term
        out.append(v)
    return out
