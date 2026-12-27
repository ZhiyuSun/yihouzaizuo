def fire(t0,t1,g,e): # crackle: resonant ticks + soft roar
    n=int((t1-t0)*SR); x=np.zeros((n,2),np.float32)
    for _ in range(int((t1-t0)*15)):
        i=int(r.random()*(n-4000)); L=int(SR*(.002+.012*r.random()**2)); k=np.exp(-np.arange(L*4)/L); f=900+5200*r.random()**2; tick=r.standard_normal(L*4)*k; tick=sosfilt(butter(2,[f*.7,min(f*1.5,15000)],'band',fs=SR,output='sos'),tick); a=(r.random()**3)*2.4+.1; p=r.uniform(-.6,.6); x[i:i+L*4,0]+=tick*a*(1-p)/1.5; x[i:i+L*4,1]+=tick*a*(1+p)/1.5
    ro=filt(filt(noise(t1-t0,3),'low',420),'high',60)*(1+.5*np.interp(np.arange(n),np.arange(0,n+4000,4000),r.standard_normal(len(np.arange(0,n+4000,4000)))))[:n,None]*.55
    A.add(t0,(x*.5+ro)*env(e,t1-t0)[:n,None],G(g))

def wind(t0,t1,g,lo=180,hi=900,seed=1,fade=2.):
    n=int((t1-t0)*SR); x=filt(noise(t1-t0,seed),'band',[lo,hi]); mod=np.interp(np.arange(n)/SR,np.arange(0,t1-t0+1.5,1.5),.45+.55*np.random.default_rng(seed).random(int((t1-t0+1.5)/1.5)+1)[:len(np.arange(0,t1-t0+1.5,1.5))]); e=env([(0,0),(fade,1),(t1-t0-fade,1),(t1-t0,0)],t1-t0)[:n]; A.add(t0,x*(mod*e)[:n,None],G(g))

def tick(t,f0,g,p=.2,d=60,n=.5): L=int(.12*SR); tt=np.arange(L)/SR; x=(np.sin(2*np.pi*f0*tt)*np.exp(-tt*d)+n*r.standard_normal(L)*np.exp(-tt*d*2.2))*.6; x=filt(x.astype(np.float32),'low',2400); A.add(t,np.repeat(x[:,None],2,1),G(g),p)

