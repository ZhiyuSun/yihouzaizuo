#include "core.h"
#include "keys_ispc.h"
// Keys, all one shape, pressing themselves
void sceneKeys(Frame&f,float t){ float u=t/13.33f; float e=ease((t-1)/12.f); V P(mixf(-1.2f,1.0f,u),mixf(1.18f,4.6f,powf(e,1.4f)),mixf(0,9.5f,u)); float pit=mixf(-0.40f,-0.30f,e); V d(0.10f*sinf(t*0.21f)+mixf(0.22f,0,e),sinf(pit),cosf(pit)); ispc::Cam c=lookat(P,P+d,mixf(1.95f,1.5f,e),f.W,f.H,mixf(-0.05f,0.0f,e)); ispc::KeyP p; memset(&p,0,sizeof p); p.t=t+4; p.rnd=mixf(0.10f,0.75f,ss(0,7,t)); p.wav=ss(6.4f,9.0f,t); p.all=0.8f*ss(10.2f,12.4f,t); p.ap=mixf(0.030f,0.024f,e); p.fd=mixf(3.0f,8.5f,e); p.spp=f.W>1300?12:4; p.glow=1.15f; p.seed=t*30; ispc::keys_render(f.rgb.p(),c,p);
  Look&L=f.look; L.exposure=2.0f; L.bloom=0.15f; L.halation=0.10f; L.streak=0.08f; L.vig=1.1f; L.ca=0.0009f; L.sh=V(-0.03f,0.0f,0.05f); L.hi=V(0.03f,0.01f,-0.03f); L.contrast=0.30f; float w=ss(11.9f,13.2f,t); L.fade=1-ss(13.0f,13.3f,t); L.flash=V(1.0f,0.76f,0.44f)*(w*w*0.10f); }
