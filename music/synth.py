# sampler, synths, space — everything the score is played on
import numpy as np, soundfile as sf, json, glob, os, re
from numba import njit
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,lfilter
SR=48000; HERE=os.path.dirname(os.path.abspath(__file__))+'/'; B=os.environ.get('VSCO',HERE+'../samples/VSCO-2-CE').rstrip('/')+'/'; NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
rng=np.random.default_rng(72)
def m(n):
    if not isinstance(n,str): return int(n)
    a,o=re.match(r'([A-G][#b]?)(-?\d)',n).groups(); a={'Bb':'A#','Eb':'D#','Ab':'G#','Db':'C#','Gb':'F#'}.get(a,a); return NN[a]+12*(int(o)+1)
@njit(fastmath=True,cache=True)
def play(y,ratio,n):
    out=np.zeros((n,2),np.float32); L=y.shape[0]-3; p=0.0
    for i in range(n):
        k=int(p)
        if k>=L: break
        f=p-k
        for c in range(2):
            a=y[k-1 if k>0 else 0,c];b=y[k,c];d=y[k+1,c];e=y[k+2,c]
            out[i,c]=b+0.5*f*(d-a+f*(2*a-5*b+4*d-e+f*(3*(b-d)+e-a)))
        p+=ratio
    return out
cent={}
mp=json.load(open(HERE+'tuning.json'))
for k,rows in mp.items():
    for r in rows: cent[r[2]]=r[1] if abs(r[1])<=15 else 0
class Inst:
    def __init__(s,layers,off,on_thr=0.02):
        s.L=[]
        for pat in layers:
            d={}
            for f in sorted(glob.glob(B+pat)):
                q=re.findall(r'_([A-G]#?)(-?\d)(?=[_\.])',os.path.basename(f))
                if not q or 'UR1_G5_pp_RR1' in f: continue
                mid=NN[q[-1][0]]+12*(int(q[-1][1])+1)+off; d.setdefault(mid,[]).append(f)
            s.L.append(d)
        s.c={}; s.rr=0; s.thr=on_thr
    def get(s,f):
        if f not in s.c:
            y,sr=sf.read(f,always_2d=True,dtype='float32'); y=y if y.shape[1]==2 else np.repeat(y,2,1); a=np.abs(y).max(1); i=int(np.argmax(a>a.max()*s.thr)); i=max(0,i-int(.004*sr)); y=np.ascontiguousarray(y[i:]); seg=y[int(.05*sr):int(1.6*sr)]; r=np.sqrt((seg**2).mean())+1e-6; s.c[f]=(y/r*0.1,sr)
        return s.c[f]
    def note(s,mid,dur,g=1,lay=0,att=.01,rel=.3,det=0):
        d=s.L[min(lay,len(s.L)-1)]; k=min(d,key=lambda q:(abs(q-mid)+(0.4 if q>mid else 0))); fs=d[k]; s.rr+=1; f=fs[s.rr%len(fs)]; y,sr=s.get(f); r=2**((mid-k)/12-(cent.get(f[len(B):],0)-det)/1200)*sr/SR; n=int((dur+rel)*SR); o=play(y,r,n); e=np.ones(n,np.float32); a=max(1,int(att*SR)); e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2; q=int(rel*SR); e[-q:]*=np.cos(np.linspace(0,np.pi/2,q))**2; return o*e[:,None]*g
