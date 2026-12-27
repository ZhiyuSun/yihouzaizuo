#include "core.h"
#include "post_ispc.h"
#include <chrono>
static double now(){return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count();}
static const float BAR=10.f/3.f; // 72 bpm, 4/4
struct Shot{ const char*n; float a,b; void(*fn)(Frame&,float); float xin; }; // [a,b) in seconds; xin = dissolve from the previous shot, centred on a
// the city shot runs in slow motion after its opening, so the words over it can be read
static void city2(Frame&f,float t){ float w=t<1.0f?t:1.0f+(t-1.0f)*0.36f+0.64f*0.9f*(1-expf(-(t-1.0f)/0.9f)); { extern float gHis; float on=ss(5.9f,6.6f,t); float off=t<10.9f?1.f:(t<11.25f?(sinf(t*70)>0.1f?0.9f:0.15f):0.f); gHis=on*off; } sceneCity(f,w); }
static void fire3(Frame&f,float t){ sceneFire(f,1.25f+t*1.2f); }
static void black(Frame&f,float){ f.look.exposure=1; f.look.grain=0.010f; }
#define BB(x) ((x)*BAR)
void sceneCold(Frame&,float); void sceneAsk1(Frame&,float); void sceneRoom(Frame&,float); void sceneCV(Frame&,float); void sceneKeys(Frame&,float); void sceneAsk2(Frame&,float); void sceneLapse(Frame&,float);
void sceneLog(Frame&,float); void sceneLike(Frame&,float); void sceneEnd(Frame&,float); void sceneHundred(Frame&,float); void sceneOut(Frame&,float); void sceneCanyon(Frame&,float); void sceneAbove(Frame&,float); void sceneMe(Frame&,float);
static Shot S[]={ {"cold",0,BB(3),sceneCold,0},{"fire",BB(3),BB(6),fire3,1.2f},{"glyph",BB(6),BB(10),sceneGlyph,1.4f},{"city",BB(10),BB(14),city2,0},{"sphere",BB(14),BB(18),sceneSphere,1.4f},{"black",BB(18),BB(19),black,0},{"ask1",BB(19),BB(22),sceneAsk1,0},{"room",BB(22),BB(26),sceneRoom,0},{"cv",BB(26),BB(30),sceneCV,0},{"keys",BB(30),BB(34),sceneKeys,0},{"ask2",BB(34),BB(36),sceneAsk2,0},
 {"log",BB(36),BB(43),sceneLog,0},{"hundred",BB(43),BB(47),sceneHundred,0},{"lapse",BB(47),BB(50),sceneLapse,0},{"out",BB(50),BB(53),sceneOut,0},{"canyon",BB(53),BB(55),sceneCanyon,0},{"above",BB(55),BB(58),sceneAbove,0},{"like",BB(58),BB(62),sceneLike,0},{"me",BB(62),BB(65),sceneMe,0},{"end",BB(65),BB(71),sceneEnd,0} };
