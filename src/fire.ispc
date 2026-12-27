#include "lib.isph"
struct FireP { uniform float t,fire,sky,lx,ly,lz,up; };
static inline float figure(v3 p,uniform float ang,uniform float R,uniform float s,uniform float lean,uniform int kind,uniform float t){
  uniform float ca=cos(ang),sa=sin(ang);
  v3 q=make3(p.x-R*sa,p.y,p.z-R*ca); // face the fire: local +z -> toward origin
  v3 l=make3(q.x*ca-q.z*sa,q.y,-(q.x*sa+q.z*ca)); l=l*(1.f/s);
  uniform float br=0.012f*sin(t*1.3f+ang*7);
  v3 hipa={0,0.17f,-0.05f}, neck={lean*0.6f,0.80f+br,0.02f};
  float fa=atan2(l.x,l.z+0.02f); float fold=0.012f*sin(fa*11.f+ang*9+l.y*3)*sstep(0.75f,0.25f,l.y);
  float d=sdCone(l,hipa,neck,0.255f,0.085f)+fold;                                  // cloak
  d=smin(d,sdEll(l-make3(0,0.105f,0.17f),make3(0.40f,0.115f,0.27f)),0.13f);          // crossed legs
  d=smin(d,sdEll(l-make3(lean*0.5f,0.665f+br,-0.005f),make3(0.225f,0.085f,0.115f)),0.10f); // shoulders
  v3 ea={0.235f,0.45f,0.12f},eb={0.10f,0.30f,0.33f},ec={-0.235f,0.45f,0.12f},ed={-0.10f,0.30f,0.33f},sa1={0.2f,0.66f,0.0f},sb1={-0.2f,0.66f,0.0f};
  d=smin(d,min(sdCap(l,ea,eb,0.052f),sdCap(l,ec,ed,0.052f)),0.07f); d=smin(d,min(sdCap(l,sa1,ea,0.06f),sdCap(l,sb1,ec,0.06f)),0.06f);
  uniform float nod=0.02f*sin(t*0.9f+ang*3);
  v3 hd={lean*0.95f,0.985f+br,0.065f+nod}; float h=sdEll(l-hd,make3(0.083f,0.112f,0.097f));
  uniform float hs=0.5f+0.5f*sin(ang*37.7f+2.f);
  if(hs<0.45f) h=smin(h,sdEll(l-hd-make3(0,0.012f,-0.035f),make3(0.107f,0.135f,0.105f)),0.03f);       // hood / long hair
  else if(hs<0.75f) h=smin(h,len3(l-hd-make3(0,0.105f,-0.055f))-0.045f,0.02f);                       // topknot
  else h=smin(h,sdEll(l-hd-make3(0,0.03f,-0.02f),make3(0.098f,0.105f,0.10f)),0.02f);
  d=smin(d,h,0.045f);
  if(kind==1){ // storyteller, one arm raised
    uniform float a=0.5f+0.5f*sin(t*1.1f); v3 sh={0.2f,0.68f,0.02f},el={0.42f,0.62f+0.10f*a,0.20f},ha={0.50f+0.05f*a,0.88f+0.16f*a,0.36f};
    d=smin(d,sdCap(l,sh,el,0.055f),0.06f); d=smin(d,sdCap(l,el,ha,0.038f),0.03f);
  }
  return d*s;
}
static inline float group(v3 p,uniform float t){
  float d=figure(p,0.52f,2.15f,1.0f,-0.06f,0,t);
  d=min(d,figure(p,-0.62f,2.2f,1.04f,0.05f,0,t));
  d=min(d,figure(p,-0.90f,2.12f,0.66f,0.16f,0,t));
  d=min(d,figure(p,1.45f,2.0f,1.0f,0.04f,0,t));
  d=min(d,figure(p,-1.75f,2.0f,1.0f,-0.05f,0,t));
  d=min(d,figure(p,2.45f,2.1f,1.05f,0.0f,1,t));
  d=min(d,figure(p,-2.75f,2.2f,0.97f,0.04f,0,t));
  d=min(d,figure(p,3.32f,2.25f,0.70f,0.10f,0,t));
  return d;
}
static inline float logs(v3 p){
  v3 a={-0.34f,0.05f,-0.16f},b={0.30f,0.20f,0.12f},c={0.33f,0.05f,-0.20f},d={-0.26f,0.22f,0.10f},e={0.02f,0.05f,0.40f},f={0.02f,0.25f,-0.12f};
  return min(sdCap(p,a,b,0.055f),min(sdCap(p,c,d,0.05f),sdCap(p,e,f,0.05f)));
}
static inline float mapS(v3 p,uniform float t){ return min(group(p,t),logs(p)); }
export void sky_only(uniform float rgb[],const uniform Cam &c,uniform float t,uniform float amt,uniform float sharp){
  foreach(y=0 ... c.H,x=0 ... c.W){ v3 d=camRay(c,x+0.5f,y+0.5f); v3 s=sky(d,t,amt,sharp); put(rgb,y*c.W+x,s); }
}
export void fire_render(uniform float rgb[],uniform float dep[],const uniform Cam &c,const uniform FireP &P,uniform int y0,uniform int y1){
  uniform float t=P.t; v3 Lp=make3(P.lx,P.ly,P.lz); v3 fcol={1.0f,0.42f,0.12f};
  foreach(y=y0 ... y1,x=0 ... c.W){
    v3 tot=make3(0,0,0); float dd=1e9f;
    for(uniform int s=0;s<2;s++){
      v3 d=camRay(c,x+(s==0?0.25f:0.75f),y+(s==0?0.7f:0.3f)); v3 o=camPos(c); v3 col; float T=1e9f;
      // background: sky + ridges
      float e=asin(clamp(d.y,-1.f,1.f)), az=atan2(d.x,-d.z);
      if(d.y>-0.02f){ col=sky(d,t,P.sky,900.f);
        float px=1.2f/(c.foc*0.5f*c.H);
        float r1=0.055f+0.17f*ridge(az,2.1f,3.1f), r2=0.022f+0.115f*ridge(az,3.3f,9.4f), r3=-0.004f+0.07f*ridge(az,5.2f,21.f);
        float sn=fbm2(az*60,e*90,4);
        col=mix3(col,make3(0.0075f,0.0125f,0.020f)*(P.sky*(0.75f+0.7f*sstep(0.45f,0.7f,sn)*sstep(r1-0.09f,r1,e))),sstep(r1+px,r1-px,e));
        col=mix3(col,make3(0.0040f,0.0070f,0.0115f)*P.sky,sstep(r2+px,r2-px,e));
        col=mix3(col,make3(0.0016f,0.0028f,0.0046f)*P.sky,sstep(r3+px,r3-px,e)); }
      else col=make3(0,0,0);
      // ground
      if(d.y<-0.0005f){ float tg=-o.y/d.y; v3 p=o+d*tg; T=tg;
        float lod=sat(1.f-tg*0.012f);
        float n1=fbm2(p.x*1.1f+p.z*0.9f,p.z*1.1f-p.x*0.9f,5),n2=fbm2(p.x*9.f+p.z*7.f,p.z*9.f-p.x*7.f,5);
        v3 alb=mix3(make3(0.17f,0.12f,0.075f),make3(0.10f,0.095f,0.05f),sstep(0.35f,0.65f,n1))*(0.45f+1.1f*n2*lod+0.5f*(1-lod));
        float r=sqrt(p.x*p.x+p.z*p.z);
        v3 L=Lp-p; float ld=len3(L); L=L*(1.f/ld);
        float qx=p.x*5.1f+p.z*3.3f,qz=-p.x*3.3f+p.z*5.1f; float b0=fbm2(qx,qz,5); float bump=(fbm2(qx+0.16f,qz,5)-b0)*4.2f*lod; float bz=(fbm2(qx,qz+0.16f,5)-b0)*4.2f*lod;
        v3 N=norm3(make3(-bump,1,-bz)); float nl=max(dot3(N,L),0.f);
        float sh=1; if(r<16 && P.fire>0.01f){ float st=0.12f; for(uniform int i=0;i<26;i++){ v3 q=p+L*st; if(q.y>1.35f||st>ld-0.35f) break; float h=group(q,t); sh=min(sh,7.f*h/st); st+=clamp(h,0.05f,0.5f); if(sh<0.02f) break; } sh=sat(sh); sh=sh*sh*(3-2*sh); }
        float att=1.f/(0.35f+ld*ld);
        col=alb*fcol*(P.fire*30.f*nl*att*sh);
        col=col+alb*make3(0.012f,0.020f,0.034f)*P.sky*(0.9f+0.5f*n2);
        col=col+make3(1.f,0.22f,0.04f)*(P.fire*1.8f*exp(-r*r*14)*sstep(0.35f,0.7f,n2));
        float hz=1-exp(-tg*0.012f); col=mix3(col,make3(0.004f,0.0066f,0.0105f)*P.sky,hz);
      }
      // figures: bounding slab
      { float tb=-(o.x*d.x+o.z*d.z)/max(1e-6f,d.x*d.x+d.z*d.z); float cx=o.x+d.x*tb,cz=o.z+d.z*tb; float dm=cx*cx+cz*cz; const uniform float RR=2.85f*2.85f;
        if(dm<RR){ float hh=sqrt((RR-dm)/(d.x*d.x+d.z*d.z)); float ta=max(tb-hh,0.05f),te=min(tb+hh,T); bool hit=false; float tt=ta;
          if(o.y+d.y*tt<1.6f || d.y<0) for(uniform int i=0;i<72;i++){ v3 p=o+d*tt; float h=mapS(p,t); if(h<0.0012f*tt){hit=true;break;} tt+=h*0.9f; if(tt>te) break; }
          if(hit){ v3 p=o+d*tt; T=tt; const uniform float ee=0.004f; float h0=mapS(p,t);
            v3 N=norm3(make3(mapS(p+make3(ee,0,0),t)-h0,mapS(p+make3(0,ee,0),t)-h0,mapS(p+make3(0,0,ee),t)-h0));
            float lg=logs(p);
            v3 L=Lp-p; float ld=len3(L); L=L*(1.f/ld);
            float cl=vnoise3(p*42.f)*0.5f+fbm3(p*7.f,3); 
            if(lg<0.01f){ float em=fbm3(p*make3(16,16,16)+make3(0,-t*0.6f,0),4); col=make3(0.02f,0.014f,0.01f)+make3(1.f,0.20f,0.03f)*(P.fire*9.f*pow(max(em-0.32f,0.f)*2.2f,2.f)); }
            else { float nl=max(dot3(N,L)*0.85f+0.15f,0.f); int id=(int)floor((atan2(p.x,p.z)+PI)*2.f); float hu=hash1(id+5);
              v3 alb=mix3(make3(0.054f,0.031f,0.021f),make3(0.030f,0.038f,0.060f),sstep(0.3f,0.7f,hu))*(0.35f+0.9f*cl)*(0.94f+0.10f*sin(p.y*70.f+3*sin(p.x*5+p.z*7))); { float rr=len2(make2(p.x,p.z)); float ow=(N.x*p.x+N.z*p.z)/max(rr,0.01f); if(p.y>0.765f&&p.y<0.845f) alb=make3(0.15f,0.052f,0.026f)*(0.6f+0.6f*cl); else if(p.y>=0.845f) alb=mix3(make3(0.34f,0.19f,0.12f),make3(0.030f,0.022f,0.018f),sstep(-0.42f,-0.15f,ow+0.7f*max(N.y-0.35f,0.f))); }
              col=alb*fcol*(P.fire*30.f*nl/(0.35f+ld*ld));
              float fr=pow(1-max(-dot3(N,d),0.f),3.f); float back=max(dot3(d,L),0.f);
              col=col+fcol*(P.fire*2.6f*fr*back*back/(0.4f+ld*ld));
              col=col+(alb*0.5f+make3(0.02f,0.02f,0.02f))*make3(0.012f,0.020f,0.036f)*(P.sky*(0.4f+0.6f*N.y)*2.0f+P.sky*fr*2.5f); }
          } } }
      // flames
      { v3 fc={0,0.78f,0}; float tb=dot3(fc-o,d); v3 q=o+d*tb-fc; float dm=dot3(q,q); const uniform float RF=1.05f; 
        if(dm<RF*RF && P.fire>0.004f){ float hh=sqrt(RF*RF-dm); float ta=tb-hh,te=min(tb+hh,T); float dt=2*RF/40.f; ta+=dt*hash3(x,y,s*7+(uniform int)(t*30)); v3 acc=make3(0,0,0);
          for(;ta<te;ta+=dt){ v3 p=o+d*ta; if(p.y<0.02f) continue; float h=p.y/(0.35f+1.15f*P.up); if(h>1.25f) continue;
            float sw=0.13f*sin(t*2.1f+p.y*3.1f)*h+0.06f*sin(t*4.7f+p.y*6)*h; float px=p.x-sw,pz=p.z-0.08f*sin(t*2.9f+p.y*4)*h;
            float r=sqrt(px*px+pz*pz); 
            float n=fbm3(make3(px*4.2f,p.y*2.1f-t*2.9f,pz*4.2f),4); float n2=vnoise3(make3(px*10,p.y*4.6f-t*5.2f,pz*10));
            float R=0.33f*pow(max(1.f-h*0.86f,0.f),0.7f)*(0.55f+0.45f*sstep(0.f,0.12f,p.y));
            float dn=1-r/max(R,0.01f)+(n-0.5f)*(1.2f+2.6f*h)+(n2-0.5f)*(0.35f+0.7f*h)-0.35f*h; 
            float den=sstep(0.02f,0.55f,dn); if(den<=0) continue;
            float tp=sat(den*(1.15f-0.72f*h)); 
            v3 e=mix3(make3(1.6f,0.16f,0.012f),mix3(make3(3.2f,0.92f,0.13f),make3(4.6f,2.55f,0.85f),sstep(0.55f,1.0f,tp)),sstep(0.12f,0.62f,tp));
            acc=acc+e*(den*dt*5.2f);
          }
          col=col+acc*(0.25f+0.75f*P.fire)*sat(P.fire*3); } }
      // in-scatter halo around the fire (point light in thin smoke)
      { v3 Lq=make3(0,0.55f,0)-o; float b=dot3(Lq,d); float D=sqrt(max(dot3(Lq,Lq)-b*b,0.004f)); float te=min(T,60.f); float I=(atan((te-b)/D)-atan(-b/D))/D; 
        col=col+fcol*(P.fire*0.022f*I)*(0.7f+0.6f*vnoise3(make3(d.x*9,d.y*9-t*0.5f,t*0.3f))); }
      tot=tot+col; if(s==0) dd=T;
    }
    put(rgb,y*c.W+x,tot*0.5f); dep[y*c.W+x]=dd;
  }
}
