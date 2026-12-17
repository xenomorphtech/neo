"""Phase 5 shared helpers: characters, offset sampling, the fold to Z/(2^u - 1).

Conventions follow experiments/arxw.py and archive/session-repos/f3-spectrum:
  * state words 0..7 = (a,b,c,d,e,f,g,h); an output offset D = X - Y mod 2^u per word
  * additive character chi_m(x) = exp(2 pi i m x / 2^u), product m*x reduced mod 2^u as an
    integer before any angle is formed (same as f3-spectrum sampled_moments)
  * chord a = (a_0..a_7): chi_a(D) = prod_j chi_{a_j}(D_j) = exp(2 pi i (sum_j a_j D_j)/2^u)
  * connected part  conn(a) = E[chi_a(D)] - prod_j E[chi_{a_j}(D_j)]   (zero for independent words)
  * fold(x) = x mod (2^u - 1): the end-around-carry map; rotr(x, r) -> 2^(-r) fold(x) mod 2^u-1
"""
from __future__ import annotations

import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from arxw import ARX, compress_batch  # noqa: E402

SEED = 20261216
U32 = np.uint32


# ----------------------------------------------------------------------------- multipliers

def multipliers(u=32, n_random=16, seed=SEED):
    """Character indices probed at width u: 1..62, all powers of two, 2^k +- 1, top-bit | small, randoms.

    The pure powers and the top-bit harmonics are the (k a, b) family of direction3 G2:
    characters of the form k * 2^(u-1) are the ones a nonlinearity generates from a top-bit tone.
    """
    q = 1 << u
    S = set(range(1, min(63, q - 1) + 1))
    S |= {1 << k for k in range(u)}
    S |= {(1 << k) + s for k in range(u) for s in (-1, 1)}
    S |= {(1 << (u - 1)) + s for s in range(-4, 5)} if u >= 3 else set()
    rng = np.random.default_rng(seed + u)
    random = set()
    while len(random) < n_random and q > 130:
        v = int(rng.integers(63, q))
        if v not in S:
            random.add(v)
    classes = {m: [n for n, grp in (("small", set(range(1, min(63, q - 1) + 1))), ("power2", {1 << k for k in range(u)}),
                                    ("power2_pm1", {(1 << k) + s for k in range(u) for s in (-1, 1)}),
                                    ("top_pm4", {(1 << (u - 1)) + s for s in range(-4, 5)} if u >= 3 else set()),
                                    ("random", random)) if m in grp] for m in S | random}
    ms = sorted(v % q for v in S | random if v % q)
    return ms, classes


# ----------------------------------------------------------------------------- characters

def char_matrix(x, ms, u, weights=None):
    """(len(ms), N) complex64 with rows exp(2 pi i m x_n / 2^u).  x: (N,) uint32/uint64."""
    x = np.asarray(x, dtype=np.uint64)
    out = np.empty((len(ms), len(x)), dtype=np.complex64)
    for i, m in enumerate(ms):
        p = (x * np.uint64(m)) & np.uint64((1 << u) - 1)
        ang = p.astype(np.float64) * (2.0 * math.pi / (1 << u))
        if weights is None:
            out[i] = np.cos(ang) + 1j * np.sin(ang)
        else:
            out[i] = (np.cos(ang) + 1j * np.sin(ang)) * weights
    return out


def char_means(x, ms, u):
    """E[chi_m(x)] for each m: (len(ms),) complex128."""
    x = np.asarray(x, dtype=np.uint64)
    out = np.empty(len(ms), dtype=np.complex128)
    for i, m in enumerate(ms):
        p = (x * np.uint64(m)) & np.uint64((1 << u) - 1)
        ang = p.astype(np.float64) * (2.0 * math.pi / (1 << u))
        out[i] = (np.cos(ang).mean() + 1j * np.sin(ang).mean())
    return out


def chord_connected(Z, mu, N, words=8, block_diag=False):
    """Connected chord matrix from Z ((words*len(ms), N) complex64) and marginal means mu.

    Returns conn (K, K) complex128 = Z Z^T / N - mu mu^T (no conjugation: a chord is a product of
    two positive-frequency characters).  The diagonal word-blocks (same word) are masked to 0 unless
    block_diag is set.
    """
    S = (Z @ Z.T) / np.float32(N)
    conn = S.astype(np.complex128) - np.outer(mu, mu)
    K = Z.shape[0]
    if not block_diag:
        per = K // words
        for w in range(words):
            conn[w * per:(w + 1) * per, w * per:(w + 1) * per] = 0
    return conn


