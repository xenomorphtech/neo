
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <chrono>
#include <algorithm>
#include <vector>
#include <omp.h>
using U64=uint64_t;
static U64 mix(U64 x) {
 x += 0x9e3779b97f4a7c15ULL;
 x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
 x=(x^(x>>27))*0x94d049bb133111ebULL;
 return x^(x>>31);
}
struct State { unsigned a,b,c,d,e,f,g,h; };
template<int U> inline void step(State &x,unsigned k,const unsigned *s1,const unsigned*s0) {
 constexpr unsigned m=(1u<<U)-1;
 unsigned t1=(x.h+s1[x.e]+((x.e&x.f)^((~x.e)&x.g))+k)&m;
 unsigned t2=(s0[x.a]+((x.a&x.b)^(x.a&x.c)^(x.b&x.c)))&m;
 x={ (t1+t2)&m,x.a,x.b,x.c,(x.d+t1)&m,x.e,x.f,x.g};
}
template<int U> inline U64 key(const State&x,const State&y,int r) {
 constexpr unsigned m=(1u<<U)-1;
 unsigned v[8]={(x.a-y.a)&m,(x.b-y.b)&m,(x.c-y.c)&m,(x.d-y.d)&m,
                (x.e-y.e)&m,(x.f-y.f)&m,(x.g-y.g)&m,(x.h-y.h)&m};
 U64 k=0; int n=std::min(r-1,4);
 for(int i=0;i<n;i++) k=(k<<U)|v[i];
 for(int i=0;i<n;i++) k=(k<<U)|v[i+4];
 return k;
}
template<int U> void calculate(int mode,U64 N,int threads,unsigned q,unsigned*s1,unsigned*s0,unsigned*k,U64 seed,const char*prefix,int maxr) {
 constexpr U64 m=(1u<<U)-1;
 omp_set_num_threads(threads);
 if(mode==0 && U<=4) {
   // Thread-local small histograms; one shared large histogram.
   U64 n2=1ULL<<(2*U),n3=1ULL<<(4*U),n4=1ULL<<(6*U),n5=1ULL<<(8*std::min(U,4));
   std::vector<std::vector<uint32_t>> h2(threads,std::vector<uint32_t>(n2));
   std::vector<std::vector<uint32_t>> h3(threads,std::vector<uint32_t>(n3));
   std::vector<std::vector<uint32_t>> h4(threads,std::vector<uint32_t>(n4));
   auto h5=maxr==5?(uint32_t*)calloc(n5,sizeof(uint32_t)):nullptr;
   if(maxr==5 && !h5) {fprintf(stderr,"allocation failed\n");exit(2);}
   auto begin=std::chrono::steady_clock::now();
   // No logical input batch exceeds 2^24 states; no state arrays are materialised.
   for(U64 lo=0;lo<N;lo+=(1ULL<<24)) {
     U64 hi=std::min<U64>(N,lo+(1ULL<<24));
     #pragma omp parallel
     {
       int t=omp_get_thread_num();
       auto *c2=h2[t].data(),*c3=h3[t].data(),*c4=h4[t].data();
       #pragma omp for schedule(static)
       for(U64 ii=lo;ii<hi;ii++) {
         U64 i=(U==4 && N<(1ULL<<32))?((ii*0x9e3779b1ULL)&0xffffffffULL):ii;
         State x={(unsigned)(i&m),(unsigned)((i>>U)&m),(unsigned)((i>>(2*U))&m),(unsigned)((i>>(3*U))&m),
                  (unsigned)((i>>(4*U))&m),(unsigned)((i>>(5*U))&m),(unsigned)((i>>(6*U))&m),(unsigned)((i>>(7*U))&m)};
         State y=x; y.a=(y.a+q)&m; y.e=(y.e+q)&m;
         step<U>(x,k[0],s1,s0);step<U>(y,k[0],s1,s0);c2[key<U>(x,y,2)]++;
         step<U>(x,k[1],s1,s0);step<U>(y,k[1],s1,s0);c3[key<U>(x,y,3)]++;
         step<U>(x,k[2],s1,s0);step<U>(y,k[2],s1,s0);c4[key<U>(x,y,4)]++;
         if(maxr==5) {
         step<U>(x,k[3],s1,s0);step<U>(y,k[3],s1,s0);
         U64 z=key<U>(x,y,5);
         #pragma omp atomic update
         h5[z]++;
         }
       }
     }
     fprintf(stderr,"progress %llu/%llu states %.6f seconds\n",(unsigned long long)hi,(unsigned long long)N,std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count());fflush(stderr);
   }
   double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();
   fprintf(stderr,"enumeration %.6f seconds\n",seconds);
   for(int r=2;r<=maxr;r++) {
     U64 L=1ULL<<(2*(r-1)*U),support=0,maxcount=0,maxkey=0,total=0;
     long double squares=0,sumclogc=0;
     std::vector<uint32_t> merged;
     uint32_t *h;
     if(r==5) h=h5;
     else {
       auto &hh=r==2?h2:(r==3?h3:h4);
       merged.resize(L);
       #pragma omp parallel for schedule(static)
       for(U64 i=0;i<L;i++) {U64 v=0;for(int t=0;t<threads;t++) v+=hh[t][i];merged[i]=(uint32_t)v;}
       h=merged.data();
     }
     for(U64 i=0;i<L;i++) { U64 v=h[i];if(!v)continue; total+=v;support++;
       if(v>maxcount){maxcount=v;maxkey=i;}
       squares+=(long double)v*v;sumclogc+=(long double)v*log2l(v);
     }
     char name[4096];snprintf(name,sizeof(name),"%s_r%d.json",prefix,r);
     FILE*f=fopen(name,"w");
     fprintf(f,"{\"r\":%d,\"n\":%llu,\"support\":%llu,\"max_count\":%llu,\"max_key\":%llu,\"sum_squares\":%.0Lf,\"entropy\":%.17Lg,\"enumeration_seconds\":%.9f}",r,(unsigned long long)total,(unsigned long long)support,(unsigned long long)maxcount,(unsigned long long)maxkey,squares,log2l(N)-sumclogc/N,seconds);fclose(f);
     if(r<=3) {snprintf(name,sizeof(name),"%s_r%d.bin",prefix,r);f=fopen(name,"wb");fwrite(h,sizeof(uint32_t),L,f);fclose(f);}
   }
   free(h5);
 } else {
   // A state sample is generated once, then reused for all active lengths.
   std::vector<U64> out[4];for(auto &v:out)v.resize(N);
   #pragma omp parallel for schedule(static)
   for(U64 i=0;i<N;i++) {
     if(mode==2) {
       U64 state=(i*0x9e3779b1ULL)&0xffffffffULL;
       U64 first=mix(state^((U64)s1[0]|((U64)s1[1]<<32)))&0xffffffffULL;
       U64 second=mix(state^((U64)s0[0]|((U64)s0[1]<<32)))&0xffffffffULL;
       U64 delta=0;
       for(int word=0;word<8;word++)
         delta|=(((first>>(4*word))-(second>>(4*word)))&15ULL)<<(4*word);
       out[0][i]=0;out[1][i]=delta;
       continue;
     }
     U64 z=mix(seed+i);
     State x={(unsigned)(z&m),(unsigned)((z>>U)&m),(unsigned)((z>>(2*U))&m),(unsigned)((z>>(3*U))&m),
              (unsigned)((z>>(4*U))&m),(unsigned)((z>>(5*U))&m),(unsigned)((z>>(6*U))&m),(unsigned)((z>>(7*U))&m)};
     State y=x;y.a=(y.a+q)&m;y.e=(y.e+q)&m;
     for(int r=2;r<=maxr;r++){step<U>(x,k[r-2],s1,s0);step<U>(y,k[r-2],s1,s0);out[r-2][i]=key<U>(x,y,r);}
   }
   for(int r=2;r<=maxr;r++) {
     auto &v=out[r-2];std::sort(v.begin(),v.end());
     U64 support=0,maxcount=0,maxkey=0;long double squares=0,sl=0;
     for(U64 i=0;i<N;) {U64 j=i+1;while(j<N&&v[j]==v[i])j++;U64 c=j-i;support++;
       if(c>maxcount){maxcount=c;maxkey=v[i];}squares+=(long double)c*c;sl+=(long double)c*log2l(c);i=j;
     }
     char name[4096];snprintf(name,sizeof(name),"%s_r%d.json",prefix,r);FILE*f=fopen(name,"w");
     fprintf(f,"{\"r\":%d,\"n\":%llu,\"support\":%llu,\"max_count\":%llu,\"max_key\":%llu,\"sum_squares\":%.0Lf,\"entropy\":%.17Lg}",r,(unsigned long long)N,(unsigned long long)support,(unsigned long long)maxcount,(unsigned long long)maxkey,squares,log2l(N)-sl/N);fclose(f);
   }
 }
}
int main(int argc,char**argv) {
 if(argc!=2)return 1;FILE*f=fopen(argv[1],"r");
 int u,mode,threads,maxr;U64 N,seed;unsigned q,s1[256],s0[256],k[4];char prefix[4096];
 fscanf(f,"%d%d%llu%d%u%llu%s",&u,&mode,(unsigned long long*)&N,&threads,&q,(unsigned long long*)&seed,prefix);
 for(int i=0;i<(1<<u);i++)fscanf(f,"%u",s1+i);
 for(int i=0;i<(1<<u);i++)fscanf(f,"%u",s0+i);
 for(int i=0;i<4;i++)fscanf(f,"%u",k+i);fscanf(f,"%d",&maxr);fclose(f);
 switch(u){case 3:calculate<3>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;
 case 4:calculate<4>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;
 case 5:calculate<5>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;
 case 6:calculate<6>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;
 case 7:calculate<7>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;
 case 8:calculate<8>(mode,N,threads,q,s1,s0,k,seed,prefix,maxr);break;default:return 2;}
}
