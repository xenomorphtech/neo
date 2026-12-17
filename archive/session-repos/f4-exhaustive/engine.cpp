#include <cstdint>
#include <cstdlib>
#include <vector>
#include <unordered_map>
#include <map>
#include <fstream>
#include <algorithm>
#include <cstring>
#include <stdexcept>
static constexpr int LANES=256;
struct Config {int u,R; uint32_t init[8],maskx[8],P[28],tail[32],K[64];};
template<int U> inline uint32_t rot(uint32_t x,int n){constexpr uint32_t M=(1u<<U)-1; return n ? ((x>>n)|(x<<(U-n)))&M : x;}
template<int U> void run(const Config &cfg,const uint64_t *keys,int n,uint64_t *out,uint64_t *off){
 constexpr uint32_t M=(1u<<U)-1;
 alignas(64) uint32_t W[64][LANES],S[8][LANES],A[8][LANES],V[8][LANES],O[8][LANES];
 const int R=cfg.R;
 auto compress=[&](bool variable,const uint32_t *block){
   for(int t=0;t<16;t++) {
     if(variable && t<8) {
       for(int i=0;i<n;i++) W[t][i]=((keys[i]>>((7-t)*U))&M)^cfg.maskx[t];
     } else {
       uint32_t v=variable?cfg.P[t-8]:block[t];
       for(int i=0;i<n;i++) W[t][i]=v;
     }
   }
   for(int t=16;t<R;t++) {
     #pragma GCC ivdep
     for(int i=0;i<n;i++) {
       auto x=W[t-15][i],y=W[t-2][i];
       auto g0=rot<U>(x,7*U/32)^rot<U>(x,18*U/32)^(x>>std::min(U-1,3*U/32));
       auto g1=rot<U>(y,17*U/32)^rot<U>(y,19*U/32)^(y>>std::min(U-1,10*U/32));
       W[t][i]=(W[t-16][i]+g0+W[t-7][i]+g1)&M;
     }
   }
   std::memcpy(A,S,sizeof(A));
   for(int t=0;t<R;t++) {
     uint32_t k=cfg.K[t];
     #pragma GCC ivdep
     for(int i=0;i<n;i++) {
       auto a=A[0][i],b=A[1][i],c=A[2][i],d=A[3][i],e=A[4][i],f=A[5][i],g=A[6][i],h=A[7][i];
       auto s1=rot<U>(e,6*U/32)^rot<U>(e,11*U/32)^rot<U>(e,25*U/32);
       auto s0=rot<U>(a,2*U/32)^rot<U>(a,13*U/32)^rot<U>(a,22*U/32);
       auto t1=(h+s1+((e&f)^((~e)&g))+k+W[t][i])&M;
       auto t2=(s0+((a&b)^(a&c)^(b&c)))&M;
       A[0][i]=(t1+t2)&M; A[1][i]=a; A[2][i]=b; A[3][i]=c;
       A[4][i]=(d+t1)&M; A[5][i]=e; A[6][i]=f; A[7][i]=g;
     }
   }
   for(int j=0;j<8;j++) for(int i=0;i<n;i++) S[j][i]=(S[j][i]+A[j][i])&M;
 };
 for(int j=0;j<8;j++) for(int i=0;i<n;i++) S[j][i]=cfg.init[j];
 compress(true,nullptr); compress(false,cfg.tail);
 std::memcpy(V,S,sizeof(V));
 compress(false,cfg.tail+16); std::memcpy(O,S,sizeof(O));
 std::memcpy(S,V,sizeof(S));
 uint32_t block[16]; std::memcpy(block,cfg.tail+16,sizeof(block)); block[4]=1u<<(3*U/4);
 compress(false,block);
 for(int i=0;i<n;i++) {
   uint64_t a=0,d=0;
   for(int j=0;j<8;j++){a=(a<<U)|O[j][i];d=(d<<U)|((O[j][i]-S[j][i])&M);}
   out[i]=a;off[i]=d;
 }
}
extern "C" void calculate(Config *cfg,uint64_t *keys,uint64_t count,uint64_t *out,uint64_t *off){
 for(uint64_t i=0;i<count;i+=LANES){int n=std::min<uint64_t>(LANES,count-i);
 switch(cfg->u){case 3:run<3>(*cfg,keys+i,n,out+i,off+i);break;case 4:run<4>(*cfg,keys+i,n,out+i,off+i);break;case 5:run<5>(*cfg,keys+i,n,out+i,off+i);break;}}
}
struct Hist {
 uint64_t size; bool sparse; uint8_t *data=nullptr;
 std::unordered_map<uint64_t,uint64_t> extra;
 Hist(uint64_t n,bool s):size(n),sparse(s){if(!s){data=(uint8_t*)calloc(n,1);if(!data)throw std::bad_alloc();}}
 ~Hist(){free(data);}
 void add(uint64_t k){if(sparse){extra[k]++;}else{uint8_t v=data[k]++;if(v==255)extra[k]+=256;}}
 uint64_t get(uint64_t k){if(sparse)return extra[k]; auto it=extra.find(k);return data[k]+(it==extra.end()?0:it->second);}
};
extern "C" void *hist_new(uint64_t n,int sparse){return new Hist(n,sparse);}
extern "C" void hist_del(void *p){delete (Hist*)p;}
extern "C" void hist_add(void *p,uint64_t *keys,uint64_t n,uint64_t modulus){auto h=(Hist*)p; if(modulus){for(uint64_t i=0;i<n;i++)h->add(keys[i]%modulus);}else{for(uint64_t i=0;i<n;i++)h->add(keys[i]);}}
extern "C" void hist_save(void *p,const char *path){
 auto h=(Hist*)p;std::map<uint64_t,uint64_t> spectrum;uint64_t best=0,bkey=0;
 if(h->sparse){spectrum[0]=h->size-h->extra.size();for(auto kv:h->extra){spectrum[kv.second]++;if(kv.second>best||(kv.second==best&&kv.first<bkey)){best=kv.second;bkey=kv.first;}}}
 else {
  uint64_t bins[256]={};
  for(uint64_t i=0;i<h->size;i++){auto v=h->data[i];bins[v]++;if(v>best){best=v;bkey=i;}}
  for(int i=0;i<256;i++)spectrum[i]=bins[i];
  for(auto kv:h->extra){auto base=h->data[kv.first];spectrum[base]--;auto count=base+kv.second;spectrum[count]++;if(count>best||(count==best&&kv.first<bkey)){best=count;bkey=kv.first;}}
 }
 std::ofstream f(path);f<<"{\"size\":"<<h->size<<",\"top_count\":"<<best<<",\"top_key\":"<<bkey<<",\"zero_key_count\":"<<h->get(0)<<",\"spectrum\":[";
 bool first=true;for(auto kv:spectrum)if(kv.second){if(!first)f<<",";first=false;f<<"["<<kv.first<<","<<kv.second<<"]";}f<<"]}\n";
}
