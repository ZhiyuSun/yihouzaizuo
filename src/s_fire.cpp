#include "core.h"
// Shot 1 — fourteen seconds, one fire
struct Spark{float t0,life,x,z,vx,vz,vy,ph,sz,amp;};
static vector<Spark> sp;
static V spos(const Spark&s,float a){ float w=s.amp*(0.25f+a*0.55f); return V(s.x+s.vx*a+w*sinf(a*2.1f+s.ph)*0.45f+0.10f*sinf(a*5.3f+s.ph*3),0.35f+s.vy*a+0.10f*a*a,s.z+s.vz*a+w*cosf(a*1.7f+s.ph*2)*0.45f); }
void sceneFire(Frame&f,float t){
  if(sp.empty()){ Rng r(7); for(int i=0;i<1500;i++){ Spark s; float u=r.u(); s.t0=1.6f+u*13.2f; s.life=1.6f+r.u()*3.8f; s.x=r.n()*0.13f; s.z=r.n()*0.13f; s.vx=r.n()*0.13f+0.05f; s.vz=r.n()*0.13f; s.vy=0.75f+r.u()*1.5f; s.ph=r.u()*6.28f; s.sz=0.45f+powf(r.u(),2.5f)*1.6f; s.amp=0.5f+r.u(); sp.push_back(s);} 
    for(int i=0;i<520;i++){ Spark s; s.t0=2.2f+r.u()*0.5f; s.life=1.2f+r.u()*2.4f; s.x=r.n()*0.12f; s.z=r.n()*0.12f; s.vx=r.n()*0.42f; s.vz=r.n()*0.42f; s.vy=1.0f+r.u()*2.2f; s.ph=r.u()*6.28f; s.sz=0.7f+r.u()*0.9f; s.amp=0.6f+r.u(); sp.push_back(s);} }
  float amt; { static Keys k{{0,0},{0.9f,0.004f},{1.5f,0.035f},{2.1f,0.10f},{2.45f,1.25f},{3.2f,0.86f},{4.2f,1.0f},{10,1.0f},{13.4f,0.9f}}; amt=max(0.f,k(t)); }
  float fl=1+0.16f*sinf(t*11.3f)*sinf(t*3.1f)+0.09f*sinf(t*23.7f+1)+0.07f*sinf(t*7.1f+2);
  // slow push, then the head tips back to the stars
  float pu=ease((t-1.0f)/12.5f); float tilt=ease((t-8.4f)/5.6f);
  V pos(mixf(0.85f,0.30f,pu),mixf(1.02f,1.22f,pu),mixf(7.7f,5.6f,pu));
  float pit=mixf(0.055f,0.86f,tilt), yaw=mixf(-0.10f,-0.045f,pu)-0.12f*tilt; V dir(sinf(yaw)*cosf(pit),sinf(pit),-cosf(yaw)*cosf(pit));
  float sw=0.0022f; dir=dir+V(sw*sinf(t*0.9f),sw*sinf(t*1.27f+1),0);
  ispc::Cam c=lookat(pos,pos+dir,mixf(1.9f,1.55f,tilt),f.W,f.H);
  ispc::FireP P; P.t=t; P.fire=amt*fl; P.sky=ss(2.4f,7.5f,t)*mixf(1.0f,1.9f,tilt); P.lx=0.05f*sinf(t*9); P.ly=0.62f+0.05f*sinf(t*12.7f); P.lz=0.05f*cosf(t*8.1f); P.up=ss(1.6f,2.8f,t)*(1+0.10f*sinf(t*3.3f));
  ispc::fire_render(f.rgb.p(),f.dep.data(),c,P,0,f.H);
  for(auto&s:sp){ float a=t-s.t0; if(a<0||a>s.life)continue; if(t<2.2f&&s.t0<2.2f&&h1((uint32_t)(s.ph*1e5))>0.06f)continue; V p=spos(s,a),q=spos(s,max(0.f,a-0.026f)); float x,y,z,x2,y2,z2; if(!proj(c,p,x,y,z)||!proj(c,q,x2,y2,z2))continue; if(x<-60||x>f.W+60||y<-60||y>f.H+60)continue;
    int xi=(int)x,yi=(int)y; if(xi>=0&&yi>=0&&xi<f.W&&yi<f.H&&f.dep[yi*f.W+xi]<z*0.98f)continue;
    float u=a/s.life; float I=powf(1-u,1.3f)*(0.75f+0.25f*sinf(a*31+s.ph)); V col=mix(V(9,3.6f,0.9f),V(4.2f,0.62f,0.05f),u)*I; float r=max(0.8f,s.sz*5.2f/z*(f.H/1080.f)); line_add(f,x,y,x2,y2,r,col*min(1.f,0.55f+r*0.25f)); }
  // first ember
  if(t<2.6f){ float x,y,z; if(proj(c,V(0,0.13f,0.05f),x,y,z)){ float I=ss(0.45f,1.1f,t)*(1-ss(2.0f,2.6f,t)); float g=0.7f+0.3f*sinf(t*7); dot_add(f,x,y,5*f.H/1080.f,V(3.2f,0.55f,0.06f)*I*g); dot_add(f,x,y,24*f.H/1080.f,V(0.34f,0.045f,0.004f)*I*g);} }
  Look&L=f.look; L.exposure=mixf(1.05f,1.45f,tilt); L.bloom=0.11f; L.ca=0.0006f; L.halation=0.09f; L.vig=1.0f; L.sh=V(-0.03f,-0.004f,0.045f); L.hi=V(0.03f,0.01f,-0.03f); L.contrast=0.22f;
}
