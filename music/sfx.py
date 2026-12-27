# sound of the pictures, v3
from synth import *; import librosa
TT=240.0; A=Bus(TT); W=Bus(TT); G=lambda d:10**(d/20); r=np.random.default_rng(5)
S=lambda bar:(bar-1)*10/3
exec(open('sfx_parts.py').read())
def click(t,g=-27,p=0,hi=1.0): # a laptop key: down, then up
    for dt,f0,a in ((0,1500*hi,1.0),(.055+.02*r.random(),2300*hi,.45)):
        L=int(.045*SR); tt=np.arange(L)/SR; x=r.standard_normal(L)*np.exp(-tt*170); x=sosfilt(butter(2,[f0*.6,min(f0*2.2,12000)],'band',fs=SR,output='sos'),x)+.5*np.sin(2*np.pi*210*hi*tt)*np.exp(-tt*90); d=np.repeat((x*a).astype(np.float32)[:,None],2,1); A.add(t+dt,d,G(g),p+.1*r.uniform(-1,1))
def room(t0,t1,g=-46): n=int((t1-t0)*SR); x=filt(filt(noise(t1-t0,int(t0)+9),'low',300),'high',50)*env([(0,0),(.6,1),(t1-t0-.4,1),(t1-t0,0)],t1-t0)[:n,None]; A.add(t0,x,G(g))
def fan(t0,t1,g=-40,f0=118): n=int((t1-t0)*SR); tt=np.arange(n)/SR; up=1-np.exp(-tt/1.2); x=(np.sin(2*np.pi*np.cumsum(f0*(.6+.4*up))/SR)*.3+.15*np.sin(4*np.pi*np.cumsum(f0*(.6+.4*up))/SR)); y=filt(noise(t1-t0,3),'band',[200,1900])*.5; e=env([(0,0),(.5,1),(t1-t0-.5,1),(t1-t0,0)],t1-t0)[:n]; A.add(t0,(np.repeat(x[:,None],2,1)+y).astype(np.float32)*(e*up)[:,None],G(g))
def whoosh(t,L,g,lo=240,hi=1900,p=0): e=np.exp(-((np.arange(int(L*SR))/SR-L*.5)/(L*.17))**2); x=filt(noise(L,int(t*10)),'band',[lo,hi])*e[:,None]; pan=np.linspace(-p,p,len(e)); x[:,0]*=np.cos((pan+1)*np.pi/4); x[:,1]*=np.sin((pan+1)*np.pi/4); A.add(t-L/2,x,G(g))
# ---- typing
C_IN=[2.30,2.50,2.67,2.83,3.45,3.69,3.91]; C_DEL=[6.05,6.20,6.34,6.47,6.60,6.72,6.85]; A0=190/3; V0=260/3; N0=620/3; Q0=340/3
room(0,10.6); 
for t in C_IN: click(t)
for t in C_DEL: click(t,-26,.12,.78)
for t in [.55,.77,.97,1.45,1.63,1.83,5.1,5.27,5.49,5.67,5.83,6.09,6.27]: click(A0+t)
for t in [3.5,3.63,3.75,3.87,3.99,4.11]: click(A0+t,-26,.12,.78)
click(A0+7.5,-23,.2,.62); whoosh(A0+7.9,.9,-30,500,4200,.5); room(63.3,73.4)
for t in [10.0,10.22,10.42,10.6,10.94]: click(V0+t)
click(V0+11.7,-23,.2,.62); whoosh(V0+12.1,.9,-31,500,4200,.5); room(91.6,100); room(113.4,119.8,-45)
# ---- fire
fire(10.4,21.0,-20,[(0,0),(.1,.12),(.3,.5),(.5,1.3),(1.1,1),(7,1),(9.6,0),(10.6,0)])
x=filt(noise(1.1,8),'band',[90,900])*env([(0,0),(.18,1),(1.1,0)],1.1)[:,None]**1.4; A.add(10.62,x,G(-12)); wind(11.5,21.5,-29,140,600,1); 
for k in range(420):
    t=20.1+12.2*(k/420)**.9; L=int((.05+.16*r.random())*SR); e=np.sin(np.linspace(0,np.pi,L))**.8*(.4+.6*np.abs(np.sin(np.linspace(0,r.uniform(3,9),L)))); f0=2400+3800*r.random(); x=sosfilt(butter(2,[f0*.6,min(f0*1.5,16000)],'band',fs=SR,output='sos'),r.standard_normal(L))*e; p=r.uniform(-1,1); d=np.repeat(x[:,None].astype(np.float32),2,1); A.add(t,d,G(-37+5*k/420),p)
    if k%3==0: W.add(t,d,G(-36+6*k/420),p)