# ----------------------------------------------------------------------------- offset sampling

def continue_states(X, u, scale, t, block_word=0):
    """One more round on a batch of states (pre-feedforward), as in f3-spectrum.continue_states."""
    A = ARX(u, scale)
    a, b, c, d, e, f, g, h = (X[:, k] for k in range(8))
    m = np.uint32(A.mask)
    def sigma(v, rots):
        return A.rotr(v, rots[0]) ^ A.rotr(v, rots[1]) ^ A.rotr(v, rots[2])
    t1 = (h + sigma(e, A.s1r) + ((e & f) ^ (~e & g)) + np.uint32(A.K[t]) + np.uint32(block_word)) & m
    t2 = (sigma(a, A.s0r) + ((a & b) ^ (a & c) ^ (b & c))) & m
    return np.stack([(t1 + t2) & m, a, b, c, (d + t1) & m, e, f, g], axis=1)


def block_word_at(t, u, scale):
    A = ARX(u, scale)
    return A.top if t == 8 else (32 * u & A.mask) if t == 15 else 0


def continue_states_w(X, u, scale, t, block_words):
    """One more round with a per-sample message word: block_words is an (N,) uint32 array."""
    A = ARX(u, scale)
    a, b, c, d, e, f, g, h = (X[:, k] for k in range(8))
    m = np.uint32(A.mask)
    def sigma(v, rots):
        return A.rotr(v, rots[0]) ^ A.rotr(v, rots[1]) ^ A.rotr(v, rots[2])
    t1 = (h + sigma(e, A.s1r) + ((e & f) ^ (~e & g)) + np.uint32(A.K[t]) + block_words.astype(np.uint32)) & m
    t2 = (sigma(a, A.s0r) + ((a & b) ^ (a & c) ^ (b & c))) & m
    return np.stack([(t1 + t2) & m, a, b, c, (d + t1) & m, e, f, g], axis=1)


def nonce_states(S1, T, C, r_list, u=32, scale="floor", schedule=True):
    """The keyed nonce map at word width u: fixed public state S1 (8 ints), free words T (N,8),
    public half C (8 ints).  Yields (r, state_r) (pre-feedforward, (N,8) uint32) for r in r_list.
    Rounds 0..15 read t_0..t_7 then C_0..C_7; rounds >= 16 use the real schedule expansion on the
    16 block words (per sample) when schedule=True."""
    A = ARX(u, scale)
    m = np.uint32(A.mask)
    N = T.shape[0]
    w = [T[:, j].astype(np.uint32).copy() for j in range(8)] + [np.full(N, v & A.mask, dtype=np.uint32) for v in C]
    x = np.broadcast_to(np.array(S1, dtype=np.uint32), (N, 8)).copy()
    rl = sorted(r_list)
    for r in range(1, max(rl) + 1):
        t = r - 1
        if t >= 16:
            if not schedule:
                raise ValueError("rounds > 16 need the schedule")
            if t - 16 < len(w) - 16:
                bw = w[t]
            else:
                s0 = A.rotr(w[t - 15], A.g0[0]) ^ A.rotr(w[t - 15], A.g0[1]) ^ (w[t - 15] >> np.uint32(A.g0[2]))
                s1 = A.rotr(w[t - 2], A.g1[0]) ^ A.rotr(w[t - 2], A.g1[1]) ^ (w[t - 2] >> np.uint32(A.g1[2]))
                nw = (w[t - 16] + s0 + w[t - 7] + s1) & m
                w.append(nw); bw = nw
        else:
            bw = w[t]
        x = continue_states_w(x, u, scale, t, bw)
        if r in rl:
            yield r, x


