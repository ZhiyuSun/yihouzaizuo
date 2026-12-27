#include "lib.isph"
struct CityP { uniform float t; uniform float wave; uniform float waveW; uniform float wx,wz; uniform float off; uniform float ox,oz; // lights-on front, lights-off front
  uniform float dusk; uniform float fog; uniform float sphR,sx,sy,sz; uniform float cor; uniform float street; uniform int spp; uniform float glow; uniform float snowy; uniform float solo; };
#define CS 4.0f
static inline float bh(int ix,int iz){ float cx=(ix+0.5f)*CS, cz=(iz+0.5f)*CS; float d=sqrt(cx*cx+(cz-70)*(cz-70)); float c=exp(-d*d/(46.f*46.f)); float n=vnoise2(ix*0.31f+3.3f,iz*0.31f+8.1f); float r=hash2(ix*3+1,iz*7+5);
  float h=2.2f+5.5f*n+7.f*r*r*r+c*(6.f+30.f*r*r*(0.4f+n)); return h; }
static inline bool boxI(v3 o,v3 id,float cx,float cz,float hx,float hz,float y0,float h,float &t,int &nn){
  float tx1=(cx-hx-o.x)*id.x,tx2=(cx+hx-o.x)*id.x,tz1=(cz-hz-o.z)*id.z,tz2=(cz+hz-o.z)*id.z,ty1=(y0-o.y)*id.y,ty2=(h-o.y)*id.y;
  float ax=min(tx1,tx2),bx=max(tx1,tx2),az=min(tz1,tz2),bz=max(tz1,tz2),ay=min(ty1,ty2),by=max(ty1,ty2);
  float a=max(ax,max(ay,az)),b=min(bx,min(by,bz)); if(a<b&&a>0.001f&&a<t){ t=a; nn= a==ax?0:(a==ay?1:2); return true; } return false; }
struct Hit{ float t; int n; int ix,iz; int tier; float cx,cz,hx,hz,h; };
static inline Hit trace(v3 o,v3 d,uniform int steps,uniform float tmax){
  Hit H; H.t=tmax; H.n=-1; H.ix=0;H.iz=0;H.tier=0; H.h=0;H.cx=0;H.cz=0;H.hx=1;H.hz=1;
  v3 id=make3(1.f/(abs(d.x)<1e-6f?1e-6f:d.x),1.f/(abs(d.y)<1e-6f?1e-6f:d.y),1.f/(abs(d.z)<1e-6f?1e-6f:d.z));
  float t0=0; if(o.y>46.f){ if(d.y>=0) return H; t0=(46.f-o.y)*id.y; } v3 p=o+d*(t0+1e-4f);
  int ix=(int)floor(p.x/CS),iz=(int)floor(p.z/CS); int sx=d.x>0?1:-1,sz=d.z>0?1:-1;
  float txn=((ix+(sx>0?1:0))*CS-o.x)*id.x, tzn=((iz+(sz>0?1:0))*CS-o.z)*id.z; float dtx=abs(CS*id.x),dtz=abs(CS*id.z); float tc=t0;
  for(uniform int i=0;i<steps;i++){ float te=min(txn,tzn); float ya=o.y+d.y*tc,yb=o.y+d.y*te; float ymin=min(ya,yb);
    if(ix!=0&&ix!=-1){ float h=bh(ix,iz); if(ymin<h*1.32f){ float r1=hash2(ix+91,iz+17),r2=hash2(ix+5,iz+203),r3=hash2(ix+77,iz+31); float hx=1.25f+0.42f*r1,hz=1.25f+0.42f*r2; float cx=(ix+0.5f)*CS,cz=(iz+0.5f)*CS; int nn=H.n; float t=H.t; bool g=false; int ti=0;
        if(h<10.f){ g=boxI(o,id,cx,cz,hx,hz,0,h,t,nn); H.h=g?h:H.h; if(r3<0.4f){ if(boxI(o,id,cx+0.4f*(r1-0.5f),cz,hx*0.45f,hz*0.4f,h,h+0.55f,t,nn)){g=true;ti=3;} } }
        else { if(boxI(o,id,cx,cz,hx,hz,0,h*0.42f,t,nn)){g=true;ti=0;} if(boxI(o,id,cx,cz,hx*0.80f,hz*0.80f,0,h*(0.72f+0.1f*r3),t,nn)){g=true;ti=1;} if(boxI(o,id,cx,cz,hx*0.58f,hz*0.58f,0,h,t,nn)){g=true;ti=2;} if(h>17.f&&boxI(o,id,cx,cz,0.07f,0.07f,h,h*1.22f,t,nn)){g=true;ti=4;} }
        if(g){ H.t=t;H.n=nn;H.ix=ix;H.iz=iz;H.tier=ti;H.cx=cx;H.cz=cz;H.hx=hx;H.hz=hz;H.h=h; if(t<=te) break; } } }
    if(txn<tzn){ ix+=sx; tc=txn; txn+=dtx; } else { iz+=sz; tc=tzn; tzn+=dtz; }
    if(tc>tmax||(d.y>0&&o.y+d.y*tc>46.f)) break; }
  return H; }
