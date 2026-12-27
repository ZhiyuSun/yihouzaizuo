#include "lib.isph"
#define CW 3.7f
#define CH 3.15f
static inline float step01(float x){ return sstep(-0.12f,0.12f,x); }
#include "people.isph"
static inline float actors(int type,v2 p,float t,float &g){ float d=10; g=10; // g: things that glow through (paper, leaves)
  if(type==0){ // two people, one table — one talks, one listens
    float ta=0.5f+0.5f*sin(t*1.7f)*sin(t*0.63f+1); v2 hl={-0.92f,0.50f},hr={0.90f,0.50f};
    v2 e1={0.17f+0.03f*ta,-0.17f+0.06f*ta},h1v={0.20f,0.10f+0.16f*ta},e2={0.12f,-0.24f},h2v={0.25f,0.03f}; d=person(p,hl,1,0.055f+0.02f*ta,e1,h1v,e2,h2v,1,1,true,0.012f*sin(t*2.1f));
    v2 e3={0.22f,-0.22f},h3v={-0.105f,0.345f},e4={0.24f,-0.22f},h4v={0.20f,0.0f}; float no=0.018f*sstep(0.2f,1.f,sin(t*1.25f+2)); d=min(d,person(p,hr,-1,0.15f,e3,h3v,e4,h4v,1.04f,0,true,no));
    v2 tb={0,0.715f}; d=min(d,box2(p,tb,0.50f,0.022f)); v2 lg={0,0.36f}; d=min(d,box2(p,lg,0.026f,0.35f)); v2 c1={-0.24f,0.775f},c2={0.26f,0.775f}; d=min(d,min(box2(p,c1,0.040f,0.042f),box2(p,c2,0.040f,0.042f)));
    v2 b1={-1.17f,0.62f},b2={1.16f,0.62f}; d=min(d,min(box2(p,b1,0.020f,0.46f),box2(p,b2,0.020f,0.46f))); v2 s1={-0.98f,0.40f},s2={0.98f,0.40f}; d=min(d,min(box2(p,s1,0.2f,0.02f),box2(p,s2,0.2f,0.02f))); }
  else if(type==1){ v2 hp={0.18f,0.52f}; v2 e1={0.16f,-0.24f},h1v={0.22f,0.10f}; d=person(p,hp,-1,-0.07f,e1,h1v,e1,h1v,1,2,true,0.03f); v2 ac={0.38f,0.62f},as={0.16f,0.28f}; d=min(d,min(box2(p,ac,0.10f,0.42f)-0.05f,box2(p,as,0.30f,0.13f)-0.05f)); v2 bk={-0.26f,0.98f}; float bx=(p.x-bk.x); float by=(p.y-bk.y)-abs(bx)*0.4f; g=max(abs(by)-0.10f,abs(bx)-0.10f); v2 lp={-0.78f,0.8f}; d=min(d,box2(p,lp,0.014f,0.8f)); }
  else if(type==2){ float sw=0.035f*sin(t*1.2f); v2 hp={0.05f+sw,0.92f}; v2 e1={0.17f,-0.20f},h1v={0.10f,0.20f},h2v={0.14f,0.14f}; d=person(p,hp,1,0.02f,e1,h1v,e1,h2v,1.02f,1,false,0.03f); v2 bh_={0.27f+sw,1.56f},bb={0.27f+sw,1.36f},bc={0.20f+sw,1.18f}; d=min(d,min(ell2(p,bh_,0.075f,0.085f),cap2(p,bb,bc,0.085f,0.09f))); }
  else if(type==3){ v2 hp={-0.32f,0.92f}; float ti=0.03f*sin(t*0.9f); v2 e1={0.16f,-0.16f},h1v={0.22f,0.06f+ti},e2={0.02f,-0.26f},h2v={0.06f,-0.20f}; d=person(p,hp,1,0.03f,e1,h1v,e2,h2v,1,2,false,0.035f); v2 can={0.20f,1.24f+ti},sp1={0.27f,1.23f+ti},sp2={0.42f,1.33f+ti}; d=min(d,min(box2(p,can,0.07f,0.055f),cap2(p,sp1,sp2,0.012f,0.012f)));
    for(uniform int i=0;i<9;i++){ uniform float a=1.57f+(i-4)*0.33f; uniform float L=0.36f+0.12f*((i*7)%5)*0.25f; float bend=0.05f*sin(t*0.7f+i); v2 r0={0.62f,0.72f},r1={0.62f+cos(a)*L*0.55f,0.72f+sin(a)*L*1.05f+bend*0.3f},r2v={0.62f+cos(a)*L*1.15f+bend*0.3f,0.72f+sin(a)*L*1.05f}; d=min(d,min(cap2(p,r0,r1,0.012f,0.030f),cap2(p,r1,r2v,0.030f,0.006f))); } v2 pt={0.62f,0.62f}; d=min(d,box2(p,pt,0.10f-0.02f*(0.7f-p.y),0.10f)); v2 st={0.62f,0.26f}; d=min(d,box2(p,st,0.17f,0.26f)); }
  else if(type==4){ v2 b={0.25f,0.72f},b2={0.21f,0.92f}; d=smin(ell2(p,b,0.135f,0.17f),ell2(p,b2,0.085f,0.10f),0.07f); v2 hd={0.17f,1.03f}; d=smin(d,ell2(p,hd,0.078f,0.068f),0.02f); v2 e1={0.125f,1.08f},e1t={0.112f,1.135f},e2={0.21f,1.085f},e2t={0.222f,1.138f}; d=min(d,min(cap2(p,e1,e1t,0.024f,0.004f),cap2(p,e2,e2t,0.024f,0.004f))); float w=0.10f*sin(t*1.4f); v2 t0={0.36f,0.62f},t1={0.56f,0.62f+w*0.3f},t2={0.68f,0.72f+w}; d=smin(d,min(cap2(p,t0,t1,0.03f,0.024f),cap2(p,t1,t2,0.024f,0.016f)),0.02f); v2 sl={0,0.545f}; d=min(d,box2(p,sl,1.4f,0.02f)); }
  else if(type==5){ v2 hp={-0.30f,0.52f}; float ty=0.012f*sin(t*9); v2 e1={0.13f,-0.25f},h1v={0.24f,0.03f+ty},h2v={0.25f,0.03f-ty}; d=person(p,hp,1,0.06f,e1,h1v,e1,h2v,1,0,true,0.01f); v2 tb={0.32f,0.72f},lg={0.80f,0.36f}; d=min(d,min(box2(p,tb,0.52f,0.02f),box2(p,lg,0.022f,0.36f))); v2 l0={0.36f,0.755f},l1={0.52f,1.02f}; d=min(d,cap2(p,l0,l1,0.010f,0.010f)); v2 ch={-0.50f,0.66f}; d=min(d,box2(p,ch,0.02f,0.42f)); }
  else if(type==6){ float sw=0.05f*sin(t*1.05f),b=0.02f*abs(sin(t*1.05f)); v2 h1v={-0.13f+sw,0.92f+b},h2v={0.13f+sw,0.86f+b}; v2 e1={0.15f,-0.10f},q1={0.14f,0.10f},e2={0.12f,-0.22f},q2={0.16f,0.03f}; d=person(p,h1v,1,0.03f,e1,q1,e2,q2,1.03f,0,false,0.02f); v2 e3={0.14f,-0.02f},q3={0.12f,0.12f}; d=min(d,person(p,h2v,-1,0.03f,e3,q3,e2,q2,0.95f,1,false,0.035f)); }
  else if(type==9){ v2 hp={0,0.92f}; float bw=sin(t*2.6f); v2 e1={0.20f,-0.06f},h1v={0.17f,0.13f},e2={0.14f+0.03f*bw,-0.15f},h2v={0.10f+0.09f*bw,0.20f-0.03f*bw}; d=person(p,hp,1,0,e1,h1v,e2,h2v,1,1,false,0.02f); v2 v0={0.10f,1.47f},v1={0.44f,1.54f}; d=min(d,cap2(p,v0,v1,0.055f,0.012f)); v2 w0={0.24f+0.12f*bw,1.36f},w1={0.26f+0.30f*bw,1.78f}; d=min(d,cap2(p,w0,w1,0.006f,0.006f)); }
  return d; }
