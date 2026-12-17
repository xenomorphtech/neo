"""Additive and parity moments of modular output offsets.

The reference batch routine returns the state before feedforward; subtraction
cancels feedforward.  All character products are reduced as integers before a
floating point angle is formed.  Exact means exhaustive integer counts, with
floating point evaluation only of roots of unity.
"""
from __future__ import annotations

import itertools
from collections import Counter
import json
import math
from pathlib import Path
import subprocess

import numpy as np
from arxw import ARX, compress_batch

ROOT = Path(__file__).resolve().parent
SEED = 20261216


def multipliers(u):
    """Nonzero residues; powers plus/minus one and reproducible random residues."""
    q = 1 << u
    small = set(range(1, min(63, q - 1) + 1))
    power = {(2**k + s) % q for k in range(1, u + 1) for s in (-1, 1)} - {0}
    rng = np.random.default_rng(SEED + u)
    random = set()
    while len(random) < min(16, q - 1):
        random.add(int(rng.integers(1, q)))
    values = sorted(small | power | random)
    return values, {str(m): [name for name, group in
                            (("small", small), ("power_pm1", power), ("random", random))
                            if m in group] for m in values}


def whole_multipliers(u):
    return [1, 3, (1 << u) - 1, (1 << u) + 1]


def parity_masks(u):
    return [1 << i for i in range(u)] + [(1 << i) | (1 << j)
              for i in range(u) for j in range(i + 1, u)]


def effective_projection(A, which, bit):
    rs = A.s1r if which == 1 else A.s0r
    return sorted(p for p in range(A.u)
                  if sum((bit - r) % A.u == p for r in rs) % 2)


def zero_cosine(m, i, u):
    """Integer test for cos(2*pi*m*2**i/2**u) == 0."""
    return (m * (1 << i)) % (1 << u) in (1 << (u - 2), 3 << (u - 2))


def sign_law_value(u, scale, m, word):
    """Corrected top-bit, two-round marginal law (power-of-two widths).

    For other widths independence is checked by exact counting, not presumed.
    The return value is the real character mean; exact roots return zero.
    """
    if word not in (0, 4):
        return float((-1)**m) if word in (1,5) else 1.0
    if m & 1:
        return 0.0
    A = ARX(u, scale)
    P = effective_projection(A, 1, u - 1)
    if word == 0:
        P = P + effective_projection(A, 0, u - 1)
    if any(zero_cosine(m, i, u) for i in P):
        return 0.0
    return math.prod(math.cos(2 * math.pi * m * 2**i / 2**u) for i in P)


def sign_law(u,scale,m,word):
    return abs(sign_law_value(u,scale,m,word))


def sign_image(A, which):
    """All attainable projection sign patterns, including linear dependencies."""
    P=effective_projection(A,which,A.u-1)
    rots=A.s1r if which==1 else A.s0r
    image={0}
    for i in range(A.u):
        v=0
        for r in rots: v ^= A.rotr(1 << i,r)
        pattern=sum(((v>>p)&1)<<j for j,p in enumerate(P))
        image |= {x^pattern for x in tuple(image)}
    return P,sorted(image)


def rotation_factor_zero(A,which,m):
    """Exact zero criterion, also when selected sign forms are dependent."""
    m%=1 << A.u
    if not m:return False
    t=A.u-2-((m&-m).bit_length()-1)
    P=effective_projection(A,which,A.u-1)
    if t not in P:return False
    rots=A.s1r if which==1 else A.s0r
    basis={}
    for p in sorted(p for p in P if p<=t):
        row=0
        for r in rots:row ^= 1 << ((p+r)%A.u)
        while row:
            pivot=row.bit_length()-1
            if pivot not in basis:break
            row ^= basis[pivot]
        independent=bool(row)
        if independent:basis[row.bit_length()-1]=row
        if p==t:return independent
    return False