# ---- city, and the light taken
wind(33.4,46.8,-28,120,700,2,1.2); n=int(15*SR); h=filt(noise(15,11),'low',170)*env([(0,0),(2.5,1),(11.5,1),(14,.3),(15,0)],15)[:n,None]; A.add(33.4,h,G(-19))
for t,p in [(36.1,-1),(39.3,1),(41.9,-1),(45.0,1)]: whoosh(t,2.4,-23,220,1500,p)
for i in range(90): t=33.6+12*(i/90)**.8; L=int(.03*SR); x=np.exp(-np.arange(L)/SR*260)*np.sin(2*np.pi*(1800+2600*r.random())*np.arange(L)/SR); A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(-36+5*r.random()),r.uniform(-.9,.9))
for i in range(120):
    t=47.7+10.2*(i/120)**.9; L=.35+.35*r.random(); n=int(L*SR); f=np.geomspace(500+900*r.random(),60,n); x=(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.4+r.standard_normal(n)*.12)*np.exp(-np.arange(n)/SR*7); x=filt(x.astype(np.float32),'low',2200); d=np.repeat(x[:,None],2,1); p=r.uniform(-1,1); A.add(t,d,G(-35+6*i/120),p); W.add(t,d,G(-35+6*i/120),p)
A.add(46.83,filt(noise(11.9,21),'low',75,3)*env([(0,0),(5,.5),(11.8,1.4),(11.9,0)],11.9)[:,None],G(-10))
tick(44.25,1250,-22,.0,90,.6); x=np.geomspace(420,50,int(.7*SR)); x=filt((np.sign(np.sin(2*np.pi*np.cumsum(x)/SR))*.4*np.exp(-np.arange(int(.7*SR))/SR*5)).astype(np.float32),'low',1600); A.add(44.28,np.repeat(x[:,None],2,1),G(-23))
# ---- rain on a window
def rain(t0,t1,g,out=1.2):
    n=int((t1-t0)*SR); x=filt(noise(t1-t0,31),'band',[500,7500])*.45+filt(noise(t1-t0,32),'band',[120,500])*.5; A.add(t0,x*env([(0,0),(.5,1),(t1-t0-out,1),(t1-t0,0)],t1-t0)[:n,None],G(g))
    for i in range(int((t1-t0)*26)):
        t=t0+(t1-t0)*r.random(); f=(1-max(0,(t-(t1-out))/out)); L=int(.03*SR); tt=np.arange(L)/SR; f0=1200+2600*r.random(); x=(np.sin(2*np.pi*f0*tt)*np.exp(-tt*190)+.25*r.standard_normal(L)*np.exp(-tt*320))*np.minimum(1,tt/.0015); A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(g-3+4*r.random()**3)*f,r.uniform(-.8,.8))
rain(73.3,87.0,-29,.5); rain(156.67,159.8,-30,1.6)
for t in (74.6,74.8,75.0,75.35,75.5,76.3,76.45,76.7,77.6): tick(t+.02*r.random(),900+300*r.random(),-40,.2,90,.8)
tick(80.5,150,-33,.1,25,.5)
# the CV scrolls
for i in range(26): t=86.8+4.6*(i/26); L=int(.02*SR); x=np.exp(-np.arange(L)/SR*300)*np.sin(2*np.pi*620*np.arange(L)/SR); A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(-38),.1)
# ---- the field of keys: scattered, then together, then a downpour
for i in range(2600):
    u=r.random()**.62; t=100.2+13.0*u; k=(t-100)/13.33; click_g=-46+13*k*k; L=int(.03*SR); tt=np.arange(L)/SR; f0=1300+1700*r.random(); x=r.standard_normal(L)*np.exp(-tt*210); x=sosfilt(butter(2,[f0*.6,min(f0*2,12000)],'band',fs=SR,output='sos'),x); A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(click_g+4*r.random()),r.uniform(-1,1))
for i in range(52): # the beat they fall into
    t=106.667+i*.125; k=i/52; 
    for j in range(6): L=int(.04*SR); tt=np.arange(L)/SR; x=r.standard_normal(L)*np.exp(-tt*160); x=sosfilt(butter(2,[900,5200],'band',fs=SR,output='sos'),x)+.4*np.sin(2*np.pi*170*tt)*np.exp(-tt*80); A.add(t+.006*r.random(),np.repeat(x[:,None].astype(np.float32),2,1),G(-38+11*k+(3 if i%4==0 else 0)),r.uniform(-1,1))

