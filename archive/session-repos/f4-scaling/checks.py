"""Exact checks for DERIVATION.md. Run from the repository root."""
import ctypes as ct
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile

from arxw import ARX


# Stream the truth tables in batches. Each worker fixes the last word.
# Byte lanes are independent. C unsigned conversion followed by masking is
# reduction modulo 2**U. No compiler headers or third-party packages needed.
KERNEL = r"""
typedef unsigned char byte;
typedef unsigned long long count;
enum { N = 256, M = (1<<U)-1, T = (1<<(U-1)) };
#define ROT(x,r) (((x)>>(r)) | ((x)<<(U-(r))))
#define BIG(x,i,j,k) (ROT(x,i)^ROT(x,j)^ROT(x,k))
#define SMALL(x,i,j,k) (ROT(x,i)^ROT(x,j)^((x)>>(k)))
#define CH(e,f,g) ((g)^((e)&((f)^(g))))
#define MAJ(a,b,c) (((a)&(b))^(((a)^(b))&(c)))
#define G(a,b,c) (BIG(a,R0,S0,Q0)+MAJ(a,b,c))
#define H(e,f,g) (BIG(e,R1,S1,Q1)+CH(e,f,g))
#define LANES _Pragma("omp simd") for (int l=0; l<N; ++l)
#define STEP(word) { \
    int p = h + H(e,f,g) + constants[j] + (word); \
    int q = G(a,b,c); \
    h=g; g=f; f=e; e=(d+p)&M; d=c; c=b; b=a; a=(p+q)&M; \
}
#define LOAD(s) int a=s[0],b=s[1],c=s[2],d=s[3],e=s[4],f=s[5],g=s[6],h=s[7]

int sweep(unsigned last, const byte *initial, const byte *pub,
          const byte *constants, const byte *pad, count *totals, count *hist, byte *slice) {
    byte w[64][N], out[8][N], err[N]={0};
    for (int j=8;j<16;j++) {
        LANES w[j][l]=pub[j-8];
    }
    for (unsigned low=0; low<(1u<<(7*U)); low+=N) {
        unsigned start=(last<<(7*U)) | low;
        for (int j=0;j<8;++j) {
            LANES w[j][l]=((start+l)>>(U*j))&M;
        }
        for (int j=16;j<64;++j) {
            LANES w[j][l]=(w[j-16][l]+SMALL(w[j-15][l],I0,J0,L0)
                         + w[j-7][l]+SMALL(w[j-2][l],I1,J1,L1))&M;
        }
        LANES {
            LOAD(initial);
            int saved[4];
            for (int j=0;j<8;++j) {
                STEP(w[j][l]);
                if (j<4) saved[j]=a;
            }
            // Recover the four displaced a's from a8..a5 and e8..e5.
            int a4=(e-a+G(b,c,d))&M, a3=(f-b+G(c,d,a4))&M;
            int a2=(g-c+G(d,a4,a3))&M, a1=(h-d+G(a4,a3,a2))&M;
            err[l] |= (a1^saved[0])|(a2^saved[1])|(a3^saved[2])|(a4^saved[3]);
            int s[8]={(a+initial[0])&M,(b+initial[1])&M,(c+initial[2])&M,(d+initial[3])&M,
                      (e+initial[4])&M,(f+initial[5])&M,(g+initial[6])&M,(h+initial[7])&M};
            a=s[0]; b=s[1]; c=s[2]; d=s[3]; e=s[4]; f=s[5]; g=s[6]; h=s[7];
            for (int j=0;j<8;++j) STEP(pad[j]);
            out[0][l]=(a+s[0])&M; out[1][l]=(b+s[1])&M;
            out[2][l]=(c+s[2])&M; out[3][l]=(d+s[3])&M;
            out[4][l]=(e+s[4])&M; out[5][l]=(f+s[5])&M;
            out[6][l]=(g+s[6])&M; out[7][l]=(h+s[7])&M;
        }
        // Retain full blocks for the low 8-bit subcube and its neighbours.
        if ((start & (start-1)) == 0) {
            int block=start ? __builtin_ctz(start)-7 : 0;
            for (int j=0;j<56;++j) {
                byte *row=j<48 ? w[16+j] : out[j-48];
                LANES slice[(block*56+j)*N+l]=row[l];
            }
        }
        // Sums record the full traversal, independently of witness searches.
        for (int j=0;j<56;++j) {
            byte *row=j<48 ? w[16+j] : out[j-48];
            unsigned total=0;
            #pragma omp simd reduction(+:total)
            for (int l=0;l<N;++l) total+=row[l];
            totals[j]+=total;
        }
        // Independent state enumeration for the offset experiment.
        for (int l=0;l<N;++l) {
            int a=w[0][l],b=w[1][l],c=w[2][l],d=w[3][l];
            int e=w[4][l],f=w[5][l],g=w[6][l],h=w[7][l];
            int p=(h+H(e,f,g)+constants[0])&M, q=G(a,b,c);
            int x=(p+q)&M, y=(p+d)&M;
            int xp=(p+T+q)&M, yp=(p+T+d)&M;
            if ((x^xp)!=T || (y^yp)!=T) return 1;
            int de=(H(y,e,f)-H(yp,e,f))&M;
            int da=(de+G(x,a,b)-G(xp,a,b))&M;
            hist[(da<<U)|de]++;
        }
    }
    for (int l=0;l<N;++l) if (err[l]) return 2;
    return 0;
}
"""