static uniform const int8 LAY[7][13]={ {8,7,8,1,8,3,8,7,8,5,8,8,7},{3,8,5,7,9,8,4,8,2,8,6,7,8},{8,2,8,4,8,7,1,8,5,3,8,8,1},{7,6,8,2,7,5,0,8,9,7,1,8,4},{8,8,3,8,6,8,7,2,8,4,8,5,8},{5,8,7,1,8,9,8,3,7,8,6,8,2},{8,4,8,8,5,8,2,8,1,8,7,3,8} };
struct HimP { uniform float t,on, rain,day,lap,lampk,pres,hh,ph,lb,others,fold,snow,papers,warm; };
static inline void ik(v2 d,uniform float a,uniform float b,uniform float bend,v2 &e,v2 &h){ float l=len2(d); float L=clamp(l,0.05f,a+b-0.01f); v2 dir=d*(1.f/max(l,1e-4f)); v2 dd=dir*L; float x=(a*a-b*b+L*L)/(2*L); float y=sqrt(max(a*a-x*x,0.f)); e=make2(dir.x*x+dir.y*y*bend,dir.y*x-dir.x*y*bend); h=dd-e; }
static inline float bx2(v2 p,float cx,float cy,float hx,float hy){ v2 c={cx,cy}; return box2(p,c,hx,hy); }
static inline float rod(v2 p,float ax,float ay,float bx,float by,float r){ v2 a={ax,ay},b={bx,by}; return cap2(p,a,b,r,r); }
static inline float furn(v2 p){ float d=min(bx2(p,0.26f,0.72f,0.78f,0.020f),min(bx2(p,-0.44f,0.36f,0.022f,0.36f),bx2(p,0.98f,0.36f,0.022f,0.36f))); 
  d=min(d,min(bx2(p,-0.72f,0.66f,0.022f,0.44f),bx2(p,-0.52f,0.40f,0.22f,0.024f))); d=min(d,min(bx2(p,0.25f,0.745f,0.155f,0.009f),rod(p,0.405f,0.752f,0.485f,1.055f,0.010f))); // desk, chair, laptop
  d=min(d,max(abs(p.x-0.66f)-(0.036f+0.10f*(p.y-0.78f)),abs(p.y-0.79f)-0.050f)); d=min(d,rod(p,0.665f,0.83f,0.70f,0.90f,0.005f)); // a noodle cup with a fork in it
  d=min(d,max(abs(p.x-0.90f)-0.115f,abs(p.y-0.83f)-0.090f)); // the box he carried home
  for(uniform int i=0;i<7;i++){ uniform float a=1.57f+(i-3)*0.27f; uniform float L=0.17f+0.05f*((i*5)%3); v2 r0={0.93f,0.90f},r1={0.93f+cos(a)*L*0.6f,0.90f+sin(a)*L},r2v={0.93f+cos(a)*L*1.25f,0.90f+sin(a)*L*0.95f}; d=min(d,min(cap2(p,r0,r1,0.007f,0.018f),cap2(p,r1,r2v,0.018f,0.004f))); }
  return d; }