// box-filtered pulse train: coverage of a duty-w window in a unit period
static inline float pint(float x,float a,float b){ float f=floor(x); float r=x-f; return f*(b-a)+clamp(r-a,0.f,b-a); }
static inline float pcov(float x,float a,float b,float fw){ fw=max(fw,1e-4f); return (pint(x+fw*0.5f,a,b)-pint(x-fw*0.5f,a,b))/fw; }
static inline float litF0(const uniform CityP &P,float x,float z,float jit){ float dx=x-P.wx,dz=z-P.wz; float on=sstep(0.f,P.waveW,P.wave-sqrt(dx*dx+dz*dz)-jit*P.waveW*0.8f); float ex=x-P.ox,ez=z-P.oz; float of=sstep(0.f,10.f,P.off-sqrt(ex*ex+ez*ez)-jit*22.f); return on*(1-of); }
static inline float litF(const uniform CityP &P,float x,float z,float jit){ return litF0(P,x,z,jit)*(1-P.solo); }
static inline v3 skyC(v3 d,const uniform CityP &P){
  float e=max(d.y,0.f); float az=sat(0.5f+0.5f*d.z/max(0.05f,sqrt(d.x*d.x+d.z*d.z))); 
  v3 dusk=mix3(make3(0.055f,0.115f,0.165f),make3(0.006f,0.016f,0.046f),pow(e,0.62f)); dusk=dusk+make3(0.95f,0.33f,0.075f)*(exp(-e*9.5f)*az*az*0.75f)+make3(0.20f,0.080f,0.055f)*(exp(-e*4.2f)*az*0.45f);
  float cl=fbm2(d.x/(e+0.16f)*1.3f+P.t*0.010f,d.z/(e+0.16f)*1.3f,6); float cm=sstep(0.40f,0.66f,cl)*sstep(0.01f,0.10f,e); dusk=mix3(dusk,dusk*0.30f+make3(0.42f,0.135f,0.055f)*(exp(-e*5.5f)*az*(1.2f-cl))+make3(0.022f,0.013f,0.009f)*P.glow,cm*0.9f);
  v3 c=dusk*P.dusk;
  if(P.sphR>0){ c=c+mix3(make3(0.0055f,0.0065f,0.0080f),make3(0.0010f,0.0011f,0.0016f),sqrt(e))*(0.55f+1.5f*cm);
    v3 cen=make3(P.sx,P.sy,P.sz); v3 q=cen; float dist=len3(q); v3 dc=q*(1.f/dist); float ca=dot3(d,dc); float ang=acos(clamp(ca,-1.f,1.f)); uniform float R=0; float ar=asin(sat(P.sphR/dist)); float a=ang/ar;
    v3 up=make3(0,1,0); v3 ex=norm3(cross3(up,dc)); v3 ey=cross3(dc,ex); float ph=atan2(dot3(d,ey),dot3(d,ex));
    if(a>1){ float cs=cos(ph),sn=sin(ph); float ry=fbm3(make3(cs*3.2f,sn*3.2f,P.t*0.16f),5), rr=fbm3(make3(cs*11.f,sn*11.f,P.t*0.3f+a*0.6f),4); float x=a-1;
      float ring=exp(-x*85.f)*5.5f+exp(-x*24.f)*1.1f; float cor=exp(-x*(5.2f-5.0f*(ry-0.3f)))*(0.12f+1.5f*pow(max(rr-0.22f,0.f)*1.7f,2.f)); float w=0.55f+0.75f*sstep(-0.9f,0.6f,sn+0.4f*cs);
      c=c+make3(1.0f,0.80f,0.66f)*(ring*P.cor*w)+mix3(make3(1.0f,0.34f,0.17f),make3(0.8f,0.10f,0.06f),sat(x*1.6f))*(cor*P.cor*0.85f)+make3(0.40f,0.05f,0.03f)*(P.cor*0.10f*exp(-x*0.9f)); }
    else { c=make3(0.0004f,0.0004f,0.0005f)+make3(1.f,0.42f,0.25f)*(P.cor*0.05f*pow(a,28.f)); } }
  return c; }
