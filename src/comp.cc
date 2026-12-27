// lays the words over the finished picture: comp W H f0 items.bin < rgb24 > rgb24
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <vector>
#include <cmath>
#include <algorithm>
using namespace std; struct It{ float t0,t1,stag,fin,fout,glow,sh,n; int x,y,w,h; float c[3]; vector<uint8_t> idx,a,b,s; };
static float sat(float x){return x<0?0:x>1?1:x;} static float ss(float a,float b,float x){x=sat((x-a)/(b-a));return x*x*(3-2*x);}
static uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
int main(int c,char**v){ int W=atoi(v[1]),H=atoi(v[2]),f=atoi(v[3]),st=c>5?atoi(v[5]):1; FILE*q=fopen(v[4],"rb"); int n; if(!q||fread(&n,4,1,q)!=1)return 1; vector<It> I(n); for(auto&i:I){ if(fread(&i,4,8,q)!=8||fread(&i.x,4,4,q)!=4||fread(i.c,4,3,q)!=3)return 2; size_t z=(size_t)i.w*i.h; i.idx.resize(i.w);i.a.resize(z);i.b.resize(z);i.s.resize(z); if(fread(i.idx.data(),1,i.w,q)!=(size_t)i.w||fread(i.a.data(),1,z,q)!=z||fread(i.b.data(),1,z,q)!=z||fread(i.s.data(),1,z,q)!=z)return 3; }
  vector<uint8_t> B((size_t)W*H*3); while(fread(B.data(),1,B.size(),stdin)==B.size()){ float t=f/30.f; 
    for(auto&i:I){ if(t<i.t0||t>i.t1)continue; float out=1-ss(i.t1-i.fout,i.t1,t); vector<float> rv(256,0),bk(256,0); for(int k=0;k<(int)i.n&&k<256;k++){ float u=(t-i.t0-k*i.stag)/i.fin; rv[k]=ss(0,1,u)*out; bk[k]=1-ss(0.15f,1.0f,u); bk[k]=max(bk[k],1-out); } float whole=ss(0,1,(t-i.t0)/(i.fin+i.n*i.stag*0.6f))*out;
      for(int y=0;y<i.h;y++){ int Y=i.y+y; if(Y<0||Y>=H)continue; for(int x=0;x<i.w;x++){ int X=i.x+x; if(X<0||X>=W)continue; size_t z=(size_t)y*i.w+x; int A=i.a[z],Bl=i.b[z],S=i.s[z]; if(!A&&!Bl&&!S)continue; int k=i.idx[x]; float r=rv[k],b=bk[k]; float al=(A*(1-b)+Bl*b)/255.f*r; float sh=S/255.f*0.62f*i.sh*max(r,whole*0.5f)*out; float gl=Bl/255.f*i.glow*r; uint8_t*o=&B[((size_t)Y*W+X)*3]; float d=((hh(X*1973+Y*9277+f*26699)>>16)&255)/255.f-0.5f;
          for(int m=0;m<3;m++){ float p=o[m]/255.f; p*=1-sh; p=p*(1-al)+i.c[m]*al; p=1-(1-p)*(1-gl*i.c[m]*(m==0?1.f:m==1?0.75f:0.45f)*(1-al)); p=p*255+d+al*d*3.f; o[m]=(uint8_t)(p<0?0:p>255?255:p+0.5f); } } } }
    fwrite(B.data(),1,B.size(),stdout); f+=st; } }