static inline float himF(v2 p,float t,const uniform HimP &P){ float hh=P.hh,ph=P.ph; float lean=0.075f+0.15f*hh-0.10f*P.lb+0.02f*ph; v2 hip={-0.38f,0.50f}; v2 sh={hip.x+lean+0.02f,hip.y+0.475f}; float ty=0.016f*sin(t*13)*(1-hh)*(1-ph)*(1-P.lb); float nod=0.05f*hh+0.012f*sin(t*1.1f)+0.02f*P.lb*-1; v2 hd={hip.x+lean*1.32f+0.035f+nod,hip.y+0.745f-0.4f*abs(nod)};
  v2 k1={0.17f,0.785f+ty},k2={0.21f,0.785f-ty},f1={hd.x+0.075f,hd.y-0.055f},f2={hd.x+0.085f,hd.y+0.005f},er={hd.x+0.022f,hd.y-0.070f},lp={-0.14f,0.66f}; v2 a1=k1*(1-hh)+f1*hh,a2=k2*(1-hh)+f2*hh; a1=a1*(1-ph)+er*ph; a2=a2*(1-ph)+make2(0.02f,0.765f)*ph; a1=a1*(1-P.lb)+lp*P.lb; a2=a2*(1-P.lb)+make2(-0.10f,0.655f)*P.lb; v2 e1,h1,e2,h2; ik(a1-sh,0.285f,0.285f,1.f,e1,h1); ik(a2-sh,0.285f,0.285f,1.f,e2,h2); float d=person(p,hip,1,lean,e1,h1,e2,h2,1,0,true,nod); return d; }
static inline float hit1(v2 p,float t,const uniform HimP &P,bool body){ float d=furn(p); if(body) d=min(d,himF(p,t,P)); return d; }
// rain on glass: beads that sit, and beads that run
static inline float rainH(float u,float v,uniform float t){ float h=0; { float gx=u*17,gy=v*17; int ix=(int)floor(gx),iy=(int)floor(gy); float a=hash2(ix,iy),b=hash2(ix+31,iy-17),c=hash2(ix-7,iy+53); float dx=gx-ix-0.25f-0.5f*a,dy=gy-iy-0.25f-0.5f*b; float r=0.05f+0.24f*c*c*c; float life=fract(t*0.05f+a*7+b*3); h+=sstep(r,0.f,sqrt(dx*dx+dy*dy))*sstep(0.f,0.1f,life)*sstep(1.f,0.7f,life)*(c>0.5f?1.f:0.f)*0.8f; }
  for(uniform int L=0;L<2;L++){ uniform float s=L==0?5.2f:8.3f; float gx=u*s+L*3.7f; int ix=(int)floor(gx); float cs=hash2(ix,L*9+1); float sp=0.10f+0.16f*hash2(ix,L*9+2); float yy=v*0.62f+t*sp+cs*9; int iy=(int)floor(yy); float n=hash2(ix*3+L,iy); float fy=yy-iy; float wig=sin(v*7.0f+n*20)*0.10f+sin(v*17.f+n*7)*0.04f; float x0=0.5f+(n-0.5f)*0.45f+wig; float hd=0.22f+0.35f*n; float dx=(gx-ix-x0),dy=(fy-hd); float dr=sqrt(dx*dx*1.0f+dy*dy*(s*s/0.38f)*0.42f); h+=sstep(0.15f,0.02f,dr); // head
    float tr=sstep(hd,hd+0.02f,fy)*sstep(1.f,0.35f,fy)*sstep(0.060f,0.015f,abs(dx)); h+=tr*0.28f; }
  return h; }
