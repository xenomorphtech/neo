/* Native acceleration; the Python reference functions remain authoritative. */
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>
static const uint32_t K[64]={
0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
static const uint32_t IV[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};
static uint32_t rr(uint32_t x,int n){return (x>>n)|(x<<(32-n));}
static void compress(uint32_t *s,const unsigned char *p,int r){
 uint32_t w[64],a=s[0],b=s[1],c=s[2],d=s[3],e=s[4],f=s[5],g=s[6],h=s[7];
 for(int j=0;j<16;j++)w[j]=((uint32_t)p[4*j]<<24)|((uint32_t)p[4*j+1]<<16)|((uint32_t)p[4*j+2]<<8)|p[4*j+3];
 for(int j=16;j<r;j++)w[j]=w[j-16]+(rr(w[j-15],7)^rr(w[j-15],18)^(w[j-15]>>3))+w[j-7]+(rr(w[j-2],17)^rr(w[j-2],19)^(w[j-2]>>10));
 for(int j=0;j<r;j++){
  uint32_t t=h+(rr(e,6)^rr(e,11)^rr(e,25))+((e&f)^(~e&g))+K[j]+w[j];
  uint32_t u=(rr(a,2)^rr(a,13)^rr(a,22))+((a&b)^(a&c)^(b&c));
  h=g;g=f;f=e;e=d+t;d=c;c=b;b=a;a=t+u;
 }
 s[0]+=a;s[1]+=b;s[2]+=c;s[3]+=d;s[4]+=e;s[5]+=f;s[6]+=g;s[7]+=h;
}
static void hash(const unsigned char *p,size_t n,int r,unsigned char *out){
 uint32_t s[8];unsigned char last[128]={0};memcpy(s,IV,sizeof(s));
 size_t k=0;for(;k+64<=n;k+=64)compress(s,p+k,r);
 size_t rem=n-k;memcpy(last,p+k,rem);last[rem]=128;size_t len=rem<56?64:128;
 uint64_t bits=n*8;for(int j=0;j<8;j++)last[len-1-j]=(unsigned char)(bits>>(8*j));
 compress(s,last,r);if(len==128)compress(s,last+64,r);
 for(int j=0;j<8;j++)for(int t=0;t<4;t++)out[4*j+t]=(unsigned char)(s[j]>>(24-8*t));
}
static void mac(const unsigned char *key,const unsigned char *p,size_t n,int r,unsigned char *out){
 unsigned char in[256],outer[96];
 for(int j=0;j<64;j++){unsigned char k=j<32?key[j]:0;in[j]=k^0x36;outer[j]=k^0x5c;}
 memcpy(in+64,p,n);hash(in,n+64,r,outer+64);hash(outer,96,r,out);
}
static const uint64_t RC[24]={1,0x8082,0x800000000000808aULL,0x8000000080008000ULL,0x808b,0x80000001,0x8000000080008081ULL,0x8000000000008009ULL,0x8a,0x88,0x80008009,0x8000000a,0x8000808b,0x800000000000008bULL,0x8000000000008089ULL,0x8000000000008003ULL,0x8000000000008002ULL,0x8000000000000080ULL,0x800a,0x800000008000000aULL,0x8000000080008081ULL,0x8000000000008080ULL,0x80000001,0x8000000080008008ULL};
static const int ROT[25]={0,1,62,28,27,36,44,6,55,20,3,10,43,25,39,41,45,15,21,8,18,2,61,56,14};
static uint64_t rl(uint64_t x,int n){return n?((x<<n)|(x>>(64-n))):x;}
static void perm(uint64_t *a,int r){
 for(int t=0;t<r;t++){
  uint64_t c[5],d[5],b[25];
  for(int x=0;x<5;x++)c[x]=a[x]^a[x+5]^a[x+10]^a[x+15]^a[x+20];
  for(int x=0;x<5;x++)d[x]=c[(x+4)%5]^rl(c[(x+1)%5],1);
  for(int y=0;y<5;y++)for(int x=0;x<5;x++)b[y+5*((2*x+3*y)%5)]=rl(a[x+5*y]^d[x],ROT[x+5*y]);
  for(int y=0;y<5;y++)for(int x=0;x<5;x++)a[x+5*y]=b[x+5*y]^((~b[(x+1)%5+5*y])&b[(x+2)%5+5*y]);
  a[0]^=RC[t];
 }
}
static void sponge(const unsigned char *p,size_t n,int r,unsigned char *out){
 uint64_t a[25]={0};unsigned char padded[272]={0};memcpy(padded,p,n);padded[n]=6;
 size_t len=((n+1+135)/136)*136;padded[len-1]|=128;
 for(size_t k=0;k<len;k+=136){
  for(int j=0;j<136;j++){a[j/8]^=(uint64_t)padded[k+j]<<(8*(j%8));}
  perm(a,r);
 }
 for(int j=0;j<32;j++)out[j]=(unsigned char)(a[j/8]>>(8*(j%8)));
}
/* kind 0=A, 1=B, 2=C raw, 3=D, 4=C expand. Mode 1 varies P counter. */
void batch(int kind,int r,const unsigned char *secrets,size_t n,const unsigned char *aux,const unsigned char *pub,int mode,unsigned char *out){
 unsigned char ta[32],tn[32],mask[32],tmp[256],key[32],prk[32],p[112];
 if(kind==0){hash((const unsigned char*)"aux",3,r,ta);hash((const unsigned char*)"tag2",4,r,tn);memcpy(tmp,ta,32);memcpy(tmp+32,ta,32);memcpy(tmp+64,aux,32);hash(tmp,96,r,mask);}
 for(size_t j=0;j<n;j++){
  const unsigned char *sec=secrets+(mode?0:32*j);memcpy(p,pub,112);
  if(mode)for(int k=0;k<8;k++)p[7-k]=(unsigned char)((uint64_t)j>>(k*8));
  for(int k=0;k<32;k++)key[k]=sec[k]^aux[k];
  if(kind==2||kind==4)hash(key,32,r,prk);
  for(int i=0;i<(mode?1:2);i++){
   unsigned char *dst=out+32*(mode?j:2*j+i);
   if(kind==0){memcpy(tmp,tn,32);memcpy(tmp+32,tn,32);for(int k=0;k<32;k++)tmp[64+k]=sec[k]^mask[k];memcpy(tmp+96,p,112);tmp[208]=i;hash(tmp,209,r,dst);}
   else if(kind==1){memcpy(tmp,p,112);tmp[112]=i;mac(key,tmp,113,r,dst);}
   else if(kind==2){memcpy(tmp,prk,32);memcpy(tmp+32,p,112);tmp[144]=i;hash(tmp,145,r,dst);}
   else if(kind==4){memcpy(tmp,p,112);tmp[112]=i;tmp[113]=1;mac(prk,tmp,114,r,dst);}
   else {memcpy(tmp,key,32);memcpy(tmp+32,p,112);tmp[144]=i;sponge(tmp,145,r,dst);}
  }
 }
}
/* Diagnostic entry points: exact same compression and padding as batch(). */
void inspect_compress(const uint32_t *state,const unsigned char *block,int r,uint32_t *out){
 memcpy(out,state,8*sizeof(uint32_t));compress(out,block,r);
}
void inspect_hash(const unsigned char *data,size_t n,int r,unsigned char *out){
 hash(data,n,r,out);
}