# ---- messages land; the file
L0=120.0; room(120,143.3,-46)
def pop(t,g=-30,f0=520,p=.15): L=int(.09*SR); tt=np.arange(L)/SR; x=np.sin(2*np.pi*(f0+f0*.5*np.exp(-tt*60))*tt)*np.exp(-tt*55); A.add(t,np.repeat(filt(x.astype(np.float32),'low',3000)[:,None],2,1),G(g),p)
for t in (.10,1.50,2.55,3.25,4.30,5.65,13.0,18.7): pop(L0+t,-29,460,.25)
pop(L0+7.30,-24,390,.1); tick(L0+8.22,1500,-28,-.2,110,.7)
# ---- the corridor
Z0=143.3333; BT=60/72; STOP=Z0+10*BT; whoosh(Z0+3.2,3.0,-27,300,3400,.6); whoosh(Z0+6.2,3.4,-24,240,4200,-.7)
for i in range(420): u=(i/420)**.55; t=Z0+.1+8.2*u; L=int(.016*SR); x=np.exp(-np.arange(L)/SR*330)*np.sin(2*np.pi*(2600+3600*r.random())*np.arange(L)/SR); A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(-44+6*u),r.uniform(-1,1))
x=np.geomspace(300,38,int(.8*SR)); x=np.sin(2*np.pi*np.cumsum(x)/SR)*np.exp(-np.arange(int(.8*SR))/SR*4.5); A.add(STOP,np.repeat(filt(x.astype(np.float32),'low',900)[:,None],2,1),G(-15)); room(STOP+.6,156.67,-49)
# ---- days
D0=156.6667; tick(D0+.55,1250,-29,.3,110,.6); FL=[2.45,3.35,4.05,4.70,5.25,5.70,6.12,6.50,6.87,7.22,7.57,7.92,8.27,8.62]
for i,f_ in enumerate(FL): whoosh(D0+f_,1.0 if i<4 else .6,-29-.25*i,200 if i%2==0 else 140,3600 if i%2==0 else 1800,.8 if i%2==0 else -.8)
for i in range(16): t=D0+.4+8.4*(i/16)**1.1; L=int(.12*SR); x=sosfilt(butter(2,[900,3800],'band',fs=SR,output='sos'),r.standard_normal(L))*np.sin(np.linspace(0,np.pi,L))**2; A.add(t,np.repeat(x[:,None].astype(np.float32),2,1),G(-37),.35)
# ---- out of the window
wind(166.67,177.0,-33,170,620,13,1.0); whoosh(169.9,2.6,-20,200,5200,-.6); x=filt(noise(.9,81),'band',[160,2400])*env([(0,0),(.05,1),(.25,.35),(.9,0)],.9)[:,None]; A.add(169.95,x,G(-17),-.1)
for i in range(26): t=170.6+5.4*(i/26); tick(t,900+500*r.random(),-34,r.uniform(-.8,.8),100,.6); whoosh(t+.2,.9,-36,500,4200,r.uniform(-.9,.9))
# ---- the street
whoosh(176.9,2.0,-19,120,3400,.8)
for i in range(18): whoosh(177.2+6.0*(i/18),.55+.35*r.random(),-29,300,3800,.95 if i%2 else -.95)
for i in range(150): t=176.8+6.3*(i/150)**.92; tick(t,1000+900*r.random(),-37,r.uniform(-.9,.9),110,.6)
# ---- above; the dark thing hums
wind(182.9,193.3,-27,120,700,15,1.2); A.add(183.4,filt(noise(10,21),'low',70,3)*env([(0,0),(3,.6),(8,1.2),(10,0)],10)[:,None],G(-14))
# ---- asking
K0=193.3333; room(193.4,206.6,-45); pop(K0+2.4,-28,460,.25)
for t in (7.7,8.08,8.54): click(K0+t)
click(K0+10.45,-23,.2,.62); whoosh(K0+10.8,.9,-30,500,4200,.5)
# ---- me
wind(206.7,216.5,-36,240,1500,16,1.6); whoosh(211.3,5.5,-32,200,2200,.8)
# ---- your turn
E0=216.6667; room(216.7,235.4,-45)
for t in (0,.27,.60,.90): click(E0+7.7+t)
click(E0+10.2,-29,.1,.9)
for t in (0,.42,.82): click(E0+11.0+t,-25,.12,.78)
np.savez('../build/sfx.npz',A=A.b,W=W.b); print(np.abs(A.b).max(),np.abs(W.b).max())
