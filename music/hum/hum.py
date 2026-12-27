# a man humming into his phone at night: a synthetic voice's timbre (Kokoro) carried by WORLD onto the film's own theme, imperfect on purpose
# hum.py [speaker] [semitones up] [seed] [tag]: no tag writes the lead (clean, phone, hum.bin), a tag writes one voice of the crowd
# the .flac files next to this script are the takes used in the film; a new run gives a new take
import sherpa_onnx,numpy as np,soundfile as sf,pyworld as pw,librosa,struct,sys
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d as g1
import os; D=os.environ.get('KOKORO','../../models/kokoro-multi-lang-v1_1').rstrip('/')+'/'; SID=int(sys.argv[1]) if len(sys.argv)>1 else 88; UP=int(sys.argv[2]) if len(sys.argv)>2 else 0; SEED=int(sys.argv[3]) if len(sys.argv)>3 else 4; TAG=sys.argv[4] if len(sys.argv)>4 else ''
t=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=D+'model.onnx',voices=D+'voices.bin',tokens=D+'tokens.txt',data_dir=D+'espeak-ng-data',dict_dir=D+'dict',lexicon=D+'lexicon-us-en.txt,'+D+'lexicon-zh.txt'),num_threads=2)))
a=t.generate('嗯，嗯，嗯。',sid=SID,speed=.55); y=np.array(a.samples,np.float64); sr=a.sample_rate
f0,tt=pw.harvest(y,sr,f0_floor=60,f0_ceil=400); f0=pw.stonemask(y,f0,tt,sr); sp=pw.cheaptrick(y,f0,tt,sr); ap=pw.d4c(y,f0,tt,sr); fr=np.linspace(0,sr/2,sp.shape[1])
en=sp.sum(1); v=(f0>0)&(en>np.percentile(en[f0>0],35)); idx=np.where(v)[0]
hi=(sp[:,(fr>700)&(fr<3500)].sum(1)/sp[:,(fr>80)&(fr<500)].sum(1)); order=idx[np.argsort(hi[idx])]; nas=np.sort(order[:max(12,len(order)//3)]); vow=np.sort(order[-max(12,len(order)//4):])
print('sid',SID,'nasal frames',len(nas),'open frames',len(vow),'tilt',round(float(np.median(hi[nas])),4),round(float(np.median(hi[vow])),4))
norm=lambda S:S/S.sum(1,keepdims=True); LN=np.log(norm(sp[nas])+1e-16); LV=np.log(norm(sp[vow])+1e-16); AN=ap[nas]; AV=ap[vow]
LN=g1(LN,1.5,axis=0); 
BT=60/72; NOTE={'A2':45,'C#3':49,'D3':50,'E3':52,'F#3':54,'G3':55,'A3':57,'B3':59}
TH=[(0,1,'A2'),(1,1,'D3'),(2,2,'F#3'),(4,1.5,'E3'),(5.5,.5,'F#3'),(6,1,'E3'),(7,1,'C#3'),(8,1,'D3'),(9,1,'F#3'),(10,2,'B3'),(12,1.5,'A3'),(13.5,.5,'G3'),(14,1,'F#3'),(15,1,'E3'),(16,2.1,'F#3')]
r=np.random.default_rng(SEED); LATE=0 if not TAG else r.normal(0,.03); FP=.005; L=int(15.6/FP); F=np.zeros(L); A=np.zeros(L); W=np.zeros(L); ons=[]
DET=r.normal(0,.07); off={0:.03,2:.02,3:.05,7:.06,10:.05,14:.03}
for i,(q,d,n) in enumerate(TH):
    s=max(0,q*BT+off.get(i,0)+LATE+r.normal(0,.012 if not TAG else .02)); e=(q+d)*BT-(.17 if i in(6,10) else -.012 if i<14 else -.1); ons.append((s,e)); a0,b0=int(s/FP),min(L,int(e/FP)); x=np.arange(b0-a0)*FP; T_=e-s
    cents=-55*np.exp(-x/.055)*(1 if i in(0,2,7,9,14) else .45)+{9:-14,3:6,6:-8,0:-10}.get(i,0)+9*np.sin(2*np.pi*.9*x+i)+ (18*np.sin(2*np.pi*5.1*x)*np.clip((x-.45)/.5,0,1) if d>=1.5 else 0) - (35*np.clip((x-(T_-.18))/.18,0,1) if i in(2,6,10,14) else 0)
    F[a0:b0]=440*2**((NOTE[n]+UP-69+cents/100+(0 if not TAG else DET))/12); lo_=0. if i in(0,7,11) else .34; hi_=0. if i in(6,10,14) else .34; g=(lo_+(1-lo_)*np.minimum(1,x/.075)**.9)*(hi_+(1-hi_)*np.minimum(1,(T_-x)/(.10 if hi_ else .16))**.8)*(1-.28*x/max(T_,.1))*(1+.05*np.sin(2*np.pi*2.3*x+i)); A[a0:b0]=np.maximum(A[a0:b0],0)*0+g*10**({9:1.5,2:.8,0:-2.5,5:-3,11:-2.5,14:-1.5}.get(i,-.8)/20); W[a0:b0]=.42*np.exp(-((x-.10)/.09)**2)+.10
# glide between notes that touch
I=np.where(F>0)[0]; lf=np.interp(np.arange(L),I,np.log2(F[I])); lf=g1(lf,.022/FP); lf+=g1(r.normal(0,1,L),5)*.0022+g1(r.normal(0,1,L),60)*.010; A=np.maximum(g1(A,2),1e-5); W=g1(W,3); vo=A>.02; f_=np.where(vo,2**lf,0)
k=np.abs((np.arange(L)*.35+3*g1(r.normal(0,1,L),40)*4)); pin=lambda n:np.abs((k+n)%(2*n-2)-(n-1)).astype(int).clip(0,n-1); S=np.exp(LN[pin(len(LN))]*(1-W[:,None])+LV[pin(len(LV))]*W[:,None]); Q=AN[pin(len(AN))]*(1-W[:,None])+AV[pin(len(AV))]*W[:,None]; Q=np.clip(Q*.9+.02,1e-4,1)
sh_=1/(1+(fr/1900.)**2)**.55; S=S*sh_[None,:]; lvl=np.interp(np.arange(L)*FP,np.arange(L)*FP,A); S=S*(lvl[:,None]**2)*1e-3
o=pw.synthesize(f_.astype(np.float64).copy(),np.ascontiguousarray(S),np.ascontiguousarray(Q),sr,FP*1000); o=librosa.resample(o.astype(np.float32),orig_sr=sr,target_sr=48000); SR=48000
o=o/np.sqrt((o[np.abs(o)>np.abs(o).max()*.05]**2).mean())*.1
def breath(t0,dur,g): n=int(dur*SR); x=r.standard_normal(n); x=sosfilt(butter(2,[500,4200],'band',fs=SR,output='sos'),x)*np.sin(np.linspace(0,np.pi,n))**1.4; i=int(t0*SR); o[i:i+n]+=(x*g).astype(np.float32)[:max(0,len(o)-i)]
breath(ons[7][0]-.33,.27,.010); breath(ons[11][0]-.22,.17,.006) if ons[11][0]-ons[10][1]>.1 else None
o[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR)); sf.write('hum_clean%s.wav'%TAG,o,SR,subtype='PCM_24')
if TAG: print('crowd',TAG); sys.exit()
# what the phone kept of it: small room, a little squash, hiss
n=int(.35*SR); ir=r.standard_normal(n)*np.exp(-np.arange(n)/SR/.055); ir=sosfilt(butter(2,[200,5000],'band',fs=SR,output='sos'),ir); ir/=np.sqrt((ir**2).sum()); w=o+fftconvolve(o,ir)[:len(o)]*.30; e=np.sqrt(np.convolve(w**2,np.ones(960)/960,'same'))+1e-4; w=w*np.minimum(1,(.07/e))**.45; h=sosfilt(butter(2,[150,7000],'band',fs=SR,output='sos'),r.standard_normal(len(o)))*.0016; w=sosfilt(butter(2,[105,6800],'band',fs=SR,output='sos'),w+h); w=w/np.sqrt((w[np.abs(w)>np.abs(w).max()*.05]**2).mean())*.1; sf.write('hum_phone.wav',w.astype(np.float32),SR,subtype='PCM_24')
# the bars a chat app would draw: 56 over 14 seconds
N=56; b=np.array([np.sqrt((o[int(i*14/N*SR):int((i+1)*14/N*SR)]**2).mean()) for i in range(N)]); b=(b/b.max())**.75; b=np.clip(b*(.86+.28*r.random(N)),.07,1); open('hum.bin','wb').write(struct.pack('<i',N)+b.astype(np.float32).tobytes())
# check it against the tune
f2,tt2=pw.harvest(o.astype(np.float64),SR,f0_floor=70,f0_ceil=330); er=[]
for (s,e),(q,d,n) in zip(ons,TH): z=f2[(tt2>s+.12)&(tt2<e-.12)]; z=z[z>0]; er.append(round(float(1200*np.log2(np.median(z)/(440*2**((NOTE[n]-69)/12)))))) if len(z) else er.append(None)
print('cents off:',er)