def sweep(A, directory):
    """Enumerate every free tuple and every uniform state, independently."""
    u = A.u
    constants = dict(U=u)
    for i, big, small in [(0, A.s0r, A.g0), (1, A.s1r, A.g1)]:
        constants.update({k+str(i): v for k, v in zip('RSQIJL', big+small)})
    lib = directory / f'{u}-{A.scale}.so'
    args = [os.getenv('CC', 'cc'), '-O3', '-march=native', '-fopenmp-simd',
            '-fPIC', '-shared', '-x', 'c', '-', '-o', str(lib)]
    args += [f'-D{k}={v}' for k, v in constants.items()]
    subprocess.run(args, check=True, input=KERNEL, text=True,
                   env=dict(os.environ, TMPDIR=str(directory)))
    run = ct.CDLL(str(lib)).sweep
    run.argtypes = [ct.c_uint] + [ct.c_char_p]*4 + [ct.POINTER(ct.c_ulonglong)]*2
    # Writes by different workers have disjoint block indices.
    run.argtypes = run.argtypes + [ct.POINTER(ct.c_ubyte)]
    samples = (ct.c_ubyte*((8*u-7)*56*256))()
    fixed = list(map(bytes, (A.S1, A.C, A.K, A.PAD)))

    def chunk(last):
        totals = (ct.c_ulonglong*56)()
        hist = (ct.c_ulonglong*(1 << (2*u)))()
        assert run(last, *fixed, totals, hist, samples) == 0
        return list(totals), list(hist)

    with ThreadPoolExecutor(max_workers=int(os.getenv('JOBS', '8'))) as pool:
        totals, hist = zip(*pool.map(chunk, range(1 << u)))
    sums = list(map(sum, zip(*totals)))
    counts = {str(i): n for i, n in enumerate(map(sum, zip(*hist))) if n}
    assert sum(counts.values()) == 1 << (8*u)
    verify_slices(A, bytes(samples))
    assert counts == top_histogram(A)
    return dict(states=1 << (8*u), schedule_sums=sums[:48], F8_sums=sums[48:],
                two_round_counts=counts)


def geometry():
    masks = [1 << i for i in range(8)] + [0]*8
    for j in range(16, 64):
        masks.append(masks[j-16] | masks[j-15] | masks[j-7] | masks[j-2])
    assert masks[16:23] == [3, 6, 15, 30, 63, 126, 255]
    assert all(m == 255 for m in masks[22:])
    return masks


def bases(A):
    """Deterministic catalogue, with low bits taken after 32-bit generation."""
    x = 1
    while True:
        t = []
        for _ in range(8):
            x ^= (x << 13) & 0xffffffff
            x ^= x >> 17
            x ^= (x << 5) & 0xffffffff
            t.append(x & A.mask)
        yield t


