from synth import *; import librosa,pyloudnorm as pyln,json,sys
TT=240.0; N=int(TT*SR); d=np.load('../build/dry.npz'); s=np.load('../build/sfx.npz'); G=lambda x:10**(x/20)
LEN=7075/30
H=hall(3.6,.028,1,6200); R=hall(1.5,.012,2,7000,1.0)
fit=lambda x:np.vstack([x,np.zeros((max(0,N-len(x)),2),np.float32)])[:N]
#        gain  hall  room  hp
M=dict(str=(0.3,-9,-18,45),brs=(-1,-8.5,None,40),pno=(3.5,-11,-15,45),hrp=(1,-10,None,60),wnd=(1.5,-8,None,180),prc=(0,-10,-16,28),low=(-1.5,None,None,24),pad=(-1,-9,None,90),cho=(0.5,-6,None,130),elc=(0,-13,None,90),voc=(6.5,-11,-13,85),crd=(3.5,-6.5,-15,110),spk=(4.5,None,-19,170))
if __name__=='__main__':
    mus=np.zeros((N,2),np.float32); wet=np.zeros((N,2),np.float32); wr=np.zeros((N,2),np.float32); stems={}
    for k,(g,h,r_,hp) in M.items():
        x=filt(fit(d[k]),'high',hp)*G(g); 
        if k=='str': x=x+filt(x,'high',5200)*.22-filt(filt(x,'high',220),'low',420)*.16
        if k=='spk': x=np.tanh(filt(x,'low',5200)*2.2)/2.2
        if k=='pno': x=x-filt(filt(x,'high',250),'low',480)*.18
        stems[k]=x; mus+=x
        if h is not None: wet+=x*G(h)
        if r_ is not None: wr+=x*G(r_)
    wet=filt(wet,'high',150); mus+=rev(wet,H)*1.0+rev(wr,R)
    # hard stop: the music and its tail are swallowed at 55.42, only the blow itself rings on
    mus=mus*G(env([(0,-3.5),(9.6,-3.5),(10.5,-1),(33,0),(33.4,-2),(43,-2),(44,0),(59.8,0),(60,-5),(73,-5),(73.6,-4),(86,-4),(87,0),(96,0),(96.5,-3),(99.8,-3),(100,0),(105,0),(107,-1),(114,-1),(119.8,-1),(120.2,-2),(126.5,-2),(128,0),(143.2,0),(143.4,-1.5),(148,0.5),(151.6,2),(151.8,0),(156.6,0),(157,-1.5),(163.2,-2),(163.5,-3.5),(166.6,-3),(169.9,-2.5),(170.05,-2),(183.2,-2),(183.4,-1),(186.5,-1),(188,-1),(193.2,-1),(193.4,0),(206.6,0),(207,-1.5),(216.5,-1.5),(216.8,0),(228.5,0),(229.5,.5),(TT,0)],TT))[:N,None]
    amb=fit(s['A'])+rev(fit(s['W']),H)*G(-3)
    def master(x,target):
        x=x+0; L=pyln.Meter(SR).integrated_loudness(x); x=x*G(target-L)
        # gentle glue then a look-ahead limiter
        e=np.sqrt(np.convolve((x**2).mean(1),np.ones(4800)/4800,'same')); th=G(-15); g=np.where(e>th,(th/np.maximum(e,1e-6))**.25,1); g=np.convolve(g,np.ones(2400)/2400,'same'); x=x*g[:,None]
        for _ in range(2):
            pk=np.maximum(np.abs(x).max(1),1e-9); c=G(-1.5); need=np.minimum(1,c/pk); from scipy.ndimage import minimum_filter1d; w=480; need=minimum_filter1d(need,2*w+1); need=np.convolve(need,np.hanning(2*w+1)/np.hanning(2*w+1).sum(),'same'); x=x*need[:,None]
        return x.astype(np.float32)
    f_=env([(0,1),(233.2,1),(235.75,0),(TT,0)],TT)[:N,None]; T_=float(sys.argv[1]) if len(sys.argv)>1 else -15.0
    out=master((mus+amb*G(1.5))*f_,T_)[:int(LEN*SR)]; sf.write('../build/mix.wav',out,SR,subtype='PCM_24')
    mt=pyln.Meter(SR); print('mix LUFS %.1f peak %.2f dB'%(mt.integrated_loudness(out),20*np.log10(np.abs(out).max())))
    for n,a,b in [('cold',0,10),('fire',10,20),('river',20,33.3),('city',33.3,46.6),('sphere',46.6,58.7),('black',59.5,63.3),('ask1',63.3,73.3),('room',73.3,86.6),('cv',86.6,100),('keys1',100,106.6),('keys2',106.6,113.3),('ask2',113.4,120),('log',120,126.6),('hum',128.3,143),('hundred',143.3,151.6),('his',153.3,156.6),('draft1',156.6,160),('draft2',160,163.3),('draft3',163.3,166.6),('breath',166.6,170),('out',170,176.6),('street',176.6,183.3),('above',183.3,188),('above2',188,193.3),('like',193.3,203),('yes',203.6,206.6),('me',206.6,216.6),('end',216.6,228.5),('do',228.9,234)]: print('%-9s %6.1f LUFS'%(n,mt.integrated_loudness(out[int(a*SR):int(b*SR)])))