static inline v3 facade(v3 o,v3 d,const Hit &H,const uniform CityP &P,float fw0,uniform bool cheap){
  v3 p=o+d*H.t; float hs=hash2(H.ix*5+3,H.iz*9+1),h2=hash2(H.ix+400,H.iz-77),h3=hash2(H.ix-31,H.iz+611);
  v3 N=make3(0,0,0); if(H.n==0) N.x=d.x>0?-1:1; else if(H.n==1) N.y=d.y>0?-1:1; else N.z=d.z>0?-1:1;
  float lit=litF0(P,H.cx,H.cz,h3); float litc=lit*(1-P.solo); v3 amb=make3(0.020f,0.034f,0.062f)*P.dusk+make3(0.0016f,0.0019f,0.0026f); 
  v3 wall=mix3(make3(0.20f,0.19f,0.18f),make3(0.09f,0.11f,0.14f),hs); v3 col;
  if(H.n==1){ col=wall*amb*(1.2f); if(H.tier==0||H.tier==3) col=col*0.7f; 
    float ex=H.hx-abs(p.x-H.cx),ez=H.hz-abs(p.z-H.cz); col=col+make3(1.f,0.72f,0.42f)*(0.05f*litc*exp(-min(ex,ez)*7.f)); return col; }
  float u=(H.n==0?p.z-H.cz+20.f:p.x-H.cx+20.f)+hs*3; float v=p.y;
  float ww=mixf(0.24f,0.42f,h2),fh=mixf(0.30f,0.40f,h3); float cn=max(0.12f,abs(dot3(N,d))); float fwu=fw0/cn/ww,fwv=fw0/fh; 
  float x=u/ww,y=v/fh; bool strip=h2>0.66f; float a0=strip?0.04f:0.20f,a1=strip?0.96f:0.80f; float cx=pcov(x,a0,a1,fwu),cy=pcov(y,0.26f,0.78f,fwv); int ci=(int)floor(x),cj=(int)floor(y);
  float occ=(0.30f+0.36f*hs)*(H.h>14?1.12f:1.f); int cc=strip?(ci>>2):ci; int side=H.n+(N.x+N.z>0?7:0);
  uint32 q=hi3(cc+H.ix*131+side*17,cj+H.iz*977,H.tier+3); float r=u2f(q),r2=u2f(h32(q+9)),r3=u2f(h32(q+31));
  float pl=occ*lit; float so=u2f(h32(q+77)); float on=sstep(0.f,0.06f,pl-r)*(0.25f+1.35f*r2*r2+0.5f*r3)*(P.solo>0?sstep(0.f,0.012f,so-P.solo*1.012f):1.f); float mean=pl*0.95f*(1-P.solo); float far=sstep(0.30f,1.25f,max(fwu,fwv)); float L=mixf(on,mean,far);
  v3 warm=mix3(mix3(make3(1.f,0.50f,0.17f),make3(1.f,0.74f,0.43f),r3),make3(0.62f,0.82f,1.f),(r2>0.90f||hs>0.90f)?0.8f*(1-far):0.f); if(hs>0.90f) warm=mix3(warm,make3(0.7f,0.86f,1.f),0.6f);
  float gl=0.55f+0.45f*sat(1.2f-2.2f*(0.78f-(y-floor(y))));
  if(!cheap){ float near=1-sstep(0.05f,0.20f,max(fwu,fwv)); float lx=x-floor(x),ly=y-floor(y); float mu=1-0.75f*(1-sstep(0.018f,0.018f+max(fwu,0.012f),abs(lx-(strip?floor(lx*4+0.5f)*0.25f:0.5f)))); float bl=0.78f-0.52f*r3*r3; float sh=ly>bl?0.42f+0.16f*sin(ly*150.f):1.f; float ob=vnoise2(lx*9+r*50,ly*7+r2*90); float ob2=sstep(0.48f,0.62f,ob+0.25f*(0.55f-ly)); gl*=mixf(1.f,mu*sh*(1-0.62f*ob2)*(0.55f+0.75f*exp(-((lx-0.5f)*(lx-0.5f)*6+(ly-0.7f)*(ly-0.7f)*9))),near); } 
  v3 win=warm*(L*cx*cy*1.35f*mixf(gl,0.8f,far));
  float fres=0.05f+0.55f*pow(1-abs(dot3(N,d)),4.f); v3 rd=d-N*(2*dot3(d,N)); v3 rs= cheap?make3(0.02f,0.035f,0.06f)*P.dusk:skyC(rd,P);
  float ao=sat(0.25f+p.y*0.10f); col=wall*amb*(0.45f+0.55f*ao)*(0.8f+0.4f*N.z*-1.f);
  col=col*(1-cx*cy)+rs*(fres*cx*cy)+rs*(0.03f);
  float gd=litF(P,H.cx,H.cz,0.3f); col=col+wall*make3(1.0f,0.50f,0.20f)*(0.42f*exp(-p.y*0.62f)*gd*P.street); // street glow climbing the wall
  col=col+win;
  if(H.tier==2&&H.h>13){ float cr=exp(-abs(H.h-0.16f-p.y)*13.f); v3 cc2=h2<0.5f?make3(1.f,0.66f,0.32f):make3(0.45f,0.80f,1.f); col=col+cc2*(cr*1.6f*litc); if(hs>0.55f){ float e=(H.n==0?H.hz:H.hx)*0.58f; float uu=(H.n==0?p.z-H.cz:p.x-H.cx); float ln=exp(-abs(e-abs(uu))*max(6.f,14.f/(1+fw0*20))); col=col+cc2*(ln*0.5f*litc); } }
  if(H.tier==4) col=make3(0.012f,0.012f,0.015f)+make3(2.6f,0.16f,0.07f)*(exp(-(H.h*1.22f-p.y)*4.5f)*(0.15f+0.85f*pow(0.5f+0.5f*sin(P.t*2.2f+hs*20),4.f))*max(litc,0.25f*(1-P.solo)));
  if(P.cor>0&&P.sphR>0){ v3 L2=norm3(make3(P.sx,P.sy,P.sz)); float nl=max(dot3(N,L2),0.f); col=col+wall*make3(1.f,0.40f,0.25f)*(nl*0.16f*P.cor)+make3(1.f,0.42f,0.26f)*(P.cor*0.05f*pow(max(dot3(rd,L2),0.f),26.f)); }
  return col; }