S_='Strings/'
I=dict(vln=Inst([S_+'Violin Section/susVib/*_v1.wav',S_+'Violin Section/susVib/*_v2.wav'],12),vla=Inst([S_+'Viola Section/susvib/*_v1_1.wav',S_+'Viola Section/susvib/*_v2_1.wav'],12),vc=Inst([S_+'Cello Section/susvib/*_v1_1.wav',S_+'Cello Section/susvib/*_v3_1.wav'],12),cb=Inst([S_+'Solo Contrabass/SusVib/*_v1_rr1.wav',S_+'Solo Contrabass/SusVib/*_v3_rr1.wav'],12),
 vlnT=Inst([S_+'Violin Section/Trem/*.wav'],12),vcT=Inst([S_+'Cello Section/trem/*.wav'],12),spV=Inst([S_+'Violin Section/Spic/*_v1_*.wav',S_+'Violin Section/Spic/*_v2_*.wav'],12),spA=Inst([S_+'Viola Section/spic/*_v1_*.wav',S_+'Viola Section/spic/*_v2_*.wav'],12),spC=Inst([S_+'Cello Section/spic/*_v1_*.wav',S_+'Cello Section/spic/*_v2_*.wav'],12),pzC=Inst([S_+'Cello Section/pizzT/*_v2_*.wav'],12),pzV=Inst([S_+'Violin Section/Pizz/*_v2_*.wav'],12),
 harp=Inst([S_+'Harp/*.wav'],0),solo=Inst([S_+'Solo Violin/Arco Vib/*_p.wav',S_+'Solo Violin/Arco Vib/*_f.wav'],0),hn=Inst(['Brass/F Horn/sus/*_v1_1.wav','Brass/F Horn/sus/*_v2_1.wav','Brass/F Horn/sus/*_v3_1.wav'],12),tba=Inst(['Brass/Tuba/sus/*_v3_*.wav'],12),tbn=Inst(['Brass/Tenor Trombone/sus/*.wav'],12),fl=Inst(['Woodwinds/Flute/expvib/*_1.wav'],12),pno=Inst(['Keys/Upright Nr1/*_pp_RR?.wav','Keys/Upright Nr1/*_mf_RR?.wav','Keys/Upright Nr1/*_f_RR?.wav'],0,.01),glk=Inst(['Percussion/Glock/*.wav'],12,.01))
def smp(f,g=1,rate=1.0,dur=None,fi=0,fo=.05,rev=False,norm=True):
    y,sr=sf.read(B+f,always_2d=True,dtype='float32'); y=y if y.shape[1]==2 else np.repeat(y,2,1)
    if rev: y=np.ascontiguousarray(y[::-1])
    else: a=np.abs(y).max(1); y=np.ascontiguousarray(y[max(0,int(np.argmax(a>a.max()*.01))-100):])
    if norm: y=y/np.abs(y).max()*.7
    n=int(len(y)/sr/rate*SR) if dur is None else int(dur*SR); o=play(y,rate*sr/SR,n); q=int(fo*SR); o[-q:]*=np.linspace(1,0,q)[:,None]
    if fi: q=int(fi*SR); o[:q]*=np.linspace(0,1,q)[:,None]**1.5
    return o*g
class Bus:
    def __init__(s,T): s.b=np.zeros((int(T*SR),2),np.float32)
    def add(s,t,x,g=1,pan=0):
        i=int(round(t*SR)); 
        if i<0: x=x[-i:]; i=0
        n=min(len(x),len(s.b)-i); 
        if n<=0: return
        l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414; s.b[i:i+n,0]+=x[:n,0]*g*l; s.b[i:i+n,1]+=x[:n,1]*g*r
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0).astype(np.float32)
def hall(T,pre=.02,seed=1,bright=6500,low=1.15):
    r=np.random.default_rng(seed); n=int(T*1.25*SR); t=np.arange(n)/SR; out=np.zeros((n,2),np.float32)
    for lo,hi,k in [(40,250,low),(250,1200,1.0),(1200,4000,.72),(4000,bright*1.4,.42)]:
        w=r.standard_normal((n,2)); w=sosfilt(butter(2,[lo,min(hi,22000)],'bandpass',fs=SR,output='sos'),w,axis=0); out+=(w*np.exp(-6.9*t/(T*k))[:,None]).astype(np.float32)
    build=1-np.exp(-t/.018); out*=build[:,None]
    for i in range(14): d=int((.008+.075*r.random())*SR); out[d]+=r.choice([-1,1],2)*(.9*np.exp(-d/SR/.05))*3
    p=int(pre*SR); out=np.vstack([np.zeros((p,2),np.float32),out]); return out/np.sqrt((out**2).sum(0)).mean()
