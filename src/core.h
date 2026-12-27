#pragma once
#include <vector>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <algorithm>
#include <string>
#include <functional>
using std::vector; using std::max; using std::min;
struct V{ float x,y,z; V(float a=0,float b=0,float c=0):x(a),y(b),z(c){} };
static inline V operator+(V a,V b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V operator-(V a,V b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline V operator*(V a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline V operator*(V a,V b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline V cross(V a,V b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(V a){return sqrtf(dot(a,a));} static inline V nrm(V a){float l=len(a);return a*(1/max(l,1e-9f));}
static inline float sat(float x){return x<0?0:x>1?1:x;} static inline float mixf(float a,float b,float t){return a+(b-a)*t;} static inline V mix(V a,V b,float t){return a+(b-a)*t;}
static inline float ss(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);} static inline float ease(float x){x=sat(x);return x*x*x*(x*(x*6-15)+10);}
static inline uint32_t hh(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
struct Rng{uint32_t s; Rng(uint32_t a=1):s(hh(a*0x9E3779B1u+12345)){} float u(){s=s*1664525u+1013904223u;return (hh(s)>>8)/16777216.f;} float n(){float a=max(u(),1e-7f),b=u();return sqrtf(-2*logf(a))*cosf(6.2831853f*b);} };
static inline float h1(uint32_t a){return (hh(a*0x9E3779B1u+77)>>8)/16777216.f;}
struct Keys{ // smooth keyframes (Catmull-Rom on time)
  vector<std::pair<float,float>> k; Keys(std::initializer_list<std::pair<float,float>> l):k(l){}
  float operator()(float t)const{ if(t<=k.front().first)return k.front().second; if(t>=k.back().first)return k.back().second; size_t i=0; while(k[i+1].first<t)i++; float h=k[i+1].first-k[i].first,u=(t-k[i].first)/h;
    float m0=i?(k[i+1].second-k[i-1].second)/(k[i+1].first-k[i-1].first)*h:0, m1=i+2<k.size()?(k[i+2].second-k[i].second)/(k[i+2].first-k[i].first)*h:0; float u2=u*u,u3=u2*u; return (2*u3-3*u2+1)*k[i].second+(u3-2*u2+u)*m0+(-2*u3+3*u2)*k[i+1].second+(u3-u2)*m1; } };
#include "lib_cam.h"
static inline ispc::Cam lookat(V p,V tgt,float foc,int W,int H,float roll=0){ ispc::Cam c; V f=nrm(tgt-p); V r=nrm(cross(f,V(sinf(roll)*0,1,0))); V u=cross(r,f); if(roll){ V r2=r*cosf(roll)+u*sinf(roll); u=u*cosf(roll)-r*sinf(roll); r=r2; }
  c.px=p.x;c.py=p.y;c.pz=p.z;c.fx=f.x;c.fy=f.y;c.fz=f.z;c.rx=r.x;c.ry=r.y;c.rz=r.z;c.ux=u.x;c.uy=u.y;c.uz=u.z;c.foc=foc;c.W=W;c.H=H;return c; }
static inline V vP(const ispc::Cam&c){return V(c.px,c.py,c.pz);} static inline V vF(const ispc::Cam&c){return V(c.fx,c.fy,c.fz);} static inline V vR(const ispc::Cam&c){return V(c.rx,c.ry,c.rz);} static inline V vU(const ispc::Cam&c){return V(c.ux,c.uy,c.uz);}
static inline bool proj(const ispc::Cam&c,V p,float&x,float&y,float&z){ V d=p-vP(c); z=dot(d,vF(c)); if(z<0.02f)return false; float k=c.foc/z*0.5f*c.H; x=0.5f*c.W+dot(d,vR(c))*k; y=0.5f*c.H-dot(d,vU(c))*k; return true; }
struct Buf{ int w=0,h=0; vector<float> d; void init(int W,int H){ if(w!=W||h!=H){w=W;h=H;d.assign((size_t)w*h*3,0);} } void clear(){memset(d.data(),0,d.size()*4);} float*p(){return d.data();} };
struct Look{ float exposure=1,bloom=0.10f,halation=0.06f,streak=0,ca=0.0012f,vig=0.9f,grain=0.017f,sat=1.0f,contrast=0.25f; V sh=V(-0.02f,0.0f,0.03f),hi=V(0.02f,0.006f,-0.02f); float fade=1; V flash=V(0,0,0); float rays=0,rx=0,ry=0; };
struct Frame{ int W,H; Buf rgb; vector<float> dep; Look look; };
// additive soft dot (gaussian), radius in px
static inline void dot_add(Frame&f,float x,float y,float r,V c){ r=max(r,0.55f); float R=r*2.6f; int x0=max(0,(int)floorf(x-R)),x1=min(f.W-1,(int)ceilf(x+R)),y0=max(0,(int)floorf(y-R)),y1=min(f.H-1,(int)ceilf(y+R)); if(x0>x1||y0>y1)return; float k=1/(2*r*r*0.36f);
  float gx[512]; if(x1-x0>=512)return; for(int i=x0;i<=x1;i++){float d=i+0.5f-x;gx[i-x0]=expf(-d*d*k);} for(int j=y0;j<=y1;j++){float d=j+0.5f-y;float g=expf(-d*d*k); float*p=&f.rgb.d[(size_t)(j*f.W+x0)*3]; for(int i=x0;i<=x1;i++){float a=g*gx[i-x0];p[0]+=c.x*a;p[1]+=c.y*a;p[2]+=c.z*a;p+=3;}} }
// bokeh disc with a bright rim
static inline void disc_add(Frame&f,float x,float y,float r,V c,float rim=0.35f,float soft=0.f){ if(r<1.6f){dot_add(f,x,y,r,c);return;} int x0=max(0,(int)floorf(x-r-1)),x1=min(f.W-1,(int)ceilf(x+r+1)),y0=max(0,(int)floorf(y-r-1)),y1=min(f.H-1,(int)ceilf(y+r+1)); for(int j=y0;j<=y1;j++){ float*p=&f.rgb.d[(size_t)(j*f.W+x0)*3]; for(int i=x0;i<=x1;i++,p+=3){ float dx=i+0.5f-x,dy=j+0.5f-y; float d=sqrtf(dx*dx+dy*dy); float a=soft>0?ss(r,r*(1-soft),d):sat(r-d+0.5f); if(a<=0)continue; float q=d/r; a*=(1-rim)+rim*q*q*q*1.8f; p[0]+=c.x*a;p[1]+=c.y*a;p[2]+=c.z*a; } } }
static inline void line_add(Frame&f,float xa,float ya,float xb,float yb,float r,V c){ float dx=xb-xa,dy=yb-ya; float L=sqrtf(dx*dx+dy*dy); if(L<r*0.8f){dot_add(f,xa,ya,r,c);return;} r=max(r,0.55f); float R=r*2.4f; int x0=max(0,(int)floorf(min(xa,xb)-R)),x1=min(f.W-1,(int)ceilf(max(xa,xb)+R)),y0=max(0,(int)floorf(min(ya,yb)-R)),y1=min(f.H-1,(int)ceilf(max(ya,yb)+R)); if(x1-x0>1400||y1-y0>1100)return; float k=1/(2*r*r*0.36f),iL=1/(L*L);
  for(int j=y0;j<=y1;j++){ float*p=&f.rgb.d[(size_t)(j*f.W+x0)*3]; for(int i=x0;i<=x1;i++,p+=3){ float px=i+0.5f-xa,py=j+0.5f-ya; float t=sat((px*dx+py*dy)*iL); float ex=px-dx*t,ey=py-dy*t; float d2=ex*ex+ey*ey; if(d2>R*R)continue; float a=expf(-d2*k); p[0]+=c.x*a;p[1]+=c.y*a;p[2]+=c.z*a; } } }
void sceneFire(Frame&,float t); void sceneGlyph(Frame&,float t); void sceneCity(Frame&,float t); void sceneSphere(Frame&,float t);