def sampled_offsets(u, scale, bit, rounds, N, seed):
    """Post-injection uniform states; Y = X + 2^bit in words 0 and 4 (the one-active-round law).
    Yields (r, D_r) with D_r = X_r - Y_r mod 2^u as an (N, 8) uint32 array, for each r in rounds.
    The first-block experiment: block words at t = 8 (0x80) and t = 15 (length); r <= 16."""
    if max(rounds) > 16:
        raise ValueError("first-block experiment: rounds in 1..16")
    rng = np.random.default_rng(seed)
    X = rng.integers(0, 1 << u, (N, 8), dtype=np.uint32)
    Y = X.copy()
    Y[:, [0, 4]] = (Y[:, [0, 4]] + np.uint32(1 << bit)) & np.uint32((1 << u) - 1)
    m64 = np.uint64((1 << u) - 1)
    for r in range(1, max(rounds) + 1):
        if r > 1:
            bw = block_word_at(r - 1, u, scale)
            X = continue_states(X, u, scale, r - 1, bw)
            Y = continue_states(Y, u, scale, r - 1, bw)
        if r in rounds:
            yield r, ((X.astype(np.uint64) - Y.astype(np.uint64)) & m64).astype(np.uint32)


def all_states_u3():
    """All 2^24 states at u = 3 as an (2^24, 8) uint32 array (word k = bits 3k..3k+2)."""
    n = 1 << 24
    out = np.empty((n, 8), dtype=np.uint32)
    for k in range(8):
        out[:, k] = (np.arange(n, dtype=np.uint32) >> np.uint32(3 * k)) & np.uint32(7)
    return out


def pack_offsets(D, u):
    """Pack an (N, 8) offset array into one integer index (8*u bits) for joint histograms."""
    out = np.zeros(len(D), dtype=np.uint64)
    for w in range(8):
        out |= D[:, w].astype(np.uint64) << np.uint64(u * w)
    return out


def joint_spectrum_u3(D_list, rounds):
    """Exact full 8-D chord and Walsh spectra of the offset law at u = 3 over all 2^24 states.

    D_list: list of (N, 8) uint32 offsets (N = 2^24 exhaustive).  Returns per r the (8,8,..,8)
    additive spectrum A[a_0..a_7] = E[chi_a(D)] and the Walsh spectrum W[alpha_0..alpha_7].
    """
    res = {}
    for r, D in zip(rounds, D_list):
        idx = pack_offsets(D, 3)
        hist = np.bincount(idx, minlength=1 << 24).astype(np.float32).reshape((8,) * 8) / np.float32(len(D))
        A = (np.fft.ifft2(hist.astype(np.complex64), axes=(0, 1, 2, 3, 4, 5, 6, 7)) * np.float32(1 << 24))   # E[chi_a] at index a
        # Walsh: FWHT along each axis
        W = hist.copy()
        for ax in range(8):
            W = np.moveaxis(W, ax, -1)
            h = W.shape[-1] // 2
            a, b = W[..., :h].copy(), W[..., h:].copy()
            W = np.concatenate([a + b, a - b], axis=-1)
            W = np.moveaxis(W, -1, ax)
        res[r] = dict(additive=A, walsh=W)
    return res


# ----------------------------------------------------------------------------- fold / Mellin

def factor(n):
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d); n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


