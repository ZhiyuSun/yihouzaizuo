#include "core.h"
#include "city_ispc.h"
extern void loadGlyphs(); extern int glyphCount(); extern void glyph_add(Frame&f,int g,float x,float y,float em,float ca,float sa,float sx,float coc,V c);
static float h2(int a,int b){ return h1((uint32_t)(a*7919+b*104729+13)); }
static bool vis(Frame&f,float x,float y,float z){ int xi=(int)x,yi=(int)y; if(xi<0||yi<0||xi>=f.W||yi>=f.H)return true; return f.dep[yi*f.W+xi]>z*0.985f; }
static void cars(Frame&f,const ispc::Cam&c,float t,float g,float zf){ for(int lane=0;lane<6;lane++){ int dir=lane<3?1:-1; float lx=(lane<3?-1:1)*(0.55f+0.62f*(lane%3)); for(int i=0;i<120;i++){ float sp=2.6f+1.3f*h2(lane,i%7); float L=300; float z=fmodf(h2(i,lane)*L+dir*sp*t+L*20,L)-90; if(h2(i+9,lane+3)>g)continue; V p(lx,0.09f,z); float x,y,zc; if(!proj(c,p,x,y,zc)||!vis(f,x,y,zc))continue; float r=0.055f*c.foc/zc*0.5f*f.H; float k=expf(-zc*0.012f); bool toward=(dir*c.fz<0); V col=toward?V(3.2f,2.9f,2.3f):V(2.6f,0.16f,0.05f); float s=0.12f*c.foc/zc*0.5f*f.H; float rr=max(0.75f,r*0.5f); float ie=min(1.f,r/0.5f); if(s>1.6f){ dot_add(f,x-s,y,rr,col*(k*ie)); dot_add(f,x+s,y,rr,col*(k*ie)); for(int q=-1;q<=1;q+=2)line_add(f,x+q*s,y+rr*2.2f,x+q*s*1.02f,y+rr*2.2f+r*7,max(0.8f,rr*0.9f),col*(k*ie*0.055f)); } else dot_add(f,x,y,max(rr,0.8f),col*(k*ie*1.3f)); } } }
static void drones(Frame&f,const ispc::Cam&c,float t,float g){ for(int L=0;L<7;L++){ float y0=11+3.2f*L+2*h1(L), a=(h1(L*3+1)-0.5f)*1.3f; for(int i=0;i<46;i++){ float s=fmodf(h2(L,i)*160+(L&1?1:-1)*t*(4.5f+2*h1(L*5))+1600,160)-80; V p(s*cosf(a)+8*sinf(s*0.03f+L),y0+1.2f*sinf(s*0.05f+L),62+18*(L-3)*0.6f+s*sinf(a)); float x,y,z; if(!proj(c,p,x,y,z)||!vis(f,x,y,z))continue; float k=g*expf(-z*0.010f); float q=0.65f+0.35f*sinf(t*6+i); dot_add(f,x,y,max(0.8f,0.07f*c.foc/z*0.5f*f.H),V(0.75f,1.35f,1.9f)*(k*q)); } } }
// Shot 3a — a city lights up, one window at a time
float gHis=0; static const V HP(5.06f,7.15f,-19.31f);
void sceneCity(Frame&f,float t){ loadGlyphs();
  static Keys kz{{-0.5f,-86},{0,-80},{4,-46},{8,-18},{11,-2}}, ky{{-0.5f,41},{0,38},{3,24},{6,14.5f},{10.6f,10.2f}}, kx{{0,-7.5f},{4,-3.5f},{8,1.4f},{11,2.6f}};
  V P(kx(t),ky(t),kz(t)); V T(mixf(6,-1.0f,ease(t/9)),mixf(2,13.5f,ease(t/8)),mixf(10,72,ease(t/6))); ispc::Cam c=lookat(P,T,mixf(1.7f,2.0f,ease(t/10)),f.W,f.H,mixf(-0.10f,0.02f,ease(t/7)));
  ispc::CityP p; memset(&p,0,sizeof p); p.t=t; p.wx=0;p.wz=-40; p.wave=ss(0,1,t/8.2f)*0+powf(max(0.f,t-0.1f)/7.0f,1.25f)*210; p.waveW=22; p.off=-1e3f; p.dusk=mixf(1.25f,0.80f,ease(t/9)); p.fog=0.020f; p.street=1; p.spp=2; p.glow=1; p.sphR=0;p.cor=0;
  ispc::city_render(f.rgb.p(),f.dep.data(),c,p,0,f.H);
  float g=ss(0.6f,4.5f,t); cars(f,c,t+20,g,0); drones(f,c,t,ss(3,7,t));
  if(gHis>0.001f){ float x,y,z; if(proj(c,HP,x,y,z)){ float r=0.30f*c.foc/z*0.5f*f.H; dot_add(f,x,y,max(2.6f*f.H/1080,r*0.50f),V(6.5f,3.8f,1.5f)*gHis); dot_add(f,x,y,max(9.f*f.H/1080,r*2.6f),V(0.50f,0.26f,0.09f)*gHis); } }
  // words come down as light and settle into windows
  if(t<7.5f){ Rng r(5); for(int i=0;i<5200;i++){ float a=r.u(),b=r.u(),e=r.u(),h=r.u(),q=r.u(); V tg((a-0.5f)*90,1+13*b*b,-66+e*150); float dist=sqrtf(tg.x*tg.x+(tg.z+40)*(tg.z+40)); float land=0.15f+powf((dist+10)/210.f,0.8f)*7.0f+0.5f*q; float u=(t-(land-2.0f))/2.0f; if(u<=0||u>=1)continue; float d=1-u; V p2=tg+V((h-0.5f)*9*d*d+1.4f*sinf(q*30+u*5)*d,30*d*d,(q-0.5f)*9*d*d); float x,y,z; if(!proj(c,p2,x,y,z)||z<0.5f||!vis(f,x,y,z))continue; float em=0.52f*c.foc/z*0.5f*f.H; float I=ss(0,0.15f,u)*(1-0.5f*u)*1.5f*expf(-z*0.012f); V cc=mix(V(1,0.55f,0.2f),V(1,0.8f,0.5f),h)*I; if(em<5)dot_add(f,x,y,max(0.8f,em*0.22f),cc); else glyph_add(f,min(glyphCount()-1,(int)(q*glyphCount())),x,y,min(em,120.f),1,0,1,0,cc); } }
  Look&L=f.look; L.exposure=1.45f; L.bloom=0.12f; L.halation=0.09f; L.streak=0.10f; L.vig=0.85f; L.ca=0.0005f; L.grain=0.013f; L.sh=V(-0.045f,0.0f,0.05f); L.hi=V(0.035f,0.01f,-0.035f); L.contrast=0.30f; float fl=1-ease(t/1.15f); L.flash=V(1.0f,0.76f,0.44f)*(fl*fl*fl*fl*4.2f);
}
// Shot 4 — the same light, taken by one
void sceneSphere(Frame&f,float t){ float end=ss(11.6f,12.15f,t);
  V P(mixf(0.9f,0.25f,ease(t/12)),mixf(2.6f,1.15f,ease(t/7)),mixf(-14,-3.5f,t/13.3f)); float pit=mixf(0.17f,0.375f,ease((t-0.5f)/7.5f)); V T=P+V(0.02f*sinf(t*0.4f),sinf(pit),cosf(pit)); float sh=0.0016f*ss(5,11,t); T=T+V(sh*sinf(t*31),sh*sinf(t*37+1),0);
  ispc::Cam c=lookat(P,T,mixf(1.55f,1.35f,ease(t/12)),f.W,f.H,0.02f*sinf(t*0.3f));
  ispc::CityP p; memset(&p,0,sizeof p); p.t=t+9; p.wx=0;p.wz=0;p.wave=1e4f;p.waveW=1; p.ox=0;p.oz=66; p.off=mixf(-24,72,powf(sat((t-0.7f)/5.6f),0.95f)); p.solo=powf(sat((t-6.1f)/5.3f),1.15f); p.dusk=mixf(0.30f,0.03f,ease(t/7)); p.fog=0.020f; p.street=1; p.spp=2; p.glow=0.85f; float app=ease((t+0.4f)/4.5f); float col0=1-ease((t-11.75f)/0.5f); float SY=mixf(92,64,app); p.sphR=max(0.05f,33*mixf(0.55f,1.0f,app)*(col0*col0)); p.sx=0;p.sy=SY;p.sz=118; p.cor=(0.22f+0.98f*ss(1.5f,10.8f,t))*(1+1.6f*ss(11.75f,12.2f,t))*(1-ss(12.25f,12.4f,t))*(1+0.05f*sinf(t*9)*ss(4,10,t));
  { // place relative to camera
    p.sy-=P.y; p.sz-=P.z; p.sx-=P.x; }
  ispc::city_render(f.rgb.p(),f.dep.data(),c,p,0,f.H);
  cars(f,c,t+31,1-ss(3,9,t),0);
  // light drawn off every facade, up and in
  { V S(0,SY,118); float R=33*mixf(0.55f,1.0f,app); V ax=nrm(S-P); V ex=nrm(cross(V(0,1,0),ax)),ey=cross(ax,ex); float Ls=len(S-P); static vector<float> rn; if(rn.empty()){ Rng r(77); for(int i=0;i<16000*6;i++)rn.push_back(r.u()); }
    for(int i=0;i<16000;i++){ float*r=&rn[i*6]; float side=r[0]<0.5f?-1:1; float aa=fabsf(2*r[0]-1); V s0(side*(4.25f+(r[5]<0.55f?0.3f:30.f)*aa*aa),1.0f+(r[5]<0.55f?20.f:16.f)*r[1]*r[1],-1+108*powf(r[2],1.5f)); float dz=s0.z-66; float d=sqrtf(s0.x*s0.x+dz*dz); float t0=0.5f+3.1f*powf(sat((d+24+r[3]*22+3)/150.f),0.9f)+0.5f*r[4]; float life=2.8f+1.5f*r[3]; float u0=(t-t0)/life; if(u0<=0||u0>=1)continue;
      V w=s0-P; float l0=dot(w,ax),x0=dot(w,ex),y0=dot(w,ey); float th0=atan2f(y0,x0),ro=sqrtf(x0*x0+y0*y0);
      auto at=[&](float u)->V{ float v=u*u*(3-2*u); v=v*(0.35f+0.65f*v); float l=mixf(l0,Ls,v); float rho=mixf(ro,R*1.03f,powf(v,1.15f)); float th=th0+1.9f*v*v+0.35f*sinf(r[3]*40+u*4)*u*(1-u); return P+ax*l+ex*(cosf(th)*rho)+ey*(sinf(th)*rho)+V(0,3.5f*u*(1-u),0); };
      V p1=at(u0),p0=at(max(0.f,u0-0.011f)); float x,y,z,xx,yy,zz; if(!proj(c,p1,x,y,z)||!proj(c,p0,xx,yy,zz))continue; if(!vis(f,x,y,min(z,300.f)))continue; float I=ss(0,0.07f,u0)*(1-0.6f*ss(0.9f,1,u0))*(1-end)*(0.30f+1.0f*r[4]*r[4]); V col=mix(V(1.35f,0.66f,0.24f),V(1.5f,0.52f,0.30f),u0)*I; float rad=max(0.72f,0.035f*c.foc/z*0.5f*f.H); line_add(f,xx,yy,x,y,min(rad,4.f),col*min(1.f,0.5f+1.2f/max(1.f,rad))); } }
  // ash: drifting up, not down
  { Rng r(3); for(int i=0;i<900;i++){ float a=r.u(),b=r.u(),e=r.u(),q=r.u(); V p2(P.x+(a-0.5f)*16,fmodf(b*11+t*(0.35f+0.5f*q),11)-0.5f,P.z+0.8f+e*18); p2.x+=0.35f*sinf(t*0.8f+q*30); float x,y,z; if(!proj(c,p2,x,y,z)||z<0.5f||!vis(f,x,y,z))continue; float coc=min(26.f,fabsf(1/z-1/9.f)*34)*f.H/1080.f; float I=0.10f*(0.4f+p.cor)*(1-end); V cc=V(1,0.55f,0.42f)*I; if(coc>3)disc_add(f,x,y,coc*0.5f,cc*(5/(coc*coc)+0.02f)); else dot_add(f,x,y,max(0.8f,0.012f*c.foc/z*0.5f*f.H),cc*1.4f); } }
  // the last of it collapses to a point
  if(t>11.75f&&t<12.75f){ float x,y,z; if(proj(c,V(0,SY,118),x,y,z)){ float k=ss(11.9f,12.2f,t)*(1-ss(12.3f,12.6f,t)); dot_add(f,x,y,3.2f*f.H/1080,V(12,8.5f,6)*k); } }
  Look&L=f.look; L.exposure=1.5f; L.bloom=0.13f; L.halation=0.08f; L.streak=0.28f*ss(2,9,t); L.vig=1.15f; L.ca=mixf(0.0010f,0.0032f,ss(4,11,t)); L.sat=mixf(1.0f,0.78f,ss(1,6,t)); L.sh=V(-0.02f,-0.006f,0.02f); L.hi=V(0.03f,-0.004f,-0.02f); L.contrast=0.42f; L.fade=1-ss(12.55f,12.85f,t);
  { float x,y,z; if(p.cor>0.05f&&proj(c,V(0,SY,118),x,y,z)){L.rays=0.34f*ss(2,9,t);L.rx=x;L.ry=y;} }
}