def rev(x,ir): return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1).astype(np.float32)
def env(pts,T): t=np.arange(int(T*SR))/SR; a=np.array(pts,float); return np.interp(t,a[:,0],a[:,1]).astype(np.float32)
def saw(f,n,ph): # band-limited enough: additive up to 9k
    t=np.arange(n)/SR; o=np.zeros(n,np.float32); K=int(min(40,9000/max(f if np.isscalar(f) else f.max(),1)))
    phs=2*np.pi*(np.cumsum(np.broadcast_to(f,n))/SR+ph)
    for k in range(1,K+1): o+=np.sin(k*phs)/k
    return o*.6
def pad(mid,dur,g=1,cut=1100,att=1.2,rel=1.8,vo=5):
    n=int((dur+rel)*SR); o=np.zeros((n,2),np.float32); f0=440*2**((mid-69)/12)
    for i in range(vo): d=(i-(vo-1)/2)*4.5; x=saw(f0*2**(d/1200),n,rng.random()); p=(i/(vo-1)-.5)*1.3; o[:,0]+=x*np.cos((p+1)*np.pi/4); o[:,1]+=x*np.sin((p+1)*np.pi/4)
    o=filt(o,'low',cut,2); e=np.minimum(1,np.arange(n)/SR/att)**1.4; q=int(rel*SR); e[-q:]*=np.cos(np.linspace(0,np.pi/2,q))**2; o=o/np.sqrt((o[int(.3*SR):int(1.5*SR)]**2).mean())*.1
    return (o*e[:,None]*g).astype(np.float32)
def choir(mid,dur,g=1,vow='a',att=.7,rel=1.4,vo=7):
    F={'a':[(730,90,1),(1150,110,.62),(2700,170,.22),(3500,220,.12)],'o':[(480,80,1),(820,90,.45),(2600,170,.09)],'u':[(330,70,1),(700,90,.25),(2400,170,.05)]}[vow]; n=int((dur+rel)*SR); t=np.arange(n)/SR; o=np.zeros((n,2),np.float32)
    for i in range(vo):
        vib=1+.0045*np.sin(2*np.pi*(4.7+.8*rng.random())*t+rng.random()*6)*np.minimum(1,t/.9)+.0018*np.sin(2*np.pi*.7*t+rng.random()*6); f0=440*2**((mid-69+(rng.random()-.5)*.17)/12); x=saw(f0*vib,n,rng.random())+rng.standard_normal(n).astype(np.float32)*.035; y=np.zeros(n)
        for fc,bw,a in F: r=np.exp(-np.pi*bw*(1+.2*rng.random())/SR); th=2*np.pi*fc*(1+.05*(rng.random()-.5))/SR; y+=lfilter([(1-r)*1.6],[1,-2*r*np.cos(th),r*r],x)*a*6
        p=(i/(vo-1)-.5)*1.5; d=int(rng.random()*.035*SR); y=np.roll(y,d); y[:d]=0; o[:,0]+=y*np.cos((p+1)*np.pi/4); o[:,1]+=y*np.sin((p+1)*np.pi/4)
    o=filt(o,'high',120); e=np.sin(np.minimum(1,t/att)*np.pi/2)**2; q=int(rel*SR); e[-q:]*=np.cos(np.linspace(0,np.pi/2,q))**2; o=o/np.sqrt((o[int(.3*SR):int(1.5*SR)]**2).mean())*.1 if n>SR*1.6 else o/np.sqrt((o**2).mean())*.1
    return (o*e[:,None]*g).astype(np.float32)
def noise(dur,seed=0): return np.random.default_rng(seed).standard_normal((int(dur*SR),2)).astype(np.float32)