def schedule_proof(A):
    target = geometry()
    seen = [0]*64
    for n, t in enumerate(bases(A), 1):
        w = A.schedule(t + A.C)
        for i in range(8):
            v = t.copy()
            v[i] ^= A.top if n % 2 else A.mask
            for j, (x, y) in enumerate(zip(w, A.schedule(v + A.C))):
                if x != y:
                    seen[j] |= 1 << i
        if seen == target:
            return n
        if n == 1024:
            raise AssertionError((A.u, A.scale, [i for i in range(64) if seen[i] != target[i]]))


def F8(A, t):
    return A.compress(A.compress(A.S1, t + A.C, 8), A.PAD, 8)


def bit_proof(A):
    def packed(t):
        return sum(x << (i*A.u) for i, x in enumerate(F8(A, t)))

    size = 8*A.u
    missing = [(1 << size)-1]*size
    for n, t in enumerate(bases(A), 1):
        f = packed(t)
        for i, mask in enumerate(missing):
            if mask:
                v = t.copy()
                v[i//A.u] ^= 1 << (i % A.u)
                missing[i] &= ~(f ^ packed(v))
        if not any(missing):
            return n
        if n == 128:
            raise AssertionError((A.u, A.scale, missing))


def bits(x):
    return [i for i in range(x.bit_length()) if x >> i & 1]


def sigma(A, k, x):
    a, b, c = A.s1r if k else A.s0r
    return A.rotr(x, a) ^ A.rotr(x, b) ^ A.rotr(x, c)


def basis(columns):
    pivots = {}
    for v in columns:
        while v:
            p = v.bit_length()-1
            if p not in pivots:
                pivots[p] = v
                break
            v ^= pivots[p]
    return list(pivots.values())


def span(columns):
    values = [0]
    for v in basis(columns):
        values += [x ^ v for x in values]
    return values


def projections(A, k):
    cols = [sigma(A, k, 1 << b) for b in range(A.u)]

    def rank(mask):
        return len(basis(x & mask for x in cols))

    p = cols[-1]
    return dict(rotations=A.s1r if k else A.s0r, raw=A.projection(k, A.u-1),
                P=bits(p), rank=rank(A.mask), signs=rank(p),
                modular_signs=rank(p & (A.top-1)),
                joint_signs=rank(p & ((A.top >> 1)-1)),
                maximal_bits=[b for b, m in enumerate(cols)
                              if rank(m & (A.top-1)) == m.bit_count()])


def exact_word_checks(A, k):
    """Every x and every XOR mask. Both integer and modular offsets."""
    from collections import Counter
    v = [sigma(A, k, x) for x in range(A.mask+1)]
    cols = [v[1 << i] for i in range(A.u)]
    sizes = []
    for delta, m in enumerate(v):
        integer, modular = Counter(), Counter()
        for x, z in enumerate(v):
            d = v[x ^ delta]-z
            assert d == sum((1-2*((z >> i) & 1)) << i for i in bits(m))
            integer[d] += 1
            modular[d & A.mask] += 1
        for hist, mask in [(integer, m), (modular, m & (A.top-1))]:
            assert len(hist) == 1 << len(basis(c & mask for c in cols))
            assert len(set(hist.values())) == 1
        sizes.append([len(integer), len(modular)])
    return sizes


def top_branch(A, k):
    """The selector gives both top translates for each restricted sign vector."""
    m = sigma(A, k, A.top)
    columns = (sigma(A, k, 1 << i) & m for i in range(A.u))
    return {(m - 2*z + add) & A.mask for z in span(columns) for add in (0, A.top)}


def top_histogram(A):
    # Unprimed minus primed. The other six coordinates are fixed.
    left, right = top_branch(A, 1), top_branch(A, 0)
    n = len(left)*len(right)
    counts = {str((((-x-y) & A.mask) << A.u) | ((-x) & A.mask)):
              (1 << (8*A.u)) // n for x in left for y in right}
    assert len(counts) == n
    return counts


def carry_branch(A, k, b):
    """Exact support for addition by 2**b. Used only for short high parts."""
    step = 1 << b
    offsets = set()
    for x in range(0, A.mask+1, step):
        y = (x+step) & A.mask
        change = x ^ y
        m = sigma(A, k, change)
        low = (sigma(A, k, 1 << j) & m for j in range(b))
        start = sigma(A, k, x) & m
        # On the changed interval Ch allows +/- or zero, Maj copies or ignores.
        lo, hi = (-change, change) if k else (-(x & change), y & change)
        for z in span(low):
            d = m - 2*(start ^ z)
            offsets.update((d+c) & A.mask for c in range(lo, hi+1, step))
    return offsets


def brute_branch(A, k, b):
    def component(x, y, z):
        boolean = ((x & y) ^ (~x & z)) if k else ((x & y) ^ (x & z) ^ (y & z))
        return sigma(A, k, x) + boolean

    words = range(A.mask+1)
    return {(component((x+(1 << b)) & A.mask, y, z)-component(x, y, z)) & A.mask
            for x in words for y in words for z in words}


def law(A):
    p, q = projections(A, 1), projections(A, 0)
    hist = top_histogram(A)
    exponent = 2+p['joint_signs']+q['joint_signs']
    assert len(hist) == 1 << exponent
    wanted = 1 << (2+len(p['P'])+len(q['P']))
    equal = []
    # A carry through the top alone gives at least 2**(u-b) per branch.
    for b in range(max(0, A.u-4), A.u):
        branches = [carry_branch(A, k, b) for k in (1, 0)]
        if b == A.u-1:
            assert branches == [top_branch(A, k) for k in (1, 0)]
        if A.u <= 4:
            assert branches == [brute_branch(A, k, b) for k in (1, 0)]
        if len(branches[0])*len(branches[1]) == wanted:
            equal.append(b)
    row = dict(Sigma1=p, Sigma0=q, sigma0=A.g0, sigma1=A.g1,
               intersection=sorted(set(p['P']) & set(q['P'])),
               joint=len(hist), a=len({int(x) >> A.u for x in hist}),
               e=len(top_branch(A, 1)), top1_and_P2=f'1/{len(hist)}',
               equality_bits=equal)
    if A.u <= 4:
        row['integer_modular_sizes_by_delta'] = [exact_word_checks(A, k) for k in (1, 0)]
    return row


def verify_slices(A, data):
    """Certify the dependencies using entries of the actual streamed tables."""
    def read(x):
        hi, lo = x >> 8, x & 255
        assert hi & (hi-1) == 0
        start = hi.bit_length()*56*256 + lo
        row = data[start:start+56*256:256]
        return row[:48], row[48:]

    for hi in [0] + [1 << i for i in range(8, 8*A.u)]:
        for lo in (0, 1, 73, 255):
            t = [(hi | lo) >> (A.u*i) & A.mask for i in range(8)]
            w, f = read(hi | lo)
            assert list(w) == A.schedule(t + A.C)[16:]
            assert list(f) == F8(A, t)

    masks = [0]*48
    for i in range(8*A.u):
        seen = [0]*8
        for x in range(256):
            w, f = read(x)
            v, g = read(x ^ (1 << i))
            for j in range(48):
                if w[j] != v[j]:
                    masks[j] |= 1 << (i//A.u)
            for j in range(8):
                seen[j] |= f[j] ^ g[j]
        assert seen == [A.mask]*8
    assert masks == geometry()[16:]


def run_all():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    rows = {}
    for scale in ('floor', 'round'):
        for u in range(3, 33):
            A = ARX(u, scale)
            row = law(A)
            row['schedule_bases'] = schedule_proof(A)
            row['F8_bases'] = bit_proof(A)
            rows[f'{u}-{scale}'] = row
            print(u, scale, 'proved', flush=True)

    exhaustive = {}
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
        for u in (3, 4):
            for scale in ('floor', 'round'):
                key = f'{u}-{scale}'
                exhaustive[key] = sweep(ARX(u, scale), Path(directory))
                print(key, 'checked-exhaustively', flush=True)
    result = {'schedule_masks': geometry(), 'proved': rows,
              'checked-exhaustively': exhaustive}
    path = Path('results/checks.json')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    run_all()
