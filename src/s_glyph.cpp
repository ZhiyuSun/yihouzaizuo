#include "core.h"
// Shot 2 — the Milky Way turns out to be everything people ever wrote down
static int NG=0,NB=0,TS=128; static vector<uint8_t> A; static vector<vector<int>> SQ; static const float SIGT[6]={0.45f,1.6f,3.2f,6.4f,12,20};
void loadGlyphs(){ if(NG)return; FILE*f=fopen("../build/glyphs.bin","rb"); int h[3]; if(!f||fread(h,4,3,f)!=3)exit(3); NG=h[0];NB=h[1];TS=h[2]; A.resize((size_t)NG*NB*TS*TS); if(fread(A.data(),1,A.size(),f)!=A.size())exit(3); int n; if(fread(&n,4,1,f)!=1)exit(3); for(int i=0;i<n;i++){int m; if(fread(&m,4,1,f)!=1)exit(3); vector<int> q(m); if(fread(q.data(),4,m,f)!=(size_t)m)exit(3); SQ.push_back(q);} fclose(f); }
// em = glyph height in px, (ca,sa) in-plane rotation, sx = horizontal squeeze from facing, coc = blur diameter in px
void glyph_add(Frame&f,int g,float x,float y,float em,float ca,float sa,float sx,float coc,V c){ if(g<0)return; if(em<3.2f&&coc<3){ dot_add(f,x,y,em*0.30f,c*0.55f); return; }
  float sc=70.f/em; float sg=sqrtf(0.2f*sc*sc+0.07f*coc*coc*sc*sc); if(sg>26){ disc_add(f,x,y,coc*0.5f,c*(0.10f*em*em/(coc*coc+1))); return; }
  int l=0; while(l<4&&SIGT[l+1]<sg)l++; float w=sat((sg-SIGT[l])/(SIGT[l+1]-SIGT[l])); const uint8_t*a=&A[((size_t)g*NB+l)*TS*TS],*b=a+TS*TS;
  float half=min(63.f,36+2.4f*sg); float ext=half/sc*1.42f; int x0=max(0,(int)(x-ext)),x1=min(f.W-1,(int)(x+ext)+1),y0=max(0,(int)(y-ext)),y1=min(f.H-1,(int)(y+ext)+1); if(x0>x1||y0>y1)return; float isx=1/max(0.12f,fabsf(sx)); if(sx<0)isx=-isx;
  float k=1/255.f;
  for(int j=y0;j<=y1;j++){ float*p=&f.rgb.d[(size_t)(j*f.W+x0)*3]; float dy=j+0.5f-y; for(int i=x0;i<=x1;i++,p+=3){ float dx=i+0.5f-x; float u=(dx*ca+dy*sa)*sc*isx+64,v=(-dx*sa+dy*ca)*sc+64; if(u<1||v<1||u>=126||v>=126)continue; int iu=(int)u,iv=(int)v; float fu=u-iu,fv=v-iv; int o=iv*TS+iu;
      float q1=(a[o]*(1-fu)+a[o+1]*fu)*(1-fv)+(a[o+TS]*(1-fu)+a[o+TS+1]*fu)*fv; float q=q1; if(w>0.01f){ float q2=(b[o]*(1-fu)+b[o+1]*fu)*(1-fv)+(b[o+TS]*(1-fu)+b[o+TS+1]*fu)*fv; q=q1+(q2-q1)*w; } if(q<0.5f)continue; q*=k; p[0]+=c.x*q;p[1]+=c.y*q;p[2]+=c.z*q; } } }
