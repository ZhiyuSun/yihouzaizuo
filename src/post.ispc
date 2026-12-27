#include "lib.isph"
// ---- bloom pyramid ----
export void down2(const uniform float s[],uniform int sw,uniform int sh,uniform float d[],uniform int dw,uniform int dh){
  for(uniform int y=0;y<dh;y++){ uniform int y0=min(2*y,sh-1),y1=min(2*y+1,sh-1),ym=max(2*y-1,0),yp=min(2*y+2,sh-1);
    foreach(x=0 ... dw){ int x0=min(2*x,sw-1),x1=min(2*x+1,sw-1),xm=max(2*x-1,0),xp=min(2*x+2,sw-1);
      for(uniform int k=0;k<3;k++){
        #pragma ignore warning(perf)
        float a=(s[(y0*sw+x0)*3+k]+s[(y0*sw+x1)*3+k]+s[(y1*sw+x0)*3+k]+s[(y1*sw+x1)*3+k])*0.125f;
        #pragma ignore warning(perf)
        float b=(s[(ym*sw+x0)*3+k]+s[(ym*sw+x1)*3+k]+s[(yp*sw+x0)*3+k]+s[(yp*sw+x1)*3+k]+s[(y0*sw+xm)*3+k]+s[(y1*sw+xm)*3+k]+s[(y0*sw+xp)*3+k]+s[(y1*sw+xp)*3+k])*0.0625f;
        #pragma ignore warning(perf)
        d[(y*dw+x)*3+k]=a+b; } } }
}
static inline v3 bil(const uniform float s[],uniform int w,uniform int h,float x,float y){
  x=clamp(x-0.5f,0.f,w-1.001f); y=clamp(y-0.5f,0.f,h-1.001f); int ix=(int)x,iy=(int)y; float fx=x-ix,fy=y-iy;
  int i=(iy*w+ix)*3; v3 r; int j=i+w*3;
  #pragma ignore warning(perf)
  r.x=(s[i]*(1-fx)+s[i+3]*fx)*(1-fy)+(s[j]*(1-fx)+s[j+3]*fx)*fy;
  #pragma ignore warning(perf)
  r.y=(s[i+1]*(1-fx)+s[i+4]*fx)*(1-fy)+(s[j+1]*(1-fx)+s[j+4]*fx)*fy;
  #pragma ignore warning(perf)
  r.z=(s[i+2]*(1-fx)+s[i+5]*fx)*(1-fy)+(s[j+2]*(1-fx)+s[j+5]*fx)*fy;
  return r;
}
// d = d*a + up(s)*b with a small tent
export void upadd(const uniform float s[],uniform int sw,uniform int sh,uniform float d[],uniform int dw,uniform int dh,uniform float a,uniform float b){
  uniform float rx=(uniform float)sw/dw, ry=(uniform float)sh/dh;
  foreach(y=0 ... dh, x=0 ... dw){ float u=(x+0.5f)*rx,v=(y+0.5f)*ry;
    v3 c=(bil(s,sw,sh,u-0.75f,v-0.75f)+bil(s,sw,sh,u+0.75f,v-0.75f)+bil(s,sw,sh,u-0.75f,v+0.75f)+bil(s,sw,sh,u+0.75f,v+0.75f))*0.25f;
    int i=(y*dw+x)*3;
    #pragma ignore warning(perf)
    v3 o=make3(d[i],d[i+1],d[i+2]); o=o*a+c*b; put(d,y*dw+x,o); }
}
export void radial(const uniform float s[],uniform float d[],uniform int w,uniform int h,uniform float cx,uniform float cy,uniform int n,uniform float len,uniform float decay){
  foreach(y=0 ... h, x=0 ... w){ float jx=hash2(x,y); float dx=(cx-x)*len/n,dy=(cy-y)*len/n; float px=x+0.5f+dx*jx,py=y+0.5f+dy*jx; v3 a=make3(0,0,0); float g=1,sw=0;
    for(uniform int i=0;i<n;i++){ a=a+bil(s,w,h,px,py)*g; sw+=g; g*=decay; px+=dx; py+=dy; }
    a=a*(1.f/sw); put(d,y*w+x,a); }
}
struct PostP { uniform float exposure,bloom,halation,streak,ca,vig,grain,sat,contrast; uniform float shR,shG,shB,hiR,hiG,hiB; uniform float fade,flashR,flashG,flashB; uniform float gox,goy; uniform float shake; };
static inline v3 aces(v3 c){
  v3 a=make3(0.59719f*c.x+0.35458f*c.y+0.04823f*c.z,0.07600f*c.x+0.90834f*c.y+0.01566f*c.z,0.02840f*c.x+0.13383f*c.y+0.83777f*c.z);
  v3 n=a*(a+0.0245786f)-0.000090537f; v3 q=a*(0.983729f*a+0.4329510f)+0.238081f; a=n/q;
  return make3(1.60475f*a.x-0.53108f*a.y-0.07367f*a.z,-0.10208f*a.x+1.10813f*a.y-0.00605f*a.z,-0.00327f*a.x-0.07276f*a.y+1.07602f*a.z);
}
static inline float srgb(float x){ x=sat(x); return x<0.0031308f?12.92f*x:1.055f*pow(x,0.4166667f)-0.055f; }
export void finish(const uniform float s[],const uniform float bl[],uniform int bw,uniform int bh,const uniform float hal[],uniform int hw,uniform int hh,const uniform float st[],uniform int sw,uniform int sh,
   const uniform float grain[],uniform int gw,uniform int gh,uniform int8 out[],uniform int w,uniform int h,const uniform PostP &p){
  uniform float ox=0.5f*w,oy=0.5f*h; uniform int gx=(uniform int)(p.gox*(gw-w-1)),gy=(uniform int)(p.goy*(gh-h-1));
  foreach(y=0 ... h, x=0 ... w){
    float u=(x+0.5f-ox)/oy,v=(y+0.5f-oy)/oy; float r2=u*u+v*v;
    float k=p.ca*r2; v3 c;
    v3 cr=bil(s,w,h,ox+u*oy*(1+k),oy+v*oy*(1+k)); v3 cb=bil(s,w,h,ox+u*oy*(1-k),oy+v*oy*(1-k));
    int i=(y*w+x)*3;
    c.x=cr.x; c.z=cb.z;
    #pragma ignore warning(perf)
    c.y=s[i+1];
    v3 b=bil(bl,bw,bh,(x+0.5f)*bw/w,(y+0.5f)*bh/h);
    c=c*(1-p.bloom)+b*p.bloom;
    v3 hl=bil(hal,hw,hh,(x+0.5f)*hw/w,(y+0.5f)*hh/h);
    c.x+=hl.x*p.halation; c.y+=hl.y*p.halation*0.22f; c.z+=hl.z*p.halation*0.04f;
    if(p.streak>0){ v3 sk=bil(st,sw,sh,(x+0.5f)*sw/w,(y+0.5f)*sh/h); c=c+sk*make3(0.45f,0.75f,1.25f)*p.streak; }
    float vg=1.f/(1.f+p.vig*r2*0.32f); vg=vg*vg; c=c*vg;
    c=c*p.exposure; c=c+make3(p.flashR,p.flashG,p.flashB);
    // saturation in linear
    float l=0.2126f*c.x+0.7152f*c.y+0.0722f*c.z; c=make3(l,l,l)*(1-p.sat)+c*p.sat; c.x=max(c.x,0.f); c.y=max(c.y,0.f); c.z=max(c.z,0.f);
    c=aces(c*1.35f);
    float r=srgb(c.x),g=srgb(c.y),bb=srgb(c.z);
    float L=0.3f*r+0.59f*g+0.11f*bb;
    // split tone
    float ws=(1-L)*(1-L), wh=L*L;
    r+=p.shR*ws*L*2+p.hiR*wh; g+=p.shG*ws*L*2+p.hiG*wh; bb+=p.shB*ws*L*2+p.hiB*wh;
    // contrast s-curve about .38
    r=mixf(r,r*r*(3-2*sat(r)),p.contrast); g=mixf(g,g*g*(3-2*sat(g)),p.contrast); bb=mixf(bb,bb*bb*(3-2*sat(bb)),p.contrast);
    #pragma ignore warning(perf)
    float gn=grain[(y+gy)*gw+x+gx];
    float ga=p.grain*(0.35f+0.65f*(1-abs(2*L-0.7f)))*sat(0.25f+L*8);
    r+=gn*ga; g+=gn*ga; bb+=gn*ga*1.05f;
    r*=p.fade; g*=p.fade; bb*=p.fade;
    float d1=hash2(x+gx*7,y+gy*13)+hash2(x+gx*3+991,y+gy*5+77)-0.5f;
    int R=(int)floor(clamp(r*255+d1,0.f,255.f)),G=(int)floor(clamp(g*255+d1,0.f,255.f)),B=(int)floor(clamp(bb*255+d1,0.f,255.f));
    #pragma ignore warning(perf)
    out[i]=(int8)R; 
    #pragma ignore warning(perf)
    out[i+1]=(int8)G; 
    #pragma ignore warning(perf)
    out[i+2]=(int8)B;
  }
}
export void clearf(uniform float b[],uniform int n,uniform float v){ foreach(i=0 ... n) b[i]=v; }
export void mixbuf(uniform float a[],const uniform float b[],uniform int n,uniform float wa,uniform float wb){ foreach(i=0 ... n) a[i]=a[i]*wa+b[i]*wb; }
export void upsample_add(const uniform float s[],uniform int sw,uniform int sh,uniform float d[],uniform int dw,uniform int dh,uniform float g){
  uniform float rx=(uniform float)sw/dw, ry=(uniform float)sh/dh;
  foreach(y=0 ... dh, x=0 ... dw){ v3 c=bil(s,sw,sh,(x+0.5f)*rx,(y+0.5f)*ry); addp(d,y*dw+x,c*g); }
}