static inline v3 mine(v3 ro,v3 rd0,float u,float v,v3 h,float fw,const uniform HimP &P){ v3 rd=rd0; uniform float t=P.t; float rm=0,gl=0; if(P.rain>0.01f){ const uniform float e=0.006f; float h0=rainH(u,v,t),hx=rainH(u+e,v,t),hy=rainH(u,v+e,t); rm=sat(h0*1.6f)*P.rain; float nx=(hx-h0)/e,ny=(hy-h0)/e; float k=0.030f*P.rain; rd.x-=nx*k; rd.y-=ny*k; rd=norm3(rd); gl=sat(-(nx*0.5f+ny*0.8f)*0.05f)*P.rain; }
  const uniform float RW=1.72f,RT=1.16f,RB=-1.45f,RD=3.3f; float tx=((rd.x>0?RW:-RW)-ro.x)/rd.x,tyy=((rd.y>0?RT:RB)-ro.y)/rd.y,tz=RD/rd.z; float tr=min(tx,min(tyy,tz)); v3 q=ro+rd*tr; v3 nr= tr==tz?make3(0,0,-1):(tr==tx?make3(rd.x>0?-1:1,0,0):make3(0,rd.y>0?-1:1,0));
  v3 lamp=make3(-0.52f,-0.10f,1.50f),lc=make3(1.f,0.58f,0.24f); v3 scr=make3(-0.40f,-0.52f,1.42f),sc=mix3(make3(0.34f,0.62f,1.f),make3(1.f,0.72f,0.40f),P.warm)*(P.lap*P.pres*(1+0.05f*sin(t*3.1f)*sin(t*1.7f)));
  v3 L=lamp-q; float l2=dot3(L,L); float nl=max(dot3(nr,L*(1.f/sqrt(l2))),0.f); v3 L2=scr-q; float l3=dot3(L2,L2); float n2=max(dot3(nr,L2*(1.f/sqrt(l3))),0.f)*sat(0.35f+0.65f*sat((L2.x)*1.2f+0.6f));
  v3 wc=make3(0.50f,0.52f,0.50f); if(tr==tyy&&rd.y<0) wc=make3(0.30f,0.19f,0.12f)*(0.8f+0.4f*fract(q.x*3.f)); float tex=0.86f+0.22f*fbm2(q.x*3+q.z*2,q.y*3,3);
  if(tr==tz){ float qx=-q.x; // the far wall, read left to right
    { float fx=qx+1.24f,fy=q.y-0.16f; float hg=max(abs(fx)-(0.19f+0.05f*(0.30f-fy)),abs(fy)-0.36f); { float sx=abs(fx); float sl=max(abs((sx-0.27f)*0.94f+(fy-0.08f)*0.34f)-0.055f,abs((fy-0.08f)*0.94f-(sx-0.27f)*0.34f)-0.26f); hg=min(hg,sl); } if(hg<0) wc=make3(0.13f,0.17f,0.24f)*(0.7f+0.5f*fbm2(fx*9,fy*3,3)); if(abs(fx)<0.012f&&fy>0.42f&&fy<0.50f) wc=make3(0.05f,0.05f,0.05f); float ly=abs(fx-0.02f*sin(fy*5))-0.012f; if(ly<0&&fy<0.38f&&fy>-0.12f) wc=make3(0.55f,0.10f,0.07f); if(max(abs(fx-0.02f)-0.055f,abs(fy+0.20f)-0.075f)<0) wc=make3(0.80f,0.80f,0.78f); } // a shirt on a hook, a work badge
    { float sy=q.y+0.02f,sx=qx-1.02f; if(abs(sx)<0.40f&&sy>0&&sy<0.02f) wc=make3(0.07f,0.045f,0.03f); if(abs(sx)<0.38f&&sy>=0.02f&&sy<0.14f+0.13f*hash1((int)floor(sx*17)+40)) wc=mix3(make3(0.36f,0.13f,0.09f),make3(0.13f,0.22f,0.28f),hash1((int)floor(sx*17)+9)); }
    for(uniform int i=0;i<14;i++) if(P.papers>i){ uniform int cx=i%5,cy=i/5; uniform float X=-0.14f+cx*0.205f+0.03f*((i*7)%5-2)*0.5f,Y=0.80f-cy*0.24f+0.02f*((i*3)%4-1.5f),A=0.06f*((i*5)%7-3)*0.5f; float ax=qx-X,ay=q.y-Y; float bx=ax*cos(A)+ay*sin(A),by=-ax*sin(A)+ay*cos(A); if(max(abs(bx)-0.080f,abs(by)-0.100f)<0){ wc=make3(0.88f,0.86f,0.80f); float k7=floor((bx+0.066f)/0.0132f); float bxx=bx+0.066f-(k7+0.5f)*0.0132f; float hh7=0.010f+0.040f*hash2((int)k7+i*31,i*7+3); float dr=(k7>=0&&k7<10)?max(abs(bxx)-0.0036f,abs(by-0.020f)-hh7):1.f; if(dr<0) wc=make3(0.10f,0.10f,0.12f); if(i%3==1&&abs(by-0.020f-0.25f*(bx))<0.0045f&&abs(bx)<0.070f) wc=make3(0.80f,0.12f,0.07f); if(abs(by+0.066f)<0.004f&&bx>-0.066f&&bx<0.02f+0.012f*(i%4)) wc=make3(0.35f,0.35f,0.37f); } } }
  v3 day=make3(0.42f,0.50f,0.60f)*P.day; v3 col=wc*(lc*(P.lampk*tex*(1.35f*nl/(0.35f+l2)+0.09f))+sc*(tex*(0.62f*n2/(0.30f+l3)+0.018f))+make3(0.0045f,0.0070f,0.0125f)+day*0.16f);
  float ta=1.45f/rd.z; v3 pa2=ro+rd*ta; v2 ap=make2(-pa2.x,pa2.y+1.45f); { v2 g=make2(0.33f,0.98f); v2 dg=ap-g; col=col+sc*(0.20f*exp(-dot2(dg,dg)*3.4f)); } if(P.lampk>0){ v2 g=make2(0.52f,1.30f); v2 dg=ap-g; col=col+lc*(P.lampk*(0.28f*exp(-dot2(dg,dg)*5.f))); }
  bool bod=P.pres>0.5f; float d=hit1(ap,t,P,bod); float lampS=min(rod(ap,0.80f,0.74f,0.74f,1.20f,0.010f),rod(ap,0.74f,1.20f,0.56f,1.33f,0.010f)); lampS=min(lampS,max(len2(ap-make2(0.52f,1.31f))-0.090f,-(ap.y-1.285f))); d=min(d,lampS); float aa=max(fw*0.8f,0.0025f); float cov=sstep(aa,-aa,d);
  if(cov>0){ v3 sil=make3(0.0035f,0.0048f,0.0080f)+day*0.030f; float cloth=0.8f+0.4f*fbm2(ap.x*9,ap.y*14,3); v3 cl=bod&&himF(ap,t,P)<0.004f?make3(0.26f,0.28f,0.33f):make3(0.30f,0.21f,0.15f); v2 z=make2(-0.38f+0.075f+0.15f*P.hh+0.05f,1.24f); float skin=sstep(0.13f,0.10f,len2(ap-z)); 
    v2 G=make2(0.44f,0.95f)-ap; float gl2=len2(G); float il=0.022f/max(gl2,0.01f); float s2=hit1(make2(ap.x+G.x*il,ap.y+G.y*il),t,P,bod); float rim=exp(d*42.f)*sat((s2-d)*50.f); float fr=exp(d*14.f)*sat((s2-d)*40.f); sil=sil+sc*((0.95f*rim+0.24f*fr*cloth)/(0.28f+gl2*gl2*2.6f))*(cl*1.6f+0.15f);
    if(P.lampk>0){ v2 G2=make2(0.52f,1.22f)-ap; float g3=len2(G2); float il2=0.022f/max(g3,0.01f); float s3=hit1(make2(ap.x+G2.x*il2,ap.y+G2.y*il2),t,P,bod); float rm2=exp(d*42.f)*sat((s3-d)*50.f); sil=sil+lc*(P.lampk*((0.85f*rm2+0.10f*cloth*exp(d*9.f))/(0.35f+g3*g3*1.6f)))*(cl*1.5f+0.10f); }
    col=mix3(col,sil,cov); }
  if(P.ph>0.5f){ float pd=rod(ap,-0.150f,1.130f,-0.196f,1.268f,0.021f); float on=sstep(aa,-aa,pd); col=mix3(col,make3(0.012f,0.013f,0.016f),on); float eg=sstep(0.007f+aa,0.f,abs(pd+0.004f))*sstep(-0.02f,0.012f,(ap.x+0.173f)*0.95f+(ap.y-1.199f)*0.32f); col=col+make3(0.75f,0.90f,1.05f)*(eg*0.85f); }
  if(P.lampk>0){ float bb=max(len2(ap-make2(0.52f,1.285f))-0.030f,ap.y-1.30f); if(bb<0) col=lc*(5.f*P.lampk); }
  { float px=rod(ap,0.405f,0.765f,0.480f,1.045f,0.0045f)-0.001f; float on=sstep(aa,-aa,px-(0.f)); col=col+sc*(on*1.8f*(ap.x<0.47f?1.f:1.f)); } // the lit edge of the screen
  // a thin curtain, pushed aside
  { v3 pc=ro+rd*(0.16f/rd.z); float cu=pc.x+1.20f; float edge=0.17f+0.02f*sin(pc.y*3); if(cu<edge){ float fold=0.5f+0.5f*sin(pc.x*46+3.2f*sin(pc.y*0.9f+3)); col=mix3(col,make3(0.42f,0.44f,0.46f)*(lc*(P.lampk*0.30f)+sc*0.035f+day*0.5f+make3(0.006f,0.009f,0.016f))*(0.5f+0.6f*fold),0.93f); } }
  // the wet glass
  if(P.rain>0){ col=col*(1-0.10f*P.rain)+(sc*0.010f+lc*(0.012f*P.lampk)+make3(0.0035f,0.0050f,0.0085f))*P.rain; col=col+make3(0.55f,0.50f,0.55f)*(gl*0.055f)+make3(0.9f,0.45f,0.2f)*(gl*gl*0.10f); }
  return col; }
