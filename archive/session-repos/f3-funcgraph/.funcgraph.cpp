
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <random>
#include <unordered_map>
#include <vector>
#include <omp.h>
using namespace std;
struct Map {
 int u,R; uint64_t mask; uint32_t kw[64],s0[32],s1[32];
 uint64_t operator()(uint64_t x) const {
  uint32_t a=x&mask,b=(x>>u)&mask,c=(x>>(2*u))&mask,d=(x>>(3*u))&mask;
  uint32_t e=(x>>(4*u))&mask,f=(x>>(5*u))&mask,g=(x>>(6*u))&mask,h=(x>>(7*u))&mask;
  for(int t=0;t<R;t++) {
   uint32_t t1=(h+s1[e]+((e&f)^((~e)&g))+kw[t])&mask;
   uint32_t t2=(s0[a]+((a&b)^(a&c)^(b&c)))&mask;
   h=g;g=f;f=e;e=(d+t1)&mask;d=c;c=b;b=a;a=(t1+t2)&mask;
  }
  uint32_t v[8]={a,b,c,d,e,f,g,h};uint64_t y=0;
  for(int j=0;j<8;j++)y|=uint64_t((v[j]+(x>>(j*u)))&mask)<<(j*u);
  return y;
 }
};
extern "C" uint64_t evaluate(int u,int R,const uint32_t*kw,const uint32_t*s0,const uint32_t*s1,uint64_t x) {
 Map m; m.u=u;m.R=R;m.mask=(1<<u)-1;copy(kw,kw+64,m.kw);copy(s0,s0+(1<<u),m.s0);copy(s1,s1+(1<<u),m.s1);return m(x);
}
extern "C" void longest_mixture(int limit,const double* p,double* out){
 long double first=0,second=0;
 #pragma omp parallel for num_threads(8) reduction(+:first,second) schedule(dynamic,32)
 for(int k=0;k<limit;k++){
  vector<double> a(limit+1,1.0);long double survival=0;
  for(int n=k+1;n<=limit;n++){
   a[n]=a[n-1]-a[n-k-1]/n;
   survival+=(long double)p[n]*(1-a[n]);
  }
  first+=survival;second+=(2*k+1)*survival;
 }
 out[0]=first;out[1]=second;
}
uint64_t mix(uint64_t x){x+=0x9e3779b97f4a7c15ULL;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);}
int main(int argc,char**argv){
 cout.precision(17);
 string mode=argv[1];int u=stoi(argv[2]),R=stoi(argv[3]);uint64_t seed=stoull(argv[4]);int starts=stoi(argv[5]);uint64_t cap=stoull(argv[6]);
 Map m;m.u=u;m.R=R;m.mask=(1<<u)-1;
 for(auto &v:m.kw)cin>>v;for(int j=0;j<(1<<u);j++)cin>>m.s0[j];for(int j=0;j<(1<<u);j++)cin>>m.s1[j];
 uint64_t N=1ULL<<(8*u),nmask=N-1;auto begin=chrono::steady_clock::now();
 omp_set_num_threads(8);
 if(mode=="table"||mode=="random-table"){
  vector<uint32_t> f(N),deg(N,0),q(N),depth(N,0);mt19937_64 rng(seed);
  if(mode=="random-table")for(uint64_t i=0;i<N;i++)f[i]=rng()&nmask;
  else {
   #pragma omp parallel for schedule(static)
   for(uint64_t i=0;i<N;i++)f[i]=m(i);
  }
  uint64_t collision_a=0,collision_b=0,collision_target=0;bool collision=false;
  for(uint64_t i=0;i<N;i++){auto x=f[i];if(!deg[x])q[x]=i;else if(!collision){collision=true;collision_a=q[x];collision_b=i;collision_target=x;}deg[x]++;}
  vector<uint64_t> hist(*max_element(deg.begin(),deg.end())+1,0);
  for(auto x:deg)hist[x]++;
  uint64_t head=0,tail=0;for(uint64_t i=0;i<N;i++)if(!deg[i])q[tail++]=i;
  while(head<tail){auto v=q[head++];if(--deg[f[v]]==0)q[tail++]=f[v];}
  vector<uint32_t> lengths;vector<uint64_t> reps;
  for(uint64_t i=0;i<N;i++)if(deg[i]){uint32_t len=0,v=i;do{deg[v]=0;len++;v=f[v];}while(v!=i);lengths.push_back(len);reps.push_back(i);}
  vector<uint64_t> basins(lengths.size(),0);
  for(size_t j=0;j<reps.size();j++){uint32_t v=reps[j];do{deg[v]=j;v=f[v];}while(v!=reps[j]);basins[j]=lengths[j];}
  long double sum=0,sum2=0;uint32_t maxdepth=0;
  for(uint64_t j=tail;j>0;j--){auto v=q[j-1];depth[v]=depth[f[v]]+1;deg[v]=deg[f[v]];basins[deg[v]]++;sum+=depth[v];sum2+=(long double)depth[v]*depth[v];maxdepth=max(maxdepth,depth[v]);}
  cout<<"{\"N\":"<<N<<",\"cyclic_nodes\":"<<N-tail<<",\"number_cycles\":"<<lengths.size()<<",\"connected_components\":"<<lengths.size()<<",\"longest_cycle\":"<<*max_element(lengths.begin(),lengths.end())<<",\"tail_sum\":"<<(uint64_t)sum<<",\"squared_tail_sum\":"<<(uint64_t)sum2<<",\"mean_tail\":"<<(double)(sum/N)<<",\"mean_squared_tail\":"<<(double)(sum2/N)<<",\"max_tail\":"<<maxdepth<<",\"collision_witness\":["<<collision_a<<","<<collision_b<<","<<collision_target<<"],\"indegree_histogram\":[";
  for(size_t j=0;j<hist.size();j++)cout<<(j?",":"")<<hist[j];cout<<"],\"cycles\":[";
  for(size_t j=0;j<lengths.size();j++)cout<<(j?",":"")<<"["<<reps[j]<<","<<lengths[j]<<","<<basins[j]<<"]";cout<<"],\"samples\":[";
  uint64_t sample_seed=seed^(mode=="random-table"?0x91e10da5c79e7b1dULL:0ULL);
  mt19937_64 sample_rng(sample_seed);
  for(int j=0;j<starts;j++){uint32_t x=sample_rng()&nmask;auto c=deg[x];cout<<(j?",":"")<<"{\"start\":"<<x<<",\"tail\":"<<depth[x]<<",\"cycle_length\":"<<lengths[c]<<",\"cycle_id\":"<<reps[c]<<",\"rho\":"<<uint64_t(depth[x])+lengths[c]<<",\"exceeded_cap\":0}";}cout<<"],\"sample_seed\":"<<sample_seed;
 }else{
  bool reference=(mode=="random-walk");
  // Lazy independent uniform outputs give an exact random-mapping model.
  // Reference walks run serially so assignment order is reproducible.
  unordered_map<uint64_t,uint64_t> oracle;mt19937_64 outputs(seed^0x7adf3219ULL);
  auto F=[&](uint64_t x){if(!reference)return m(x);auto it=oracle.find(x);if(it!=oracle.end())return it->second;uint64_t y=outputs()&nmask;oracle.emplace(x,y);return y;};
  vector<uint64_t> initial(starts),mu(starts),lam(starts),rep(starts),evals(starts),rho(starts);vector<int> censored(starts);
  mt19937_64 rng(seed);for(auto &v:initial)v=rng()&nmask;
  #pragma omp parallel for schedule(dynamic,1) if(!reference)
  for(int j=0;j<starts;j++){
   uint64_t power=1,l=1,t=initial[j],h=F(t),count=1;
   // A cap on the explored orbit, rather than Brent overhead: Brent can
   // require up to about three times as many evaluations as mu+lambda.
   while(t!=h && count<4*cap){if(power==l){t=h;power*=2;l=0;}h=F(h);l++;count++;}
   if(t!=h){censored[j]=1;evals[j]=count;continue;}
   t=h=initial[j];for(uint64_t k=0;k<l;k++)h=F(h);count+=l;
   uint64_t d=0;while(t!=h){t=F(t);h=F(h);d++;count+=2;}
   mu[j]=d;lam[j]=l;rho[j]=d+l;censored[j]=(rho[j]>cap);
   // Minimum packed state identifies a cycle independent of entry phase.
   uint64_t r=t,v=F(t);count++;while(v!=t){r=min(r,v);v=F(v);count++;}rep[j]=r;evals[j]=count;
  }
  cout<<"{\"N\":"<<N<<",\"cap_distinct_orbit_states\":"<<cap<<",\"algorithm\":\"Brent\",\"samples\":[";
  for(int j=0;j<starts;j++)cout<<(j?",":"")<<"{\"start\":"<<initial[j]<<",\"tail\":"<<mu[j]<<",\"cycle_length\":"<<lam[j]<<",\"cycle_id\":"<<rep[j]<<",\"rho\":"<<rho[j]<<",\"exceeded_cap\":"<<censored[j]<<",\"evaluations\":"<<evals[j]<<"}";cout<<"]";
 }
 cout<<",\"seconds\":"<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<"}"<<endl;
}