static inline v3 fogit(v3 c,v3 o,v3 d,float t,const uniform CityP &P){ uniform float b=0.115f; float k=d.y*b; float od=P.fog*exp(-max(o.y,0.f)*b)*(abs(k)<1e-4f?t:(1-exp(-clamp(k*t,-20.f,20.f)))/k); od=min(od,12.f); float T=exp(-od);
  v3 pm=o+d*min(t*0.55f,60.f); float g=litF(P,pm.x,pm.z,0.4f); v3 fc=make3(0.030f,0.050f,0.085f)*P.dusk+make3(0.150f,0.072f,0.030f)*(g*P.glow)+make3(0.0016f,0.0018f,0.0024f); float az=sat(d.z); fc=fc+make3(0.34f,0.130f,0.040f)*(P.dusk*az*az*exp(-abs(d.y)*8)*0.55f);
  if(P.cor>0&&P.sphR>0){ v3 L2=norm3(make3(P.sx,P.sy,P.sz)); float m=max(dot3(d,L2),0.f); fc=fc+make3(0.30f,0.075f,0.045f)*(P.cor*0.09f*(0.25f+pow(m,5.f))); }
  return c*T+fc*(1-T); }
static inline v3 ground(v3 o,v3 d,float t,const uniform CityP &P,float fw0,bool refl){
  v3 p=o+d*t; float g=litF(P,p.x,p.z,0.3f); float lx=p.x/CS,lz=p.z/CS; float fx=abs(fract(lx)-0.5f)*CS,fz=abs(fract(lz)-0.5f)*CS; // distance from block centre
  bool blv=abs(p.x)<CS; float wet=sstep(0.35f,0.62f,fbm2(p.x*0.9f,p.z*0.9f,4)); v3 col=make3(0.010f,0.011f,0.013f)*P.dusk;
  // lamp pools along kerbs
  float zz=fract(p.z/2.6f)-0.5f; float kx=blv?abs(abs(p.x)-CS*0.62f):abs(fx-1.86f); float dl=sqrt(kx*kx+zz*zz*2.6f*2.6f); float pool=exp(-dl*dl*1.6f); float farb=sat(fw0*1.2f); pool=mixf(pool,0.28f,farb); col=col+make3(1.f,0.55f,0.22f)*(0.20f*pool*g*P.street);
  if(refl){ v3 N=norm3(make3((fbm2(p.x*2.1f+p.z*1.3f,p.z*2.1f-p.x*1.3f,4)-0.47f)*0.020f,1,(fbm2(p.x*1.7f+40,p.z*1.1f+p.x*0.6f,4)-0.47f)*0.050f)); v3 r=d-N*(2*dot3(d,N)); r.y=max(r.y,0.02f); r=norm3(r); Hit H=trace(p+make3(0,0.01f,0),r,16,60.f); v3 rc; if(H.n>=0) rc=facade(p,r,H,P,fw0*2+H.t*0.006f,true); else rc=skyC(r,P); if(P.sphR>0){ float lm=max(rc.x,max(rc.y,rc.z)); rc=rc*(1.f/(1.f+lm*3.2f)); } float F=0.05f+0.75f*pow(1-max(-d.y,0.f),4.f); col=col+rc*(F*(0.35f+0.65f*wet)*1.35f*(P.sphR>0?0.12f+0.88f*sstep(2.0f,11.f,t):1.f)); }
  return col; }