export void him_render(uniform float rgb[],const uniform Cam &c,const uniform HimP &P){ uniform float t=P.t; uniform float pa=1.f/(c.foc*0.5f*c.H);
  foreach(y=0 ... c.H,x=0 ... c.W){ v3 tot={0,0,0};
    for(uniform int s=0;s<4;s++){ v3 o=camPos(c),d=camRay(c,x+0.125f+0.25f*((s*2+1)%4)+(s>1?-0.0f:0.f),y+0.125f+0.25f*s); float tp=-o.z/d.z; v3 h=o+d*tp; float fw=tp*pa;
      float gx=h.x/CW+0.5f,gy=h.y/CH+0.5f; int ix=(int)floor(gx),iy=(int)floor(gy); float u=(gx-ix-0.5f)*CW,v=(gy-iy-0.5f)*CH; // about the window centre
      int lx=clamp(ix+6,0,12),ly=clamp(3-iy,0,6); 
      #pragma ignore warning(perf)
      int ty=LAY[ly][lx]; if(ix< -6||ix>6||iy>3||iy< -3) ty=hash2(ix,iy)<0.45f?8:7;
      bool me=ix==0&&iy==0; if(me) ty=8; float r1=hash2(ix*7+1,iy*3+2),r2=hash2(ix+55,iy+9),r3=hash2(ix-13,iy+71); float seed=r1*40;
      float lit= ty==8?0.f:0.75f+0.45f*r2; if(ty==0) lit=1.25f; v3 lc=mix3(make3(1.f,0.50f,0.17f),make3(1.f,0.68f,0.36f),r3); if(ty==0) lc=make3(1.f,0.57f,0.23f); { float dd=hash2(ix*13+5,iy*17+3); lit*=sat(P.others*1.3f-dd*0.3f)*(1-P.day); }
      const uniform float ox=1.20f,oy=0.93f; float wd=max(abs(u)-ox,abs(v)-oy); v3 col;
      // wall: board-formed concrete, sills with snow
      float n=fbm2(h.x*1.3f,h.y*1.3f,5),nf=fbm2(h.x*9.f,h.y*3.2f,4); float al=0.20f+0.12f*n+0.10f*nf; float jt=min(abs(v+CH*0.5f),abs(v-CH*0.5f)); al*=0.62f+0.38f*sstep(0.0f,0.05f+fw,jt); float jv=CW*0.5f-abs(u); al*=0.80f+0.20f*sstep(0.0f,0.03f+fw,jv);
      v3 amb=make3(0.017f,0.028f,0.052f)*(1-P.day)+make3(0.34f,0.37f,0.41f)*P.day; { float strk=fbm2(h.x*2.2f,h.y*0.22f+P.t*0.f,4); al*=mixf(1.f,0.62f+0.5f*strk,P.rain); } col=make3(1,1,1)*al*amb*(0.8f+0.5f*sstep(-0.5f,1.5f,v));
      { v3 sp={0,0,0}; for(uniform int j=-1;j<=1;j++) for(uniform int i=-1;i<=1;i++){ int jx=clamp(ix+i+6,0,12),jy=clamp(3-(iy+j),0,6); 
          #pragma ignore warning(perf)
          int tt=LAY[jy][jx]; float du=max(abs(u-i*CW)-ox,0.f),dv=max(abs(v-j*CH)-oy,0.f); float dd=du*du+dv*dv; sp=sp+make3(1.f,0.50f,0.19f)*((tt==8?0.f:0.050f)*exp(-dd*7.5f)+(tt==8?0.f:0.012f)*exp(-dd*0.9f)); } col=col+sp*(al*3.2f*P.others*(1-P.day)); }
      { float du=max(abs(h.x)-ox,0.f),dv=max(abs(h.y)-oy,0.f); float dd=du*du+dv*dv; v3 mc=make3(1.f,0.56f,0.23f)*(0.9f*P.lampk)+mix3(make3(0.30f,0.55f,1.f),make3(1.f,0.70f,0.38f),P.warm)*(0.42f*P.lap*P.pres); col=col+mc*(al*(0.17f*exp(-dd*7.f)+0.045f*exp(-dd*0.75f))*(1-0.8f*P.day)*P.on); }
      float sill=max(abs(u)-(ox+0.13f),abs(v+oy+0.075f)-0.055f); if(sill<0){ col=make3(0.30f,0.30f,0.32f)*amb*1.4f+lc*(0.05f*lit); }
      float sn=(-oy-0.02f)+0.050f*sqrt(max(0.f,1-pow(abs(u)/(ox+0.12f),6.f)))+0.022f*(vnoise2(h.x*5,iy*9.f)-0.3f); if(P.snow>0.01f&&abs(u)<ox+0.12f&&v<-oy-0.024f+(sn+oy+0.024f)*P.snow&&v>-oy-0.024f){ col=make3(0.85f,0.90f,1.0f)*(make3(0.045f,0.062f,0.10f)*(1-P.day)+make3(0.6f,0.62f,0.64f)*P.day)+lc*(0.55f*lit*sstep(-oy-0.03f,-oy+0.05f,v)); }
      float cs=CH*0.5f; float ls=0.028f*vnoise2(h.x*3.1f,iy*4.f)+0.02f; if(P.snow>0.01f&&v<-cs+ls*P.snow){ col=make3(0.85f,0.9f,1.f)*make3(0.030f,0.042f,0.070f); }
      if(wd<0){ // through the glass
        v3 ro=make3(u,v,0),rd=d; const uniform float RW=1.72f,RT=1.16f,RB=-1.45f,RD=3.3f; float tx=((rd.x>0?RW:-RW)-ro.x)/rd.x,tyy=((rd.y>0?RT:RB)-ro.y)/rd.y,tz=RD/rd.z; float tr=min(tx,min(tyy,tz)); v3 q=ro+rd*tr;
        if(me){ col=mine(ro,rd,u,v,h,fw,P); }
        else if(ty==8){ col=make3(0.0035f,0.005f,0.009f)*(1.f+0.6f*(v+oy))+make3(0.05f,0.055f,0.06f)*P.day; }
        else { v3 lamp= ty==0?make3(0.f,0.50f,1.45f):(ty==1?make3(-0.78f,0.25f,1.5f):make3(0.55f*(r2-0.5f)*2,0.72f,1.7f)); v3 L=lamp-q; float l2=dot3(L,L); v3 nr= tr==tz?make3(0,0,-1):(tr==tx?make3(rd.x>0?-1:1,0,0):make3(0,rd.y>0?-1:1,0)); float nl=max(dot3(nr,L*(1.f/sqrt(l2))),0.f);
          v3 wc=mix3(make3(0.80f,0.70f,0.56f),mix3(make3(0.52f,0.62f,0.60f),make3(0.78f,0.52f,0.40f),r1),0.55f); float tex=0.86f+0.22f*fbm2(q.x*3+q.z*2,q.y*3,3); if(tr==tyy&&rd.y<0) wc=make3(0.38f,0.22f,0.12f)*(0.8f+0.4f*fract((q.x)*3.f));
          // a picture and a shelf on the back wall
          if(tr==tz){ float fx=q.x-(r3-0.5f)*1.4f,fy=q.y-0.28f; float fr=max(abs(fx)-0.30f,abs(fy)-0.22f); if(fr<0) wc=fr>-0.025f?make3(0.08f,0.05f,0.03f):mix3(make3(0.30f,0.42f,0.46f),make3(0.72f,0.48f,0.26f),vnoise2(fx*7+r1*9,fy*9)); float sy=q.y+0.18f,sx2=q.x+(r2-0.5f)*1.6f; if(abs(sx2)<0.62f&&sy>0&&sy<0.02f) wc=make3(0.07f,0.045f,0.03f); if(abs(sx2)<0.58f&&sy>=0.02f&&sy<0.12f+0.13f*hash1((int)floor(sx2*17)+(int)(r1*90))) wc=mix3(make3(0.42f,0.14f,0.09f),make3(0.14f,0.25f,0.30f),hash1((int)floor(sx2*17)+7)); }
          col=wc*lc*(tex*lit*(1.55f*nl/(0.35f+l2)+0.14f));
          // lamp shade + bulb glow
          { float tl=lamp.z/rd.z; v3 pl=ro+rd*tl; float ex2=pl.x-lamp.x,ey2=pl.y-lamp.y; float sh=max(abs(ex2)-(0.16f-0.55f*(ey2-0.02f)),abs(ey2-0.03f)-0.075f); if(sh<0) col=lc*(2.6f*lit*(0.65f+0.5f*sstep(0.10f,-0.05f,ey2))); float gd=ex2*ex2+(ey2+0.05f)*(ey2+0.05f); col=col+lc*(lit*(0.34f*exp(-gd*7)+0.8f*exp(-gd*60))); if(abs(ex2)<0.006f&&ey2>0.1f&&ty!=1) col=col*0.3f; }
          float ta=1.45f/rd.z; v3 pa2=ro+rd*ta; v2 ap=make2(pa2.x,pa2.y+1.45f); float gg; float sd=actors(ty,ap,t+seed,gg); float aa=max(fw*0.8f,0.0025f); float cov=sstep(aa,-aa,sd);
          if(gg<aa) col=mix3(col,lc*(0.95f*lit),sstep(aa,-aa,gg));
          if(cov>0){ v3 Ld=make3(lamp.x-pa2.x,lamp.y-pa2.y,0); float ll=len3(Ld); float il=0.022f/max(ll,0.01f); float g2; float sd2=actors(ty,make2(ap.x+Ld.x*il,ap.y+Ld.y*il),t+seed,g2); float face=sat((sd2-sd)*52.f); float rim=exp(sd*58.f)*face; float cloth=0.8f+0.4f*fbm2(ap.x*9,ap.y*14,3); v3 sil=mix3(make3(0.34f,0.20f,0.15f),make3(0.16f,0.20f,0.26f),step01(ap.x+(r2-0.5f)*0.3f))*lc*(lit*0.115f*cloth)+lc*(lit*0.62f*rim/(0.45f+ll*ll))+make3(0.004f,0.005f,0.008f); col=mix3(col,sil,cov); }
          if(ty==0){ // steam off two cups
            for(uniform int k=0;k<2;k++){ uniform float cx=k==0?-0.24f:0.26f; float hy=ap.y-0.82f; if(hy>0&&hy<0.42f){ float sx3=ap.x-cx-0.035f*sin(hy*15-t*1.6f+k*2)*(0.3f+hy*2); float st=exp(-sx3*sx3*900/(1+hy*10))*sstep(0.f,0.05f,hy)*sstep(0.42f,0.12f,hy)*(0.4f+0.8f*vnoise2(sx3*30,hy*9-t*1.4f)); col=col+lc*(0.13f*st*lit); } } }
          if(ty==5){ v2 sc={0.46f,0.95f}; v2 dq=ap-sc; col=col+make3(0.30f,0.62f,1.f)*(0.20f*exp(-dot2(dq,dq)*5.f))*(1-cov*0.6f); }
          // curtains just inside the glass
          float close= ty==7?1.35f:(ty==0?0.17f:0.16f+0.26f*r2); v3 pc=ro+rd*(0.16f/rd.z); float cu=ox-abs(pc.x); float edge=close+0.03f*sin(pc.y*3+seed); if(cu<edge){ float fold=0.5f+0.5f*sin(pc.x*46+3.2f*sin(pc.y*0.9f+seed)+seed); float th=(ty==7?0.62f:0.40f)+0.30f*fold; float vg=0.62f+0.38f*sat((pc.y+1.0f)*0.7f); v3 cc=mix3(make3(1.f,0.86f,0.70f),make3(0.80f,0.46f,0.34f),r1*r1); col=mix3(col,cc*lc*(lit*0.60f*th*vg),0.93f); }
        }
        // frame bars, reveal, glass
        float bar=min(abs(abs(u)-0.0f),min(ox-abs(u),oy-abs(v))); float bw=0.026f; float bh=min(ox-abs(u),oy-abs(v)); float bb=sstep(bw+fw,bw-fw*0.5f,min(ty==0||me?10.f:abs(u),bh-0.012f)); col=mix3(col,make3(0.030f,0.028f,0.028f)+lc*(0.035f*lit),bb);
        if(P.fold>0&&(ty!=8||me)){ float dl=hash2(ix*5+2,iy*11+7); float k=sat(P.fold*2.2f-dl*1.2f)*(me||hash2(ix*3+8,iy*7+1)<0.24f?0.f:1.f); float px=-(u-0.02f)/0.62f,py=(v+0.10f)/0.62f; float bd=max(abs(px)-0.42f,abs(py+0.04f)-0.29f)-0.03f; float tb=max(abs(px+0.23f)-0.17f,abs(py-0.31f)-0.08f)-0.03f; float d2=min(bd,tb); float cv=sstep(fw/0.62f+0.012f,-fw/0.62f,d2); float ln=sstep(0.018f+fw/0.62f,0.f,abs(py-0.17f))*(bd<0?1:0); float ed=sstep(0.045f+fw/0.62f,0.f,abs(d2)); k*=0.82f+0.18f*sin(P.t*1.9f+dl*30); col=mix3(col,make3(1.f,0.63f,0.17f)*((py>0.17f||tb<bd?0.62f:0.98f)+0.55f*ed-0.35f*ln),cv*k*0.94f); col=col+make3(1.f,0.58f,0.18f)*(k*0.10f*exp(-max(d2,0.f)*5.f)); }
        float fr=0.04f+0.05f*sat(v+0.6f); col=col+make3(0.014f,0.024f,0.044f)*fr*6*(0.6f+0.8f*n); float fo=sstep(0.42f,0.0f,v+oy)*0.10f+0.05f*sstep(0.5f,0.8f,n); col=col+lc*(lit*fo*0.16f);
      } else if(wd<0.055f){ float k=1-wd/0.055f; col=make3(0.11f,0.10f,0.10f)*amb*2+lc*(lit*0.16f*k*al*5); }
      tot=tot+col; }
    put(rgb,y*c.W+x,tot*0.25f); } }