def primitive_root(p):
    if p == 2:
        return 1
    phi = p - 1
    for g in range(2, p):
        if all(pow(g, phi // q, p) != 1 for q in set(factor(phi))):
            return g
    raise RuntimeError


def fold(x, u):
    """x mod (2^u - 1) for x in [0, 2^u): equals x except x = 2^u - 1 -> 0 (the double fibre)."""
    x = np.asarray(x, dtype=np.int64)
    M = (1 << u) - 1
    return np.where(x == M, 0, x)


def mellin_tables(u):
    """Everything needed to evaluate multiplicative characters of Z/(2^u - 1): prime factors,
    generators, discrete-log tables, and the exponent vectors of 2 (for rotation eigenvalues)."""
    M = (1 << u) - 1
    ps = factor(M)
    tabs = []
    for p in ps:
        g = primitive_root(p)
        log = np.zeros(p, dtype=np.int64)
        v = 1
        for e in range(p - 1):
            log[v] = e
            v = v * g % p
        tabs.append(dict(p=p, g=g, log=log, order=p - 1, log2=int(log[2 % p]) if p > 2 else 0))
    return dict(M=M, ps=ps, tabs=tabs)


def mellin_char(x, u, tabs, ks):
    """Multiplicative character psi_k(x) = prod_i exp(2 pi i k_i log_{g_i}(x mod p_i) / (p_i - 1)).
    x: int64 array in [0, 2^u).  Non-units (x divisible by some p_i) and the double fibre give 0.
    Returns complex128 array."""
    x = np.asarray(x, dtype=np.int64)
    ang = np.zeros(x.shape, dtype=np.float64)
    unit = np.ones(x.shape, dtype=bool)
    for tab, k in zip(tabs["tabs"], ks):
        p = tab["p"]
        r = x % p
        unit &= r != 0
        ang += (tab["log"][r] * k) % (p - 1) / (p - 1)
    out = np.exp(2j * np.pi * ang)
    out[~unit] = 0
    return out


# ----------------------------------------------------------------------------- exact C backend

CPP = r'''
#include <array>
#include <vector>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>
#include <atomic>
using U=uint32_t;
const U KK[]={0x428A2F98,0x71374491,0xB5C0FBCF,0xE9B5DBA5,0x3956C25B,0x59F111F1,0x923F82A4,0xAB1C5ED5,
0xD807AA98,0x12835B01,0x243185BE,0x550C7DC3,0x72BE5D74,0x80DEB1FE,0x9BDC06A7,0xC19BF174,
0xE49B69C1,0xEFBE4786,0x0FC19DC6,0x240CA1CC,0x2DE92C6F,0x4A7484AA,0x5CB0A9DC,0x76F988DA,
0x983E5152,0xA831C66D,0xB00327C8,0xBF597FC7,0xC6E00BF3,0xD5A79147,0x06CA6351,0x14292967,
0x27B70A85,0x2E1B2138,0x4D2C6DFC,0x53380D13,0x650A7354,0x766A0ABB,0x81C2C92E,0x92722C85,
0xA2BFE8A1,0xA81A664B,0xC24B8B70,0xC76C51A3,0xD192E819,0xD6990624,0xF40E3585,0x106AA070,
0x19A4C116,0x1E376C08,0x2748774C,0x34B0BCB5,0x391C0CB3,0x4ED8AA4A,0x5B9CCA4F,0x682E6FF3,
0x748F82EE,0x78A5636F,0x84C87814,0x8CC70208,0x90BEFFFA,0xA4506CEB,0xBEF9A3F7,0xC67178F2};
static int u, R; static U mask, top; static int s1[3], s0[3];
static inline U rot(U x,int r){r%=u;return r?((x>>r)|(x<<(u-r)))&mask:x;}
static inline int sc(int r,int round){return u==32?r:round?std::min(u-1,std::max(1,(r*u+16)/32)):r*u/32;}
static void setup(int u_,int round_){u=u_;mask=(U(1)<<u)-1;top=1<<(u-1);
 int S1[3]={6,11,25},S0[3]={2,13,22};for(int k=0;k<3;k++){s1[k]=sc(S1[k],round_)%u;s0[k]=sc(S0[k],round_)%u;}}
static inline U sig1(U e){return rot(e,s1[0])^rot(e,s1[1])^rot(e,s1[2]);}
static inline U sig0(U a){return rot(a,s0[0])^rot(a,s0[1])^rot(a,s0[2]);}
struct St{U w[8];};
static inline void step(St&s,int t,U block){
 U a=s.w[0],b=s.w[1],c=s.w[2],d=s.w[3],e=s.w[4],f=s.w[5],g=s.w[6],h=s.w[7];
 U t1=(h+sig1(e)+((e&f)^(~e&g))+(KK[t]&mask)+block)&mask;
 U t2=(sig0(a)+((a&b)^(a&c)^(b&c)))&mask;
 s.w[0]=(t1+t2)&mask;s.w[1]=a;s.w[2]=b;s.w[3]=c;s.w[4]=(d+t1)&mask;s.w[5]=e;s.w[6]=f;s.w[7]=g;}
static inline U blockword(int t){return t==8?top:t==15?((32*u)&mask):0;}
static inline int popc(unsigned x){return __builtin_popcount(x);}
// ---------------------------------------------------------------------------
// mode 0: chords.  Enumerate all 2^(8u) post-injection states, Y = X + 2^bit in words 0,4.
// For r = 1..R-1 further rounds accumulate the 2-D joint histograms of all 28 word pairs and
// the 3-D joint histograms of all 56 word triples of the offset D = X - Y.
// ---------------------------------------------------------------------------
struct Pair{int i,j;}; struct Tri{int i,j,k;};
static void chords(int u_,int round_,int bit,int R_,int nthreads){
 setup(u_,round_);R=R_;int q=1<<u;
 std::vector<Pair> P; std::vector<Tri> T;
 for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)P.push_back({i,j});
 for(int i=0;i<8;i++)for(int j=i+1;j<8;j++)for(int k=j+1;k<8;k++)T.push_back({i,j,k});
 size_t np=P.size(),nt=T.size();
 // hist2[r][pair][di*q+dj], hist3[r][tri][di*q*q+dj*q+dk]
 std::vector<uint64_t> h2((size_t)(R-1)*np*q*q,0), h3((size_t)(R-1)*nt*q*q*q,0);
 uint64_t total=0; std::atomic<uint64_t> next{0}; uint64_t N=1ULL<<(8*u);
 std::vector<std::vector<uint64_t>> l2s(nthreads), l3s(nthreads); std::vector<uint64_t> cnts(nthreads,0);
 auto worker=[&](int tid){
  std::vector<uint64_t>&l2=l2s[tid]; std::vector<uint64_t>&l3=l3s[tid];
  l2.assign((size_t)(R-1)*np*q*q,0); l3.assign((size_t)(R-1)*nt*q*q*q,0);
  uint64_t n; uint64_t cnt=0;
  while((n=next.fetch_add(1))<N){
   St x; for(int k=0;k<8;k++)x.w[k]=(n>>(u*k))&mask;
   St y=x; y.w[0]=(y.w[0]+(1u<<bit))&mask; y.w[4]=(y.w[4]+(1u<<bit))&mask;
   for(int r=1;r<R;r++){step(x,r,blockword(r));step(y,r,blockword(r));
    U d[8];for(int w=0;w<8;w++)d[w]=(x.w[w]-y.w[w])&mask;
    size_t base=(size_t)(r-1)*np*q*q;
    for(size_t pi=0;pi<np;pi++)l2[base+pi*q*q+d[P[pi].i]*q+d[P[pi].j]]++;
    base=(size_t)(r-1)*nt*q*q*q;
    for(size_t ti=0;ti<nt;ti++)l3[base+ti*q*q*q+d[T[ti].i]*q*q+d[T[ti].j]*q+d[T[ti].k]]++;}
   cnt++;}
  cnts[tid]=cnt;};
 std::vector<std::thread> th;for(int t=0;t<nthreads;t++)th.emplace_back(worker,t);for(auto&t:th)t.join();
 for(int t=0;t<nthreads;t++){ // serial merge after join (no concurrent updates)
  for(size_t i=0;i<h2.size();i++)h2[i]+=l2s[t][i];
  for(size_t i=0;i<h3.size();i++)h3[i]+=l3s[t][i];
  total+=cnts[t];}
 if(total!=N){fprintf(stderr,"COUNT MISMATCH %llu != %llu\n",(unsigned long long)total,(unsigned long long)N);return;}
 // print JSON: {"N":..., "u":..,"bit":..,"R":..,"pairs":[[i,j],..],"triples":[..],"h2":[r][pair][...],"h3":[r][tri][...]}
 printf("{\"N\":%llu,\"u\":%d,\"bit\":%d,\"R\":%d,\"pairs\":[",(unsigned long long)total,u,bit,R);
 for(size_t i=0;i<np;i++)printf("%s[%d,%d]",i?",":"",P[i].i,P[i].j);printf("],\"triples\":[");
 for(size_t i=0;i<nt;i++)printf("%s[%d,%d,%d]",i?",":"",T[i].i,T[i].j,T[i].k);printf("],\"h2\":[");
 for(int r=1;r<R;r++){printf("%s[",r>1?",":"");for(size_t pi=0;pi<np;pi++){printf("%s[",pi?",":"");
  for(int v=0;v<q*q;v++)printf("%s%llu",v?",":"",(unsigned long long)h2[(size_t)(r-1)*np*q*q+pi*q*q+v]);printf("]");}printf("]");}
 printf("],\"h3\":[");
 for(int r=1;r<R;r++){printf("%s[",r>1?",":"");for(size_t ti=0;ti<nt;ti++){printf("%s[",ti?",":"");
  for(int v=0;v<q*q*q;v++)printf("%s%llu",v?",":"",(unsigned long long)h3[(size_t)(r-1)*nt*q*q*q+ti*q*q*q+v]);printf("]");}printf("]");}
 printf("]}\n");
}
// ---------------------------------------------------------------------------
// mode 1: nonce-map cross-spectrum blocks.  State S1 fixed (public), block = t (8 free words) | C
// (8 fixed public words).  Enumerate all t; for r = 1..R record the 2-D joint histograms of
// (t_j, out_i) for all 64 (j,i) and of (sum_j t_j mod 2^u, out_i) for the 8 i.
// ---------------------------------------------------------------------------
static void nonce(int u_,int round_,int R_,int nthreads,uint64_t S1_,uint64_t C_){
 setup(u_,round_);R=R_;int q=1<<u;
 U S1[8],C[8];for(int k=0;k<8;k++){S1[k]=(S1_>>(u*k))&mask;C[k]=(C_>>(u*k))&mask;}
 std::vector<uint64_t> h((size_t)R*72*q*q,0); std::atomic<uint64_t> next{0}; uint64_t N=1ULL<<(8*u); uint64_t total=0;
 std::vector<std::vector<uint64_t>> ls(nthreads); std::vector<uint64_t> cnts(nthreads,0);
 auto worker=[&](int tid){
  std::vector<uint64_t>&l=ls[tid]; l.assign((size_t)R*72*q*q,0); uint64_t n,cnt=0;
  while((n=next.fetch_add(1))<N){
   St x; for(int k=0;k<8;k++)x.w[k]=S1[k];
   U t[8]; for(int k=0;k<8;k++)t[k]=(n>>(u*k))&mask;
   U ts=0;for(int k=0;k<8;k++)ts=(ts+t[k])&mask;
   for(int r=1;r<=R;r++){U bw=r<=8?t[r-1]:C[r-9];step(x,r-1,bw);
    size_t base=(size_t)(r-1)*72*q*q;
    for(int j=0;j<8;j++)for(int i=0;i<8;i++)l[base+(j*8+i)*q*q+t[j]*q+x.w[i]]++;
    for(int i=0;i<8;i++)l[base+(64+i)*q*q+ts*q+x.w[i]]++;}
   cnt++;}
  cnts[tid]=cnt;};
 std::vector<std::thread> th;for(int t=0;t<nthreads;t++)th.emplace_back(worker,t);for(auto&t:th)t.join();
 for(int t=0;t<nthreads;t++){for(size_t i=0;i<h.size();i++)h[i]+=ls[t][i]; total+=cnts[t];}
 if(total!=N){fprintf(stderr,"COUNT MISMATCH\n");return;}
 printf("{\"N\":%llu,\"u\":%d,\"R\":%d,\"q\":%d,\"h\":[",(unsigned long long)total,u,R,q);
 for(size_t i=0;i<(size_t)R*72;i++){printf("%s[",i?",":"");for(int v=0;v<q*q;v++)printf("%s%llu",v?",":"",(unsigned long long)h[i*q*q+v]);printf("]");}
 printf("]}\n");
}
int main(int argc,char**argv){
 int mode=atoi(argv[1]),u=atoi(argv[2]),round=atoi(argv[3]);int nth=argc>7?atoi(argv[7]):12;
 if(mode==0){chords(u,round,atoi(argv[4]),atoi(argv[5]),nth);return 0;}
 if(mode==1){nonce(u,round,atoi(argv[4]),nth,strtoull(argv[5],0,10),strtoull(argv[6],0,10));return 0;}
 return 2;}
'''


def build_backend(name="gexact"):
    build = HERE / "results" / "build"
    build.mkdir(parents=True, exist_ok=True)
    src, binary = build / f"{name}.cc", build / name
    src.write_text(CPP)
    tmp = binary.with_suffix(".new")
    subprocess.run(["g++", "-O3", "-std=gnu++17", "-march=native", "-pthread", str(src), "-o", str(tmp)], check=True)
    tmp.replace(binary)
    return binary


def pack_constants(u):
    A = ARX(u, "floor")
    S1 = int(np.uint64(sum(int(v) << (u * k) for k, v in enumerate(A.S1))))
    C = int(np.uint64(sum(int(v) << (u * k) for k, v in enumerate(A.C))))
    return S1, C


def json_default(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError
