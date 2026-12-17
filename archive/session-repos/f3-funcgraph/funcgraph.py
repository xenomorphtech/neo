"""Native functional-graph measurements; arxw.py defines all map parameters.

The embedded C++ engine uses at most eight threads. Generated files stay local.
"""
import ctypes
import json
import pathlib
import subprocess
import math
from collections import Counter
from decimal import Decimal, localcontext
import numpy as np
import arxw

ROOT = pathlib.Path(__file__).resolve().parent
CPP = r'''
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
'''

def build():
    source = ROOT / '.funcgraph.cpp'
    exe = ROOT / '.funcgraph'
    if not source.exists() or source.read_text() != CPP or not exe.exists() or not (ROOT / '.funcgraph.so').exists():
        source.write_text(CPP)
        subprocess.run(['g++', '-O3', '-march=native', '-fopenmp', '-std=c++17',
                        str(source), '-o', str(exe)+'.new'], check=True)
        pathlib.Path(str(exe)+'.new').replace(exe)
        subprocess.run(['g++', '-O3', '-march=native', '-fopenmp', '-std=c++17',
                        '-shared', '-fPIC', str(source), '-o', str(ROOT / '.funcgraph.so.new')], check=True)
        (ROOT / '.funcgraph.so.new').replace(ROOT / '.funcgraph.so')
    return exe

def parameters(u, block='padding', constants='default', seed=20261216):
    a = arxw.ARX(u)
    rng = np.random.default_rng(seed)
    b = {'padding': a.PAD, 'zero': [0]*16,
         'random': rng.integers(0, 1 << u, 16).tolist()}[block]
    if constants == 'zero':
        a.K = [0]*64
    elif constants == 'random':
        a.K = np.random.default_rng(seed+1).integers(0, 1 << u, 64).tolist()
    w = a.schedule(b)
    s0 = [a.rotr(x,a.s0r[0]) ^ a.rotr(x,a.s0r[1]) ^ a.rotr(x,a.s0r[2]) for x in range(1 << u)]
    s1 = [a.rotr(x,a.s1r[0]) ^ a.rotr(x,a.s1r[1]) ^ a.rotr(x,a.s1r[2]) for x in range(1 << u)]
    return a, b, [((k+v)&a.mask) for k,v in zip(a.K,w)], s0, s1

def validate():
    build()
    lib = ctypes.CDLL(str(ROOT / '.funcgraph.so'))
    lib.evaluate.restype = ctypes.c_uint64
    p = ctypes.POINTER(ctypes.c_uint32)
    lib.evaluate.argtypes = [ctypes.c_int,ctypes.c_int,p,p,p,ctypes.c_uint64]
    rng = np.random.default_rng(42)
    count = 0
    for u in (3,4,5):
        for block in ('padding','zero','random'):
            for constants in ('default','zero','random'):
                a,b,kw,s0,s1 = parameters(u,block,constants)
                arrays = [np.array(v,dtype=np.uint32) for v in (kw,s0,s1)]
                for R in (0,1,8,16,24,32,48,64):
                    for _ in range(20):
                        x = int(rng.integers(0,1 << (8*u)))
                        s = [(x>>(j*u)) & a.mask for j in range(8)]
                        expected = sum(v<<(j*u) for j,v in enumerate(a.compress(s,b,R)))
                        actual = lib.evaluate(u,R,*(v.ctypes.data_as(p) for v in arrays),x)
                        assert actual == expected,(u,R,block,constants,x,expected,actual)
                        count += 1
    return {'scalar_native_comparisons': count, 'status': 'OK'}

def measure(mode,u,R,block='padding',constants='default',seed=20261216,starts=4096,cap=10000000):
    if u not in (3,4,5) or not 0 <= R <= 64:
        raise ValueError('Measurements require u=3,4,5 and 0<=R<=64')
    if mode not in ('table','random-table','walk','random-walk'):
        raise ValueError('Unknown measurement mode')
    if mode.endswith('table') and u != 3:
        raise ValueError('Full tables are restricted to width three')
    if starts <= 0 or cap <= 0:
        raise ValueError('Starts and orbit cap must be positive')
    a,b,kw,s0,s1 = parameters(u,block,constants)
    proc = subprocess.run([str(build()),mode,str(u),str(R),str(seed),str(starts),str(cap)],
                          input=' '.join(map(str,kw+s0+s1)),text=True,capture_output=True,check=True)
    result = json.loads(proc.stdout)
    result.update(schema_version=3,u=u,R=R,block=block,block_words=b,constants=constants,
                  constant_words=a.K,seed=seed,mode=mode,scale='floor')
    return result

def mapping_law(N, exact_longest=False):
    """Finite-size moments from the rooted-tree mapping generating functions.

    Sums stop at 12 sqrt(N); omitted probability is below exp(-71).
    Exact here means the finite-N formula, evaluated in floating arithmetic.
    """
    from scipy.integrate import quad
    from scipy.special import exp1
    limit = min(N, math.ceil(12*math.sqrt(N)))
    moments = np.zeros(7)
    hmean = hsecond = dfirst = dsecond = lfirst = lsecond = 0.0
    logq = H = H2 = 0.0
    probabilities = [0.0] if exact_longest else None
    def choose6(x):
        y = np.ones_like(x)
        for j in range(6):
            y *= (x-j)/(j+1)
        return y
    for lo in range(1,limit+1,65536):
        m = np.arange(lo,min(lo+65536,limit+1),dtype=np.float64)
        lq = logq + np.cumsum(np.log1p(-(m-1)/N))
        logq = lq[-1]
        p = (m/N)*np.exp(lq)
        hs = H + np.cumsum(1/m)
        h2s = H2 + np.cumsum(1/m**2)
        H,H2 = hs[-1],h2s[-1]
        for j in range(7):
            moments[j] += np.dot(p,m**j)
        hmean += np.dot(p,hs)
        hsecond += np.dot(p,hs**2+hs-h2s)
        a1 = m*(m*m-1)/6
        a2 = 7*choose6(m+3)-choose6(m+2)+choose6(m+1)
        b1 = (m+2)*(m+1)*m/6
        b2 = 9*choose6(m+4)-choose6(m+3)+choose6(m+2)
        dfirst += np.dot(p,a1)/N
        dsecond += np.dot(p,(a2+a1)/N**2)
        lfirst += np.dot(p,b1)/N
        lsecond += np.dot(p,(b2+b1)/N**2)
        if exact_longest:
            probabilities.extend(p.tolist())
    def pair(mean, second):
        return {'expectation':float(mean),'sd':math.sqrt(max(0,float(second-mean**2)))}
    c1 = quad(lambda x: math.exp(-x-exp1(x)),0,np.inf,epsabs=1e-13)[0]
    c2 = quad(lambda x: x*math.exp(-x-exp1(x))/2,0,np.inf,epsabs=1e-13)[0]
    if exact_longest:
        build()
        lib = ctypes.CDLL(str(ROOT / '.funcgraph.so'))
        p = np.array(probabilities,dtype=np.float64)
        out = np.zeros(2)
        ptr = ctypes.POINTER(ctypes.c_double)
        lib.longest_mixture.argtypes = [ctypes.c_int,ptr,ptr]
        lib.longest_mixture(limit,p.ctypes.data_as(ptr),out.ctypes.data_as(ptr))
        longest = pair(*out)
        longest['evaluation'] = 'finite N, cyclic-count cutoff 12 sqrt(N)'
    else:
        longest = pair(c1*math.sqrt(math.pi*N/2),2*c2*N)
        longest['evaluation'] = 'asymptotic'
    tail = (moments[1]-1)/2
    cycle = (moments[1]+1)/2
    tail2 = (2*moments[2]-3*moments[1]+1)/6
    cycle2 = (2*moments[2]+3*moments[1]+1)/6
    assert abs(dfirst-tail) < 1e-7*max(1,tail)
    assert abs(lfirst-cycle) < 1e-7*max(1,cycle)
    return {'N':N,'cyclic_nodes':pair(moments[1],moments[2]),
            'number_cycles':pair(hmean,hsecond),
            'connected_components':pair(hmean,hsecond),
            'mean_tail':pair(tail,dsecond),
            'mean_reached_cycle':pair(cycle,lsecond),
            'point_tail':pair(tail,tail2),
            'point_cycle':pair(cycle,cycle2),
            'longest_cycle':longest,
            'permutation_longest_constants':[c1,c2],
            'summed_probability':float(moments[0]),
            'cyclic_count_cutoff':limit}

def indegree_law(N, upto=16):
    """Exact occupancy mean and variance, including correlations between bins."""
    result=[]
    with localcontext() as ctx:
        ctx.prec=70
        n=Decimal(N)
        for k in range(upto+1):
            p=Decimal(1)
            for j in range(k):
                p *= (n-j)/n/(j+1)
            p *= (1-1/n)**(N-k)
            joint=Decimal(1)
            for j in range(2*k):
                joint *= (n-j)/n
            joint *= (1-2/n)**(N-2*k)/Decimal(math.factorial(k))**2
            var=n*p*(1-p)+n*(n-1)*(joint-p*p)
            result.append({'degree':k,'expectation':float(n*p),'sd':float(var.sqrt())})
    return result

