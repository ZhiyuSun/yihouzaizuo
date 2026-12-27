#include "lib.isph"
// A display seen so close that it falls apart into red, green and blue
struct ScrP { uniform float zf, ap, t, grime, refl, bright, plain; uniform int nl; uniform int lw[7],lh[7],lo[7]; uniform float fine; };
static inline float tri3(float f,uniform int i){ if(i==0) return 0.5f*(1-f)*(1-f); if(i==1) return 0.75f-(f-0.5f)*(f-0.5f); return 0.5f*f*f; }
static inline v3 mip(const uniform float pyr[],const uniform ScrP &P,uniform int L,float u,float v){ uniform float s=1.f/(1<<L); float x=u*s,y=v*s; float fx=floor(x),fy=floor(y); int ix=(int)fx,iy=(int)fy; fx=x-fx; fy=y-fy; v3 r=make3(0,0,0); uniform int w=P.lw[L],h=P.lh[L],o=P.lo[L];
  for(uniform int j=0;j<3;j++) for(uniform int i=0;i<3;i++){ int a=clamp(ix+i-1,0,w-1),b=clamp(iy+j-1,0,h-1); int k=o+(b*w+a)*3; float q=tri3(fx,i)*tri3(fy,j); 
    #pragma ignore warning(perf)
    r=r+make3(pyr[k],pyr[k+1],pyr[k+2])*q; } return r; }
static inline float edge(float x,float a,float b,float w){ return sat((x-a)/w+0.5f)*sat((b-x)/w+0.5f); }
export void screen_render(uniform float rgb[],const uniform float pyr[],const uniform Cam &c,const uniform ScrP &P){ uniform int W=P.lw[0],H=P.lh[0]; uniform float pa=1.f/(c.foc*0.5f*c.H);
  foreach(y=0 ... c.H,x=0 ... c.W){ v3 o=camPos(c),d=camRay(c,x+0.5f,y+0.5f); float t=-o.z/d.z; v3 col=make3(0,0,0); if(t>0){ v3 h=o+d*t; float u=h.x+W*0.5f,v=H*0.5f-h.y; float zz=t*(d.x*c.fx+d.y*c.fy+d.z*c.fz); float fw=zz*pa/max(0.2f,-d.z); float r=P.ap*abs(1-P.zf/zz); 
      float ins=sat((min(min(u,W-u),min(v,H-v))+4)/8); 
      // sharp: one lit cell, three stripes
      float cu=floor(u),cv=floor(v); float fu=u-cu,fv=v-cv; int iu=clamp((int)cu,0,W-1),iv=clamp((int)cv,0,H-1); int k=(iv*W+iu)*3; 
      #pragma ignore warning(perf)
      v3 px=make3(pyr[k],pyr[k+1],pyr[k+2]); float w=max(fw*1.1f,0.03f)+r*0.35f; float ve=edge(fv,0.07f,0.93f,w); float A=1.f/(0.255f*0.86f); v3 st=make3(edge(fu,0.055f,0.31f,w),edge(fu,0.372f,0.628f,w),edge(fu,0.69f,0.945f,w))*(ve*A); 
      float lp=max(px.x,max(px.y,px.z)); float pk=sstep(0.42f,0.12f,fw)*sstep(1.3f,0.1f,r)*mixf(1.f,0.42f,sstep(0.035f,0.13f,fw))*mixf(1.f,0.45f,sstep(0.25f,0.6f,lp)*sstep(0.05f,0.12f,fw)); pk*=1-P.plain; v3 soft=mip(pyr,P,0,u,v); px=mix3(px,soft,P.plain); v3 sharp=mix3(px,make3(px.x*st.x,px.y*st.y,px.z*st.z),pk); col=mix3(soft,sharp,sstep(0.9f,0.3f,r)*sstep(1.4f,0.7f,fw));
      float R=max(r,fw*0.6f); if(R>0.7f){ float L=clamp(1.442695f*log(R*1.05f),0.f,P.nl-1.01f); int a=(int)L; float f=L-a; v3 q=make3(0,0,0); foreach_unique(aa in a){ q=mix3(mip(pyr,P,aa,u,v),mip(pyr,P,aa+1,u,v),f); } col=mix3(col,q,sstep(0.7f,1.5f,R)); }
      col=col*(ins*P.bright); 
      // dust and a wiped streak on the glass, seen only where there is light
      float g1=fbm2(u*0.05f+v*0.02f,v*0.035f,4),g2=vnoise2(u*0.9f,v*0.9f); float lum=dot3(mip(pyr,P,min(5,P.nl-1),u,v),make3(0.3f,0.5f,0.2f)); col=col+make3(0.9f,0.95f,1.f)*(lum*P.grime*(0.08f*g1+0.16f*sstep(0.91f,0.98f,g2)*sstep(2.f,0.5f,r)));
      // the room in the glass: a pale window, far out of focus
      float wx=(h.x-0.10f*W+d.x*300)/(0.16f*W),wy=(h.y-0.10f*H+d.y*200)/(0.25f*H); float wi=exp(-pow(abs(wx),6.f)-pow(abs(wy),6.f)); wi*=1-0.5f*exp(-wx*wx*300); col=col+make3(0.35f,0.5f,0.9f)*(P.refl*0.010f*wi*(0.7f+0.6f*g1)); }
    put(rgb,y*c.W+x,col); } }
