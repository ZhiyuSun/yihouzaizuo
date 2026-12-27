#pragma once
#include "core.h"
#include <functional>
// A song, wherever it goes: a row of small upright bars, like the ones in the chat, following a path
const vector<float>& humBars(); vector<float> songBars(uint32_t seed,int n,float rough);
struct Song{ std::function<V(float)> p; const vector<float>*b; float amp=0.3f,ds=0.12f,wid=0.02f; V col; int off=0; float beat=0; bool dep=false; float foc=0,ap=0; float fog=0; bool perp=false; };
void song_draw(Frame&f,const ispc::Cam&c,const Song&S,float s0,float s1,float gain);
static inline std::function<V(float)> through(vector<V> P){ // arc-length-ish Catmull-Rom
  vector<float> L(1,0); vector<V> Q; int n=P.size(); auto at=[P,n](float u){ int i=min(n-2,max(0,(int)u)); float f=u-i; V a=P[max(0,i-1)],b=P[i],c=P[i+1],d=P[min(n-1,i+2)]; return b+((c-a)*f+(a*2-b*5+c*4-d)*(f*f)+((b-c)*3+d-a)*(f*f*f))*0.5f; }; for(int i=0;i<=(n-1)*24;i++){ V q=at(i/24.f); if(i)L.push_back(L.back()+len(q-Q.back())); Q.push_back(q); }
  return [L,Q](float s){ int a=0,b=L.size()-1; if(s<=0)return Q[0]+(Q[0]-Q[1])*(1/max(1e-5f,L[1]))*(-s)*-1.f; if(s>=L[b])return Q[b]+(Q[b]-Q[b-1])*((s-L[b])/max(1e-5f,L[b]-L[b-1])); while(b-a>1){ int m=(a+b)/2; if(L[m]<=s)a=m; else b=m; } float f=(s-L[a])/max(1e-6f,L[b]-L[a]); return mix(Q[a],Q[b],f); }; }
static const V PAL[8]={V(1.0f,.62f,.26f),V(1.0f,.42f,.30f),V(1.0f,.80f,.42f),V(.42f,.86f,.80f),V(.95f,.50f,.62f),V(.70f,.62f,1.0f),V(.62f,.90f,.50f),V(1.0f,.70f,.50f)};