def top_marginal_zero(A,m,word):
    m%=1 << A.u
    if m==0 or word not in (0,4):return False
    return bool((m&1) or rotation_factor_zero(A,1,m) or
                (word==0 and rotation_factor_zero(A,0,m)))


def top_two_round_classes(u,scale):
    """Exact class counting for the top-bit, two-active-round experiment."""
    A=ARX(u,scale); q=1 << u; T=A.top
    P1,I1=sign_image(A,1); P0,I0=sign_image(A,0)
    def signed(P,image):
        return [sum((1-2*((v>>j)&1))*(1<<p) for j,p in enumerate(P)) for v in image]
    counts=Counter()
    for x,y,C,M in itertools.product(signed(P1,I1),signed(P0,I0),(0,1),(0,1)):
        counts[((x+y+T*(C+M))%q,T,0,0,(x+T*C)%q,T,0,0)]+=1
    return counts,dict(P1=P1,P0=P0,rank1=int(math.log2(len(I1))),rank0=int(math.log2(len(I0))),
                       independent1=len(I1)==2**len(P1),independent0=len(I0)==2**len(P0))


def class_character(classes,u,m,word=None):
    total=sum(classes.values()); modulus=1 << (u if word is not None else 8*u)
    if m%modulus==0:return 1+0j
    order=modulus//math.gcd(m,modulus)
    residues=Counter()
    for delta,count in classes.items():
        value=delta[word] if word is not None else sum(v << (u*w) for w,v in enumerate(delta))
        residues[value%order]+=count
    if all(n==residues.get(r^(order//2),0) for r,n in residues.items()):return 0j
    z=0j
    for delta,count in classes.items():
        value=delta[word] if word is not None else sum(v << (u*w) for w,v in enumerate(delta))
        angle=2*math.pi*((m*value)%modulus)/modulus
        z += count*complex(math.cos(angle),math.sin(angle))
    return z/total


def three_round_top_e_hist(u,scale):
    """Exact marginal class count: 2*q**3 classes instead of q**8 states.

    The baseline e after round two is fresh uniform conditional on initial
    (e,f,g).  Its offset is Sigma(e)-Sigma(e xor top)+top*C, where C is fair
    independent of (e,f).  The third-round e offset depends only on these
    three words and C; all omitted coordinates have equal multiplicity.
    """
    A=ARX(u,scale);q=1 << u;mask=np.uint32(q-1);T=np.uint32(A.top)
    counts=np.zeros(q,dtype=np.uint64);N=2*q**3
    def sig(v):return A.rotr(v,A.s1r[0])^A.rotr(v,A.s1r[1])^A.rotr(v,A.s1r[2])
    def ch(e,f,g):return (e&f)^(~e&g)
    for begin in range(0,N,1 << 18):
        x=np.arange(begin,min(begin+(1 << 18),N),dtype=np.uint32)
        e2=x&mask;e=(x>>np.uint32(u))&mask;f=(x>>np.uint32(2*u))&mask;C=x>>np.uint32(3*u)
        d2=(sig(e)-sig(e^T)+T*C)&mask
        e2p=(e2-d2)&mask
        d3=(sig(e2)-sig(e2p)+ch(e2,e,f)-ch(e2p,e^T,f))&mask
        counts += np.bincount(d3,minlength=q).astype(np.uint64)
    assert int(counts.sum())==N
    return counts,N


def one_hist_character(counts,m):
    """Marginal magnitude with exact cyclotomic zero detection."""
    counts=np.asarray(counts,dtype=np.uint64);q=len(counts);m%=q
    if m==0:return 1.
    order=q//math.gcd(m,q)
    reduced=counts.reshape(q//order,order).sum(axis=0)
    if np.array_equal(reduced[:order//2],reduced[order//2:]):return 0.
    return float(abs(np.fft.ifft(counts)[m]*q/int(counts.sum())))


def histogram_moments(counts, u, N, exact=True):
    """All marginal moments from integer offset histograms, shape (8, 2**u)."""
    q = 1 << u
    counts = np.asarray(counts, dtype=np.uint64)
    prob = counts / float(N)
    ms, classes = multipliers(u)
    ft = np.fft.ifft(prob, axis=1) * q
    zeros = np.zeros((8, len(ms)), dtype=bool)
    for j, m in enumerate(ms):
        order = q // math.gcd(m, q)
        reduced = counts.reshape(8, q // order, order).sum(axis=1)
        zeros[:, j] = np.all(reduced[:, :order//2] == reduced[:, order//2:], axis=1)
        ft[zeros[:, j], m] = 0
    m1 = np.abs(ft[:, ms])
    xs = np.arange(q, dtype=np.uint64)
    m2 = np.empty((8, len(ms), u))
    for j, m in enumerate(ms):
        product = (xs * np.uint64(m)) & np.uint64(q - 1)
        for i in range(u):
            m2[:, j, i] = prob @ ((product >> np.uint64(i)) & 1).astype(float) - .5
    alphas = parity_masks(u)
    gf = np.empty((8, len(alphas)))
    parity = np.array([v.bit_count() & 1 for v in range(q)], dtype=np.int8)
    for j, a in enumerate(alphas):
        gf[:, j] = abs(prob @ (1 - 2 * parity[np.arange(q) & a]))
    wi, mi = np.unravel_index(np.argmax(m1), m1.shape)
    w2, mi2, bi = np.unravel_index(np.argmax(abs(m2)), m2.shape)
    wg, ai = np.unravel_index(np.argmax(gf), gf.shape)
    return dict(multipliers=ms, multiplier_classes=classes,
                m1=m1.tolist(), m1_ratio=(m1 * math.sqrt(N)).tolist(),
                m1_complex=np.stack([ft[:,ms].real,ft[:,ms].imag],axis=-1).tolist(),
                m1_exact_zero=zeros.tolist() if exact else None,
                m2_bias=m2.tolist(), m2_z=(m2 * (2 * math.sqrt(N))).tolist(),
                gf2_masks=alphas, gf2=gf.tolist(),
                maxima=dict(m1=dict(value=float(m1[wi, mi]), word=int(wi), m=ms[mi],
                                    ratio=float(m1[wi, mi] * math.sqrt(N))),
                            m2=dict(bias=float(m2[w2, mi2, bi]), word=int(w2), m=ms[mi2],
                                    bit=int(bi), z=float(abs(m2[w2, mi2, bi]) * 2 * math.sqrt(N))),
                            gf2=dict(value=float(gf[wg, ai]), word=int(wg), alpha=alphas[ai],
                                     ratio=float(gf[wg, ai] * math.sqrt(N)))))


def continue_states(X, u, scale, t, block_word=0):
    A = ARX(u, scale)
    a,b,c,d,e,f,g,h = (X[:, k] for k in range(8))
    def sigma(v, rots):
        return A.rotr(v,rots[0]) ^ A.rotr(v,rots[1]) ^ A.rotr(v,rots[2])
    t1=(h+sigma(e,A.s1r)+((e&f)^(~e&g))+np.uint32(A.K[t])+np.uint32(block_word)) & np.uint32(A.mask)
    t2=(sigma(a,A.s0r)+((a&b)^(a&c)^(b&c))) & np.uint32(A.mask)
    return np.stack([(t1+t2)&A.mask,a,b,c,(d+t1)&A.mask,e,f,g],axis=1)


def sampled_offsets(u, scale, bit, rounds, N, seed):
    """Common uniform post-injection states, reused across round counts."""
    if not rounds or min(rounds)<1 or max(rounds)>16:
        raise ValueError("the first-block experiment requires rounds in 1..16")
    A = ARX(u,scale)
    rng = np.random.default_rng(seed)
    X = rng.integers(0,1 << u,(N,8),dtype=np.uint32)
    Y = X.copy()
    Y[:,[0,4]] = (Y[:,[0,4]]+np.uint32(1 << bit)) & np.uint32(A.mask)
    for r in range(1,max(rounds)+1):
        if r > 1:
            t=r-1
            block_word=A.top if t==8 else (32*u&A.mask) if t==15 else 0
            X=continue_states(X,u,scale,t,block_word)
            Y=continue_states(Y,u,scale,t,block_word)
        if r in rounds:
            yield r, ((X.astype(np.uint64)-Y.astype(np.uint64)) & np.uint64(A.mask)).astype(np.uint32)


def whole_character(D, u, m):
    """Multiply in radix 2**u, retaining all carries before taking an angle.

    m <= 2**u+1 here.  Each intermediate fits uint64 even at width 32.
    Floating conversion discards only bits below the precision of the angle.
    """
    q=1 << u; mask=np.uint64(q-1)
    low=np.uint64(m&(q-1)); high=np.uint64(m>>u)
    carry=np.zeros(len(D),dtype=np.uint64)
    prev=np.zeros(len(D),dtype=np.uint64)
    fraction=np.zeros(len(D),dtype=np.float64)
    for w in range(8):
        original=D[:,w].astype(np.uint64)
        v=original*low+prev*high+carry
        digit=v&mask; carry=v>>np.uint64(u); prev=original
        fraction=(fraction+digit.astype(np.float64))/q
    angle=(2*np.pi)*fraction
    return np.cos(angle).mean()+1j*np.sin(angle).mean()


BYTE_BITS=((np.arange(256,dtype=np.uint16)[:,None] >> np.arange(8)) & 1).astype(np.uint64)


def sampled_moments(D,u):
    """Character means, exact empirical bit counts, and packed parity counts."""
    N=len(D); ms,classes=multipliers(u); alphas=parity_masks(u)
    m1=np.empty((8,len(ms))); complex_means=np.empty((8,len(ms),2))
    m2=np.empty((8,len(ms),u)); gf=np.empty((8,len(alphas)))
    for w in range(8):
        x=np.ascontiguousarray(D[:,w])
        values, frequencies=np.unique(x,return_counts=True)
        if len(values) < N//4:
            eval_x=values
            weights=frequencies.astype(np.float64)/N
        else:
            eval_x=x
            weights=None
        packed=[]
        for i in range(u):
            packed.append(np.packbits(((x >> np.uint32(i))&1).astype(np.uint8),bitorder="little"))
        for j,alpha in enumerate(alphas):
            indices=[i for i in range(u) if (alpha>>i)&1]
            z=packed[indices[0]]
            if len(indices)==2: z=z^packed[indices[1]]
            ones=int(np.bitwise_count(z).sum())
            gf[w,j]=abs(1-2*ones/N)
        for j,m in enumerate(ms):
            product=eval_x*np.uint32(m)
            if u<32: product &= np.uint32((1 << u)-1)
            angle=product.astype(np.float64)*(2*np.pi/(1 << u))
            if weights is None:
                re=float(np.cos(angle).mean()); im=float(np.sin(angle).mean())
            else:
                re=float(np.cos(angle) @ weights); im=float(np.sin(angle) @ weights)
            complex_means[w,j]=(re,im); m1[w,j]=math.hypot(re,im)
            for by in range((u+7)//8):
                counts=np.bincount(((product>>np.uint32(by*8))&255).astype(np.int16),
                                   weights=None if weights is None else frequencies,minlength=256).astype(np.uint64)
                nbits=min(8,u-by*8)
                m2[w,j,by*8:by*8+nbits]=(counts @ BYTE_BITS[:,:nbits])/float(N)-.5
    wi,mi=np.unravel_index(np.argmax(m1),m1.shape)
    w2,mi2,bi=np.unravel_index(np.argmax(abs(m2)),m2.shape)
    wg,ai=np.unravel_index(np.argmax(gf),gf.shape)
    return dict(multipliers=ms,multiplier_classes=classes,m1=m1.tolist(),
                m1_complex=complex_means.tolist(),m1_ratio=(m1*math.sqrt(N)).tolist(),
                m2_bias=m2.tolist(),m2_z=(m2*(2*math.sqrt(N))).tolist(),
                gf2_masks=alphas,gf2=gf.tolist(),
                m3=[dict(m=m,real=float(z.real),imag=float(z.imag),value=float(abs(z)),ratio=float(abs(z)*math.sqrt(N)))
                    for m in whole_multipliers(u) for z in [whole_character(D,u,m)]],
                maxima=dict(m1=dict(value=float(m1[wi,mi]),word=int(wi),m=ms[mi],ratio=float(m1[wi,mi]*math.sqrt(N))),
                            m2=dict(bias=float(m2[w2,mi2,bi]),word=int(w2),m=ms[mi2],bit=int(bi),
                                    z=float(abs(m2[w2,mi2,bi])*2*math.sqrt(N))),
                            gf2=dict(value=float(gf[wg,ai]),word=int(wg),alpha=alphas[ai],ratio=float(gf[wg,ai]*math.sqrt(N)))))


def add_informative_maximum(cell):
    """Keep requested M2 maximum and separately omit product-forced zero bits."""
    ms=cell["multipliers"]; u=cell["u"]; N=cell["N"]
    cell["gf2_zero_mask"]=dict(alpha=0,value=1.,ratio=math.sqrt(N),note="constant character, listed separately")
    cell["maxima"]["gf2_including_zero"]=dict(value=1.,word=0,alpha=0,ratio=math.sqrt(N))
    biases=np.asarray(cell["m2_bias"])
    candidate=abs(biases).copy()
    for j,m in enumerate(ms):
        v2=(m&-m).bit_length()-1
        candidate[:,j,:v2]=-1
    w,j,i=np.unravel_index(np.argmax(candidate),candidate.shape)
    cell["maxima"]["m2_informative"]=dict(bias=float(biases[w,j,i]),word=int(w),m=ms[j],
                                           bit=int(i),z=float(candidate[w,j,i]*2*math.sqrt(N)))
    a=np.asarray(cell["m1"])
    if "histograms" in cell:
        variable=np.count_nonzero(np.asarray(cell["histograms"]),axis=1)>1
    else:
        variable=a[:,ms.index(1)]<1-1e-12
    eligible=np.where(variable[:,None],a,-1)
    if np.any(variable):
        w,j=np.unravel_index(np.argmax(eligible),eligible.shape)
        cell["maxima"]["m1_variable_word"]=dict(value=float(a[w,j]),word=int(w),m=ms[j],
                                                  ratio=float(a[w,j]*math.sqrt(N)))
    cell["m2_forced_zero_bits"]={str(m):(m&-m).bit_length()-1 for m in ms}
    return cell


CPP = r'''
#include <array>
#include <vector>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <complex>
#include <algorithm>
#include <random>
#include <chrono>
using U=uint32_t;
using Z=std::complex<double>;
const double PI=acos(-1.0);
const U KK[]={0x428A2F98,0x71374491,0xB5C0FBCF,0xE9B5DBA5,0x3956C25B,0x59F111F1,
0x923F82A4,0xAB1C5ED5,0xD807AA98,0x12835B01,0x243185BE,0x550C7DC3,0x72BE5D74,
0x80DEB1FE,0x9BDC06A7,0xC19BF174};
int u; U mask; std::array<int,3> p1,p0;
U rot(U x,int r){return r?((x>>r)|(x<<(u-r)))&mask:x;}
int scale(int r,int round){return u==32?r:round?std::min(u-1,std::max(1,(r*u+16)/32)):r*u/32;}
void step(std::array<U,8>&s,int t,U block){
 U a=s[0],b=s[1],c=s[2],d=s[3],e=s[4],f=s[5],g=s[6],h=s[7];
 U t1=(h+(rot(e,p1[0])^rot(e,p1[1])^rot(e,p1[2]))+((e&f)^(~e&g))+(KK[t]&mask)+block)&mask;
 U t2=((rot(a,p0[0])^rot(a,p0[1])^rot(a,p0[2]))+((a&b)^(a&c)^(b&c)))&mask;
 s={(t1+t2)&mask,a,b,c,(d+t1)&mask,e,f,g};
}
template<int W,int ROUND> struct Model {
 static constexpr U mask=(U(1)<<W)-1;
 static constexpr int sc(int r){return ROUND?std::min(W-1,std::max(1,(r*W+16)/32)):r*W/32;}
 template<int R> static inline U rt(U x){if constexpr(R==0)return x;else return ((x>>R)|(x<<(W-R)))&mask;}
 static inline void step(std::array<U,8>&s,int t,U block=0){
  U a=s[0],b=s[1],c=s[2],d=s[3],e=s[4],f=s[5],g=s[6],h=s[7];
  U t1=(h+(rt<sc(6)>(e)^rt<sc(11)>(e)^rt<sc(25)>(e))+((e&f)^(~e&g))+(KK[t]&mask)+block)&mask;
  U t2=((rt<sc(2)>(a)^rt<sc(13)>(a)^rt<sc(22)>(a))+((a&b)^(a&c)^(b&c)))&mask;
  s={(t1+t2)&mask,a,b,c,(d+t1)&mask,e,f,g};
 }
};
// Exact enumerator, one injection-bit/scale cell.  Range arguments permit disjoint partitions.
template<int WIDTH, int ROUNDING,int MAXROUND=6> int run(int argc,char**argv){
 constexpr int u=WIDTH; constexpr U mask=(U(1)<<u)-1;
 int bit=atoi(argv[3]);
 uint64_t begin=strtoull(argv[4],0,10),end=strtoull(argv[5],0,10);
 const int nr=MAXROUND-1,q=1<<u,packbits=8*u,chunkbits=packbits/2;
 const uint64_t chunkmask=(uint64_t(1)<<chunkbits)-1;
 U ms[]={1,3,(U(1)<<u)-1,(U(1)<<u)+1};
 const uint64_t quarter=uint64_t(1)<<(chunkbits-2);
 std::vector<std::array<Z,4>> hi(quarter);
 for(int m=0;m<4;++m){
  for(uint64_t j=0;j<quarter;++j){
   double a=2*PI*std::ldexp(double(ms[m])*j,-chunkbits);
   hi[j][m]=Z(cos(a),sin(a));
  }
 }
 std::vector<uint64_t> hist(nr*8*q,0);
 double re[nr][4]={},im[nr][4]={};
 const uint64_t dperiod=uint64_t(1)<<(4*u);
 const bool reduce_first=begin%dperiod==0 && end%dperiod==0;
 auto tic=std::chrono::steady_clock::now();
 for(uint64_t x=begin;x<end;++x){
  std::array<U,8>a,b;for(int k=0;k<8;++k)a[k]=(x>>(u*k))&mask;
  b=a;b[0]=(b[0]+(U(1)<<bit))&mask;b[4]=(b[4]+(U(1)<<bit))&mask;
  for(int rr=0;rr<nr;++rr){
   int t=rr+1;U block=t==8?(U(1)<<(u-1)):t==15?((32*u)&mask):0;
   Model<WIDTH,ROUNDING>::step(a,t,block);Model<WIDTH,ROUNDING>::step(b,t,block);
   // The second-round offset does not depend on initial d.  On aligned
   // ranges, integrate that coordinate once with its exact multiplicity.
   if(rr==0 && reduce_first && ((x>>(3*u))&mask))continue;
   unsigned weight=(rr==0 && reduce_first)?q:1;
   uint64_t packed=0;
   for(int w=0;w<8;++w){U d=(a[w]-b[w])&mask;hist[(rr*8+w)*q+d]+=weight;packed|=uint64_t(d)<<(u*w);}
   uint64_t l=packed&chunkmask,h=packed>>chunkbits;
   double theta=std::ldexp(2*PI*double(l),-packbits);
   unsigned quadrant=h>>(chunkbits-2);h&=quarter-1;
   for(int m=0;m<4;++m){
    double t=theta*ms[m],tt=t*t;
    // Here |t| < .014.  The omitted Taylor terms are below 4e-20.
    double ar=1+tt*(-.5+tt*(1./24+tt*(-1./720)));
    double ai=t*(1+tt*(-1./6+tt*(1./120+tt*(-1./5040))));
    double hr=hi[h][m].real(),ii=hi[h][m].imag();
    unsigned k=(quadrant*ms[m])&3;
    double br=(k&1)?-ii:hr,bi=(k&1)?hr:ii;
    if(k&2){br=-br;bi=-bi;}
    re[rr][m]+=(ar*br-ai*bi)*weight;im[rr][m]+=(ar*bi+ai*br)*weight;
   }
  }
 }
 fprintf(stderr,"count=%llu seconds=%.6f\n",(unsigned long long)(end-begin),std::chrono::duration<double>(std::chrono::steady_clock::now()-tic).count());
 printf("{\"N\":%llu,\"hist\":[",(unsigned long long)(end-begin));
 for(int rr=0;rr<nr;++rr){if(rr)printf(",");printf("[");for(int w=0;w<8;++w){if(w)printf(",");printf("[");for(int v=0;v<q;++v){if(v)printf(",");printf("%llu",(unsigned long long)hist[(rr*8+w)*q+v]);}printf("]");}printf("]");}
 printf("],\"whole_sum\":[");
 for(int rr=0;rr<nr;++rr){if(rr)printf(",");printf("[");for(int m=0;m<4;++m){if(m)printf(",");printf("[%.17g,%.17g]",re[rr][m],im[rr][m]);}printf("]");}printf("]}\n");return 0;
}
int main(int argc,char**argv){
 int width=atoi(argv[1]),rounding=atoi(argv[2]);
 if(width==3 && argc>6 && atoi(argv[6])==16)return rounding?run<3,1,16>(argc,argv):run<3,0,16>(argc,argv);
 if(width==3)return rounding?run<3,1>(argc,argv):run<3,0>(argc,argv);
 if(width==4)return rounding?run<4,1>(argc,argv):run<4,0>(argc,argv);
 fprintf(stderr,"Exact backend supports widths 3 and 4\n");return 2;
}
'''


def build_exact():
    build = ROOT / "results" / "build"
    build.mkdir(parents=True, exist_ok=True)
    source, binary = build / "exact.cc", build / "exact"
    source.write_text(CPP)
    temporary = binary.with_suffix(".new")
    subprocess.run(["g++", "-O3", "-std=gnu++17", "-march=native", str(source), "-o", str(temporary)], check=True)
    temporary.replace(binary)
    return binary


def selfcheck():
    rng = np.random.default_rng(SEED)
    for u in (3, 4, 5, 8, 32):
        for scale in ("floor", "round"):
            A = ARX(u, scale)
            S = rng.integers(0, 1 << u, (64, 8), dtype=np.uint32)
            B = [0]*8 + [A.top] + [0]*6 + [32*u & A.mask]
            for b in (1, u-1):
                Bp = B.copy(); Bp[0] ^= 1 << b
                X = compress_batch(S, B, 1, u, scale)
                Xp = X.copy()
                Xp[:, [0, 4]] = (Xp[:, [0, 4]] + np.uint32(1 << b)) & np.uint32(A.mask)
                for r in (1, 2, 6, 16):
                    original = (compress_batch(S, B, r, u, scale).astype(np.int64) -
                                compress_batch(S, Bp, r, u, scale).astype(np.int64)) & A.mask
                    # Continue from a uniform post-injection state, with constants at t=1.
                    def continuation(V):
                        a,b_,c,d,e,f,g,h = [V[:, k].copy() for k in range(8)]
                        def rot(v,n):
                            return A.rotr(v,n)
                        for t in range(1,r):
                            t1=(h+(rot(e,A.s1r[0])^rot(e,A.s1r[1])^rot(e,A.s1r[2]))+
                                ((e&f)^(~e&g))+np.uint32(A.K[t])+np.uint32(B[t])) & np.uint32(A.mask)
                            t2=((rot(a,A.s0r[0])^rot(a,A.s0r[1])^rot(a,A.s0r[2]))+
                                ((a&b_)^(a&c)^(b_&c))) & np.uint32(A.mask)
                            a,b_,c,d,e,f,g,h=(t1+t2)&A.mask,a,b_,c,(d+t1)&A.mask,e,f,g
                        return np.stack([a,b_,c,d,e,f,g,h],1)
                    got=(continuation(X).astype(np.int64)-continuation(Xp).astype(np.int64)) & A.mask
                    assert np.array_equal(original,got),(u,scale,b,r)
    D=rng.integers(0,1 << 32,(64,8),dtype=np.uint32)
    D[-1,:]=np.uint32(2**32-1)
    for m in whole_multipliers(32):
        modulus=1 << 256
        z=sum(complex(math.cos(a),math.sin(a)) for row in D for a in
              [2*math.pi*((sum(int(v) << (32*w) for w,v in enumerate(row))*m)%modulus)/modulus])/len(D)
        assert abs(z-whole_character(D,32,m))<2e-14
    for u in range(3,9):
        for scale in ("floor","round"):
            A=ARX(u,scale);classes,info=top_two_round_classes(u,scale)
            for m in range(1,1 << u):
                for w in (0,4):
                    assert top_marginal_zero(A,m,w)==(class_character(classes,u,m,w)==0j),(u,scale,m,w)
    return {"continuation_parity": "OK", "whole_integer_product_parity": "OK",
            "zero_criterion_all_small_multipliers": "OK", "seed": SEED}


def backend_check():
    binary=build_exact();maxerr=0.
    for u in (3,4):
        N=1 << (4*u);ix=np.arange(N,dtype=np.uint64)
        for scale in ("floor","round"):
            for bit in range(u):
                max_round=16 if u==3 and bit in (1,2) else 6
                raw=json.loads(subprocess.check_output([str(binary),str(u),str(int(scale=="round")),
                                                        str(bit),"0",str(N),str(max_round)],stderr=subprocess.DEVNULL))
                X=np.stack([(ix>>np.uint64(u*k))&((1 << u)-1) for k in range(8)],1).astype(np.uint32)
                Y=X.copy();Y[:,[0,4]]=(Y[:,[0,4]]+np.uint32(1 << bit)) & np.uint32((1 << u)-1)
                for ri in range(max_round-1):
                    t=ri+1;block=(1 << (u-1)) if t==8 else ((32*u)&((1 << u)-1)) if t==15 else 0
                    X=continue_states(X,u,scale,t,block);Y=continue_states(Y,u,scale,t,block)
                    D=(X-Y)&np.uint32((1 << u)-1)
                    hist=np.stack([np.bincount(D[:,w],minlength=1 << u) for w in range(8)])
                    assert np.array_equal(hist,raw["hist"][ri]),(u,scale,bit,ri)
                    for mi,m in enumerate(whole_multipliers(u)):
                        err=abs(whole_character(D,u,m)-complex(*raw["whole_sum"][ri][mi])/N)
                        maxerr=max(maxerr,err)
                        assert err<1e-9,(u,scale,bit,ri,m,err)
                empirical=sampled_moments(D,u);from_hist=histogram_moments(hist,u,N)
                for key in ("m1","m2_bias","gf2"):
                    assert np.allclose(empirical[key],from_hist[key],atol=2e-14),key
    return dict(counter_reference_parity="OK",sampled_histogram_parity="OK",max_whole_abs_error=maxerr)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(); p.add_argument("--selftest", action="store_true")
    p.add_argument("--build", action="store_true")
    args = p.parse_args()
    if args.selftest: print(json.dumps(selfcheck()))
    if args.build: print(build_exact())
