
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