def summarize_samples(data, law):
    """Cycle IDs remove phase ambiguity; HT estimate is explicitly model based."""
    from scipy.integrate import quad
    samples=data['samples']
    usable=[s for s in samples if s['cycle_length']>0]
    cycles={}
    for s in usable:
        c=cycles.setdefault(s['cycle_id'],{'length':s['cycle_length'],'hits':0})
        assert c['length']==s['cycle_length']
        c['hits']+=1
    n=len(samples)
    N=data['N']
    cap=data.get('cap_distinct_orbit_states',10000000)
    detection_steps=[(1 << (max(s['tail']+1,s['cycle_length'])-1).bit_length())-1+s['cycle_length'] for s in usable]
    estimate=0.0
    for c in cycles.values():
        a=c['length']/math.sqrt(N)
        # Limiting conditional basin fraction X=a^2/(a^2+Z^2),
        # Z half-normal; integrate on the inclusion probability's own scale.
        scale=a*math.sqrt(n)
        def integrand(t):
            z=t*scale
            hit=-math.expm1(-n*math.log1p((a/z)**2)) if z else 1.0
            return math.sqrt(2/math.pi)*math.exp(-z*z/2)*hit*scale
        # Split at z=1 to avoid a narrow peak for short cycles.
        pi=quad(integrand,0,1/scale,epsabs=1e-11,limit=200)[0]
        pi+=quad(lambda z: math.sqrt(2/math.pi)*math.exp(-z*z/2)*
                 (-math.expm1(-n*math.log1p((a/z)**2))),1,np.inf,epsabs=1e-11)[0]
        c['model_inclusion_probability']=pi
        estimate+=c['length']/pi
    tails=np.array([s['tail'] for s in usable],dtype=float)
    lengths=np.array([s['cycle_length'] for s in usable],dtype=float)
    def sample_stat(values,graph_key,point_key):
        from scipy.special import erfc
        g,p=law[graph_key],law[point_key]
        variance=g['sd']**2+(p['sd']**2-g['sd']**2)/n
        mean=float(values.mean()) if len(values) else None
        if len(values):
            x=np.sort(values)/math.sqrt(N)
            cdf=1-np.exp(-x*x/2)+x*math.sqrt(math.pi/2)*erfc(x/math.sqrt(2))
            dist=float(max(np.max(np.arange(1,len(x)+1)/len(x)-cdf),np.max(cdf-np.arange(len(x))/len(x))))
        else:
            dist=None
        return {'mean':mean,'quantiles':np.quantile(values,[0,.1,.25,.5,.75,.9,1]).tolist() if len(values) else [],
                'expectation':g['expectation'],'ensemble_sd_of_sample_mean':math.sqrt(variance),
                'ensemble_z':(mean-g['expectation'])/math.sqrt(variance) if mean is not None else None,
                'descriptive_distance_from_asymptotic_point_cdf':dist}
    return {'starts':n,'resolved_starts':len(usable),'distinct_cycles':len(cycles),
            'cycles':{str(k):v for k,v in sorted(cycles.items())},
            'cycle_length_frequency':dict(sorted(Counter(str(s['cycle_length']) for s in usable).items())),
            'observed_cyclic_nodes_lower_bound':sum(c['length'] for c in cycles.values()),
            'cyclic_nodes_model_estimate':estimate,
            'cyclic_nodes_model_z':(estimate-law['cyclic_nodes']['expectation'])/law['cyclic_nodes']['sd'],
            'single_hit_cycles':sum(c['hits']==1 for c in cycles.values()),
            'double_hit_cycles':sum(c['hits']==2 for c in cycles.values()),
            'unseen_basin_mass_good_turing':sum(c['hits']==1 for c in cycles.values())/n,
            'tail':sample_stat(tails,'mean_tail','point_tail'),
            'cycle':sample_stat(lengths,'mean_reached_cycle','point_cycle'),
            'exceeded_cap':sum(s['exceeded_cap'] for s in samples),
            'fraction_exceeded_cap':sum(s['exceeded_cap'] for s in samples)/n,
            'brent_detection_evaluations_exceeded_cap':sum(v>cap for v in detection_steps),
            'all_evaluations_exceeded_cap':sum(s.get('evaluations',0)>cap for s in samples) if all('evaluations' in s for s in samples) else None,
            'unresolved_starts':sum(s['cycle_length']==0 for s in samples)}

if __name__ == '__main__':
    print(json.dumps(validate()))