int glyphCount(){ return NG; }
static const V C0(0,0,30);
struct Str{ int dir; float ox,oy,ph,tw,t0,R,inc,asc,om,hue,sz; int q; };
ispc::Cam gGC; float gBack=0,gHush=1;
void sceneGlyph(Frame&f,float t){ loadGlyphs(); const int NS=120,NP=330; static vector<Str> st; static vector<V> dust; if(st.empty()){ Rng r(21); for(int k=0;k<NS;k++){ Str s; float a=r.u()*6.2832f,q=sqrtf(-2*logf(max(1e-4f,r.u())))*0.62f; s.ox=cosf(a)*q*1.9f; s.oy=sinf(a)*q*0.52f; s.ph=r.u()*6.28f; s.tw=0.5f+r.u(); s.t0=3.9f+2.6f*r.u(); s.R=2.6f+7.2f*powf((k+0.5f)/NS,0.85f); s.inc=(r.u()-0.5f)*0.55f+(r.u()<0.22f?(r.u()-0.5f)*2.6f:0); s.asc=r.u()*6.28f; s.om=(0.16f+0.5f/s.R)*(r.u()<0.12f?-1:1); s.hue=r.u(); s.dir=s.ox<0?-1:1; s.sz=0.75f+0.5f*r.u(); s.q=(int)(r.u()*SQ.size()); st.push_back(s);} for(int i=0;i<9000;i++)dust.push_back(V(r.n(),r.n(),r.u())); }
  // camera: starts rolled so the river lies where the Milky Way was, levels out, then falls into the core
  float z; { static Keys k{{-1,-7.6f},{0,-6.8f},{3,-3.0f},{6.0f,3.0f},{8.6f,10.5f},{10.8f,17.5f},{12.6f,26.4f},{14.1f,29.2f}}; z=k(t); }
  float yy; { static Keys k{{-1,1.55f},{3,1.25f},{6,2.3f},{8.8f,2.1f},{11,0.7f},{12.6f,0.06f},{14,0}}; yy=k(t); } float xx; { static Keys k{{-1,-0.6f},{3,0.4f},{6,-1.2f},{8.8f,-0.7f},{11,-0.1f},{12.6f,0},{14,0}}; xx=k(t); }
  float roll; { static Keys k{{-1,-1.02f},{0.5f,-0.98f},{4.6f,-0.10f},{7,0.06f},{10,0.12f},{13.5f,0.55f}}; roll=k(t); }
  V P(xx,yy,z); V tg=mix(V(0.6f+0.5f*sinf(t*0.3f),0.2f,z+9),C0,ease((t-3.2f)/3.4f)); if(z>28.f)tg=V(0,0,z+3); P.z-=gBack; float foc=mixf(1.75f,1.45f,ss(8,13,t)); ispc::Cam c=lookat(P,tg,foc,f.W,f.H,roll); gGC=c;
  // the same sky we were looking at, thinning out
  { float a=max(1-ss(0.8f,4.2f,t),0.16f*(1-ss(7.5f,10.5f,t))); static Buf q; if(a>0){ float pit=0.86f,yaw=-0.045f-0.12f+t*0.004f; V d(sinf(yaw)*cosf(pit),sinf(pit),-cosf(yaw)*cosf(pit)); ispc::Cam s=lookat(V(0,1,0),V(0,1,0)+d,1.55f+0.05f*t,f.W,f.H); ispc::sky_only(f.rgb.p(),s,t+13.3f,1.9f*a+0.0f,900.f); } }
  float focus; { static Keys k{{0,6.5f},{4,6.0f},{7,14.f},{9,17.f},{11,9.f},{13.4f,2.5f}}; focus=k(t); } float ap=30.f*f.H/1080.f; float px=0.5f*f.H*foc;
  float born=ss(-0.7f,2.4f,t); float corebri=ss(5.2f,8.5f,t);
  V rR=vR(c),rU=vU(c);
  for(int k=0;k<NS;k++){ const Str&s=st[k]; float m=ease((t-s.t0)/2.6f); const vector<int>&q=SQ[s.q]; int L=q.size(); V warm=mix(V(1.0f,0.50f,0.16f),V(1.0f,0.80f,0.52f),s.hue); if(s.hue>0.86f)warm=V(0.42f,0.74f,1.0f);
    float ci=cosf(s.inc),si=sinf(s.inc),ca=cosf(s.asc),sa=sinf(s.asc);
    auto pos=[&](float i)->V{ float zz=-13.f+i*0.155f+t*0.85f; float bx=0.9f*sinf(zz*0.21f+0.6f)+0.35f*sinf(zz*0.47f); float a=zz*0.10f*s.tw+s.ph*0.12f; V A(bx+s.ox*cosf(a)-s.oy*2.2f*sinf(a),0.32f*sinf(zz*0.33f+1)+s.oy*cosf(a)+s.ox*0.24f*sinf(a)+0.05f*sinf(zz*1.7f+t*1.2f+s.ph),zz);
      if(m<=0)return A; float th=-s.dir*6.2831853f*i/NP+s.om*t+s.ph; float R=s.R*(1+0.012f*sinf(th*5+t)); V q0(cosf(th)*R,0,sinf(th)*R); V q1(q0.x,q0.y*ci-q0.z*si,q0.y*si+q0.z*ci); V B=C0+V(q1.x*ca-q1.y*sa*0.25f,q1.y+q1.x*sa*0.25f,q1.z); V M=mix(A,B,m); float sw=sinf(m*3.14159f)*1.4f; return M+V(sinf(s.ph+m*4)*sw,cosf(s.ph*2+m*3)*sw*0.8f,0); };
    for(int i=0;i<NP;i++){ int g=q[s.dir>0?i%L:(L-1-i%L)]; if(g<0)continue; float bd=born*1.35f-0.35f*h1(k*331+i); if(bd<=0)continue; V p=pos(i); float x,y,zc; if(!proj(c,p,x,y,zc)||zc<0.10f)continue; float em=mixf(0.135f,0.105f,m)*s.sz*(0.8f+0.05f*s.R*m)*px/zc; if(x<-em*2||x>f.W+em*2||y<-em*2||y>f.H+em*2)continue;
      V p2=pos(i+0.6f); float x2,y2,z2; if(!proj(c,p2,x2,y2,z2))continue; float dx=x2-x,dy=y2-y,dl=sqrtf(dx*dx+dy*dy)+1e-6f; float full=len(p2-p)*px/zc; float cosang=dx/dl,sinang=dy/dl; float sx=sat(dl/max(1e-5f,full)*1.05f); if(cosang<0){cosang=-cosang;sinang=-sinang;}
      float coc=ap*fabsf(1/zc-1/focus)*2.2f*(1080.f/1080.f); coc=min(coc,140.f*f.H/1080.f);
      float pulse=powf(0.5f+0.5f*sinf(i*0.085f-t*2.6f+s.ph*3),14.f); float I=(0.30f+2.6f*pulse+0.35f*h1(k*77+i*13))*sat(bd*1.4f)*expf(-zc*0.028f)*mixf(1.0f,0.9f,m); I*=ss(0.10f,0.9f,zc);
      float bl=em*em/(em*em+coc*coc*0.8f); V cc=warm*(I*(0.16f+0.84f*bl)*1.2f); glyph_add(f,g,x,y,em,cosang,sinang,max(0.25f,sx),coc,cc); } }
  // dust between the lines
  for(size_t i=0;i<dust.size();i++){ V&d=dust[i]; float zz=-10+d.z*40+t*0.5f; float bx=0.9f*sinf(zz*0.21f+0.6f)+0.35f*sinf(zz*0.47f); V p(bx+d.x*1.6f,d.y*0.8f+0.3f*sinf(zz*0.33f+1),zz); float m=ease((t-4.2f)/3); if(m>0){ float R=1.2f+9*h1(i),th=h1(i*7+1)*6.28f+t*(0.1f+0.6f/R); p=mix(p,C0+V(cosf(th)*R,d.y*0.5f*(0.3f+R*0.12f),sinf(th)*R),m); } float x,y,zc; if(!proj(c,p,x,y,zc)||zc<0.3f)continue; float coc=min(60.f,ap*fabsf(1/zc-1/focus)*2.2f); float I=0.32f*born*expf(-zc*0.03f); if(coc>4)disc_add(f,x,y,coc*0.5f,V(1,0.62f,0.30f)*(I*6/(coc*coc))); else dot_add(f,x,y,0.8f,V(1,0.62f,0.30f)*I); }
  // the core
  { float x,y,zc; if(proj(c,C0,x,y,zc)){ float R=0.5f*px/zc; float br=corebri*(1+0.06f*sinf(t*5)); int w=f.W,h=f.H; float iR=1/R; for(int j=0;j<h;j++){ float*p=&f.rgb.d[(size_t)j*w*3]; float dy=(j-y)*iR; for(int i=0;i<w;i++,p+=3){ float dx=(i-x)*iR; float d2=dx*dx+dy*dy; float g=0.9f/(1+d2*7)/(1+d2*0.35f); g=g*g*5.5f+0.05f/(1+d2*0.4f); g*=br; p[0]+=g*1.0f;p[1]+=g*0.70f;p[2]+=g*0.38f; } } f.look.rays=0.55f*corebri; f.look.rx=x; f.look.ry=y; } }
  Look&L=f.look; L.exposure=mixf(1.45f,1.1f,ss(0.5f,4,t)); L.bloom=0.13f; L.halation=0.08f; L.ca=mixf(0.0006f,0.0018f,ss(2,9,t)); L.vig=0.9f; L.sh=V(-0.03f,0.0f,0.05f); L.hi=V(0.02f,0.008f,-0.02f); L.contrast=0.25f; float fl=ease((t-12.25f)/1.25f); L.flash=V(1.0f,0.76f,0.44f)*(fl*fl*3.6f);
}