static const int NS=20;
static vector<float> grain; static const int GW=2400,GH=1500;
static void initGrain(){ grain.resize(GW*GH); Rng r(99); vector<float> a(GW*GH); for(auto&x:a)x=r.n(); for(int y=0;y<GH;y++)for(int x=0;x<GW;x++){ int x1=(x+1)%GW,y1=(y+1)%GH,x0=(x+GW-1)%GW,y0=(y+GH-1)%GH; grain[y*GW+x]=(a[y*GW+x]*1.0f+0.22f*(a[y*GW+x0]+a[y*GW+x1]+a[y0*GW+x]+a[y1*GW+x]))*0.92f; } }
static Buf lv[9],stk,rad,rad2;
static void post(Frame&f,uint8_t*out,int fi){ int W=f.W,H=f.H; Look&L=f.look; float sc=H/1080.f;
  if(L.rays>0){ int w=W/4,h=H/4; rad.init(w,h); rad2.init(w,h); static Buf half; half.init(W/2,H/2); ispc::down2(f.rgb.p(),W,H,half.p(),W/2,H/2); ispc::down2(half.p(),W/2,H/2,rad.p(),w,h); for(auto&x:rad.d)x=min(x,24.f); ispc::radial(rad.p(),rad2.p(),w,h,L.rx/4,L.ry/4,40,0.72f,0.965f); ispc::radial(rad2.p(),rad.p(),w,h,L.rx/4,L.ry/4,10,0.10f,1.f); ispc::upsample_add(rad.p(),w,h,f.rgb.p(),W,H,L.rays); }
  int n=7; int w=W,h=H; const float*src=f.rgb.p(); for(int i=0;i<n;i++){ int dw=max(1,w/2),dh=max(1,h/2); lv[i].init(dw,dh); ispc::down2(src,w,h,lv[i].p(),dw,dh); if(i==0)for(auto&x:lv[0].d)x=min(x,60.f); src=lv[i].p(); w=dw;h=dh; }
  static Buf hal; hal=lv[1]; ispc::upadd(lv[2].p(),lv[2].w,lv[2].h,hal.p(),hal.w,hal.h,0.35f,0.65f); 
  // streak from level 2
  if(L.streak>0){ Buf&b=lv[2]; stk.init(b.w,b.h); for(int y=0;y<b.h;y++){ for(int k=0;k<3;k++){ float a=0; float kk=0.982f; for(int x=0;x<b.w;x++){ float v=max(0.f,b.d[(y*b.w+x)*3+k]-1.2f); v=min(v,14.f); a=a*kk+v*(1-kk); stk.d[(y*b.w+x)*3+k]=a; } a=0; for(int x=b.w-1;x>=0;x--){ float v=max(0.f,b.d[(y*b.w+x)*3+k]-1.2f); v=min(v,14.f); a=a*kk+v*(1-kk); stk.d[(y*b.w+x)*3+k]+=a; } } } } else stk.init(2,2);
  for(int i=n-1;i>0;i--) ispc::upadd(lv[i].p(),lv[i].w,lv[i].h,lv[i-1].p(),lv[i-1].w,lv[i-1].h,0.46f,0.54f);
  ispc::PostP p; p.exposure=L.exposure;p.bloom=L.bloom;p.halation=L.halation;p.streak=L.streak;p.ca=L.ca;p.vig=L.vig;p.grain=L.grain;p.sat=L.sat;p.contrast=L.contrast;p.shR=L.sh.x;p.shG=L.sh.y;p.shB=L.sh.z;p.hiR=L.hi.x;p.hiG=L.hi.y;p.hiB=L.hi.z;p.fade=L.fade;p.flashR=L.flash.x;p.flashG=L.flash.y;p.flashB=L.flash.z; p.gox=h1(fi*2+1);p.goy=h1(fi*2+2);p.shake=0;
  ispc::finish(f.rgb.p(),lv[0].p(),lv[0].w,lv[0].h,hal.p(),hal.w,hal.h,stk.p(),stk.w,stk.h,grain.data(),GW,GH,(int8_t*)out,W,H,p);
}
static Look mixL(const Look&a,const Look&b,float w){ Look r=a; auto m=[&](float x,float y){return mixf(x,y,w);}; r.exposure=1; r.bloom=m(a.bloom,b.bloom); r.halation=m(a.halation,b.halation); r.streak=m(a.streak,b.streak); r.ca=m(a.ca,b.ca); r.vig=m(a.vig,b.vig); r.grain=m(a.grain,b.grain); r.sat=m(a.sat,b.sat); r.contrast=m(a.contrast,b.contrast); r.sh=mix(a.sh,b.sh,w); r.hi=mix(a.hi,b.hi,w); r.fade=m(a.fade,b.fade); r.flash=mix(a.flash,b.flash,w); r.rays=0; return r; }
static void applyRays(Frame&f){ Look&L=f.look; if(L.rays<=0)return; int W=f.W,H=f.H,w=W/4,h=H/4; static Buf half; rad.init(w,h); rad2.init(w,h); half.init(W/2,H/2); ispc::down2(f.rgb.p(),W,H,half.p(),W/2,H/2); ispc::down2(half.p(),W/2,H/2,rad.p(),w,h); for(auto&x:rad.d)x=min(x,24.f); ispc::radial(rad.p(),rad2.p(),w,h,L.rx/4,L.ry/4,40,0.72f,0.965f); ispc::radial(rad2.p(),rad.p(),w,h,L.rx/4,L.ry/4,10,0.10f,1.f); ispc::upsample_add(rad.p(),w,h,f.rgb.p(),W,H,L.rays); L.rays=0; }
static void draw(Frame&f,int fi){ float t=fi/30.f; int i=0; while(i<NS-1&&t>=S[i+1].a)i++; int j=-1; float w=0;
  if(i<NS-1&&S[i+1].xin>0&&t>S[i+1].a-S[i+1].xin*0.5f){ j=i+1; w=(t-(S[j].a-S[j].xin*0.5f))/S[j].xin; } else if(S[i].xin>0&&t<S[i].a+S[i].xin*0.5f){ j=i; i=i-1; w=(t-(S[j].a-S[j].xin*0.5f))/S[j].xin; }
  auto run=[&](Frame&g,int k){ g.look=Look(); g.rgb.init(g.W,g.H); g.rgb.clear(); g.dep.assign((size_t)g.W*g.H,1e9f); S[k].fn(g,t-S[k].a); };
  if(j<0){ run(f,i); return; } static Frame g; g.W=f.W;g.H=f.H; run(f,i); run(g,j); w=ss(0,1,w); applyRays(f); applyRays(g); ispc::mixbuf(f.rgb.p(),g.rgb.p(),f.W*f.H*3,f.look.exposure*(1-w),g.look.exposure*w); f.look=mixL(f.look,g.look,w); }
int main(int ac,char**av){ // film W H f0 f1 step [out.raw|-]   or  film W H list f,f,f outprefix
  int W=atoi(av[1]),H=atoi(av[2]); initGrain(); Frame f; f.W=W;f.H=H; vector<uint8_t> out((size_t)W*H*3);
  if(!strcmp(av[3],"list")){ char*p=strtok(av[4],","); while(p){ float t=atof(p); int fi=(int)lroundf(t*30); double a=now(); draw(f,fi); double b=now(); post(f,out.data(),fi); double c=now(); fprintf(stderr,"t=%.2f draw %.2fs post %.2fs\n",t,b-a,c-b); char fn[256]; snprintf(fn,256,"%s_%06.2f.ppm",av[5],t); FILE*o=fopen(fn,"wb"); fprintf(o,"P6\n%d %d\n255\n",W,H); fwrite(out.data(),1,out.size(),o); fclose(o); p=strtok(nullptr,","); } return 0; }
  int a=atoi(av[3]),b=atoi(av[4]),st=atoi(av[5]); for(int i=a;i<b;i+=st){ draw(f,i); post(f,out.data(),i); fwrite(out.data(),1,out.size(),stdout); } return 0; }