export void city_render(uniform float rgb[],uniform float dep[],const uniform Cam &c,const uniform CityP &P,uniform int y0,uniform int y1){
  uniform float pa=1.f/(c.foc*0.5f*c.H);
  foreach(y=y0 ... y1,x=0 ... c.W){ v3 tot=make3(0,0,0); float dd=1e9f;
    for(uniform int s=0;s<P.spp;s++){ uniform float jx=P.spp==1?0.5f:(P.spp==2?(s==0?0.25f:0.75f):(0.125f+0.25f*((s*2+1)%4))),jy=P.spp==1?0.5f:(P.spp==2?(s==0?0.75f:0.25f):(0.125f+0.25f*s)); v3 o=camPos(c),d=camRay(c,x+jx,y+jy); Hit H=trace(o,d,86,330.f); v3 col; float tt=H.t; 
      float tg=d.y<-1e-4f?-o.y/d.y:1e9f; if(tg<H.t){ tt=tg; col=ground(o,d,tg,P,tg*pa,tg<90.f); col=fogit(col,o,d,tt,P); } else if(H.n>=0){ col=facade(o,d,H,P,H.t*pa,false); col=fogit(col,o,d,tt,P); } else { col=skyC(d,P); col=fogit(col,o,d,340.f,P); if(P.sphR>0){ v3 cc=make3(P.sx,P.sy,P.sz); } tt=1e9f; }
      tot=tot+col; if(s==0) dd=tt; }
    put(rgb,y*c.W+x,tot*(1.f/P.spp)); dep[y*c.W+x]=dd; } }
