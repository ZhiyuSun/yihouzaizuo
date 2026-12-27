import sys,os; from synth import *; import librosa
BT=60/72; TT=240.0
OFF=0
def T(b,q=0): return ((b-1+OFF)*4+q)*BT
dry={k:Bus(TT) for k in ['str','brs','pno','hrp','wnd','prc','low','pad','cho','elc','sfx','amb']}
G=lambda db:10**(db/20)
hum=lambda s=.012: float(rng.normal(0,s))
def pn(b,q,n,g=-10,lay=0,dur=3.0,pan=None):
    x=m(n) if isinstance(n,str) else n; _p=I['pno'].note(x,dur,G(g)*(1+hum(.05)),lay,.002,.9); dry['pno'].add(T(b,q)+hum(.008),_p*.45+_p.mean(1,keepdims=True)*.6,1,(x-62)/70 if pan is None else pan)
def hp(b,q,n,g=-12,dur=2.6):
    x=m(n) if isinstance(n,str) else n; dry['hrp'].add(T(b,q)+hum(.008),I['harp'].note(x,dur,G(g)*(1+hum(.07)),0,.001,.8),1,-.38+(x-60)/140)
def st(ins,b,q,beats,n,g=-12,lay=0,att=.18,rel=.55,pan=None,det=0):
    x=m(n) if isinstance(n,str) else n; p={'vln':-.32,'vla':.12,'vc':.36,'cb':.22,'vlnT':-.28,'vcT':.32,'solo':-.08,'hn':-.22,'tba':.25,'tbn':.3,'fl':-.12}[ins] if pan is None else pan; bus={'hn':'brs','tba':'brs','tbn':'brs','fl':'wnd'}.get(ins,'str')
    dry[bus].add(T(b,q)+hum(.012),I[ins].note(x,beats*BT,G(g)*(1+hum(.04)),lay,att,rel,det),1,p)
def sect(b,q,beats,notes,g=-13,lay=0,att=.3,rel=.7,dbl=True): # voiced string chord, low to high
    for i,n in enumerate(notes):
        x=m(n); ins='cb' if x<40 else 'vc' if x<55 else 'vla' if x<65 else 'vln'; st(ins,b,q,beats,x,g,lay,att,rel)
        if dbl and ins in('vln','vla'): st(ins,b,q,beats,x,g-3,1-min(lay,1),att*1.2,rel,pan={'vln':.25,'vla':-.2}[ins],det=5)
def pd(b,q,beats,notes,g=-20,cut=1000,att=1.2,rel=2): [dry['pad'].add(T(b,q),pad(m(n),beats*BT,G(g),cut,att,rel)) for n in notes]
def ch(b,q,beats,notes,g=-16,vow='a',att=.7,rel=1.4): [dry['cho'].add(T(b,q),choir(m(n),beats*BT,G(g),vow,att,rel)) for n in notes]
def pc(t,f,g=-8,pan=0,**k): dry['prc'].add(t,smp(f,G(g),**k),1,pan)
def sub(t,mid,dur,g=-14,att=.05,rel=.4,gl=0):
    n=int((dur+rel)*SR); tt=np.arange(n)/SR; f=440*2**((mid-69+gl*tt/(dur+rel))/12); x=np.tanh(1.6*np.sin(2*np.pi*np.cumsum(f)/SR))*.7; e=np.minimum(1,tt/att); q=int(rel*SR); e[-q:]*=np.linspace(1,0,q)**1.5; dry['low'].add(t,np.repeat((x*e)[:,None],2,1).astype(np.float32),G(g))
D_='VSCO 1 Percussion/drums/'; GI=D_+'other/ethnic/giant/'

# ---- times of what happens on the glass (seconds in the film)
C_IN=[2.30,2.50,2.67,2.83,3.45,3.69,3.91]; C_DEL=[6.05,6.20,6.34,6.47,6.60,6.72,6.85]
A0=190/3; A_IN=[A0+x for x in (.55,.77,.97,1.45,1.63,1.83)]; A_DEL=[A0+x for x in (3.5,3.63,3.75,3.87,3.99,4.11)]; A_IN2=[A0+x for x in (5.1,5.27,5.49,5.67,5.83,6.09,6.27)]
V0=260/3; V_IN=[V0+x for x in (10.0,10.22,10.42,10.60,10.94)]; N0=620/3
def key(t,n,g=-8,dur=2.6,lay=0): # a note of the piano under a finger
    _p=I['pno'].note(m(n),dur,G(g),lay,.002,.7); dry['pno'].add(t,_p*.45+_p.mean(1,keepdims=True)*.6,1,0)
def damp(t,n,g=-15): _p=I['pno'].note(m(n),.13,G(g),0,.002,.07); dry['pno'].add(t,filt(_p,'low',1400),1,.05)
def ai(t,ns=('D5','A5'),g=-17): # my voice: two bells and a breath under them
    for j,n in enumerate(ns): dry['prc'].add(t+.06*j,I['glk'].note(m(n)+12,3,G(g-8-2*j),0,.001,.9),1,.25-.5*j); dry['hrp'].add(t+.06*j,I['harp'].note(m(n),3,G(g+3-2*j),0,.001,.9),1,-.2)
    dry['pad'].add(t,pad(m(ns[0])-12,1.6,G(-27),900,.25,1.6))
# ---- 0. three in the morning (bars 1-3)
sub(.6,26,9.0,-25,2.5,1.0); pd(1,.8,9,['A2'],-33,420,3,2)
for t,n in zip(C_IN,['A3','C4','D4','C4','F4','E4','D4']): key(t,n,-9.5 if t<3.5 else -8,3.2)
for t,n in zip(C_DEL,['D4','E4','F4','C4','D4','C4','A3']): damp(t,n)
dry['str'].add(8.2,smp('Percussion/susCymb1-bow-2.wav',G(-27),fi=1.2,fo=1.2),1,.2)
# ---- 1. the fire (bars 4-6)
sub(10.6,26,9.6,-21,1.6,1.2); pd(4,.4,11.4,['D3','A3'],-25,700,2.5,2.5); pd(6,0,4,['F3','C4'],-29,900,2,2)
for q,n,g in [(1,'D3',-13),(2,'A3',-14),(3,'D4',-12),(4,'F4',-10),(5.5,'E4',-10),(6.5,'F4',-13),(7,'E4',-12),(8,'C4',-12),(9,'D4',-10),(10,'F4',-10),(11,'Bb4',-9)]: pn(4,q,n,g+2,0,4)
for q,n in [(1,'D2'),(5,'A2'),(9,'Bb1')]: pn(4,q,n,-14,0,5)
sect(5,1,3.2,['A1','E2','C3'],-26,0,1.4,1.0,False); sect(6,0,4.2,['Bb1','F2','D3','F3'],-23,0,1.2,1.2,False)
OFF=2
# ------------------------------------------------ 2. the river of writing (bars 5-8)
prog={5:['D2','A2','D3','F3','A3'],6:['Bb1','F2','D3','F3','Bb3'],7:['F2','C3','F3','A3','C4'],8:['C2','G2','E3','G3','C4']}
arp={5:['D3','A3','D4','F4','A4','D5','A4','F4'],6:['Bb2','F3','D4','F4','Bb4','D5','Bb4','F4'],7:['F2','C3','A3','C4','F4','A4','C5','A4'],8:['C3','G3','E4','G4','C5','E5','G5','E5']}
for b in range(5,9):
    k=b-5; sect(b,0,4.15,prog[b],-21+1.6*k,0,.8,.9); pd(b,0,4,prog[b][1:],-25+k,900+350*k,.9,1.6); sub(T(b),m(prog[b][0]) if m(prog[b][0])<37 else m(prog[b][0])-12,3.1,-22+k,.3,.5)
    for i in range(8): pn(b,i*.5,arp[b][i],-15+k*1.0+(1.5 if i==0 else 0),0 if b<7 else 1,1.6)
    if b>=6:
        for i in range(16): hp(b,i*.25,m(arp[b][(i*3)%8])+12,-24+1.6*(b-6)+(2 if i%4==0 else 0),1.4)
    if b>=6: ch(b,0,4,[prog[b][-2],prog[b][-1]],-27+2*(b-6),'u',1.0,1.4)
for q,n,d in [(0,'A5',2),(2,'D6',1),(3,'C6',1),(4,'Bb5',3),(7,'A5',1),(8,'C6',2),(10,'A5',1),(11,'F5',1),(12,'G5',2),(14,'E6',2)]: st('fl',5,q,d,n,-22+q*.25,0,.12,.4)
for i in range(46): t=T(5)+13.2*(i/46)**.8; dry['prc'].add(t,I['glk'].note(int(rng.choice([86,89,93,96,98,101])),2.2,G(-34+i*.12),0,.001,.6),1,float(rng.uniform(-.8,.8)))
pc(T(9)-3.35,'Percussion/susCymb1-cresc-Median_v1.wav',-13,0,dur=3.6,fo=.25); dry['elc'].add(T(9)-3.0,filt(noise(3.0,5),'band',[500,7000])*(np.linspace(0,1,int(3*SR))[:,None]**3.2),G(-23))
# ------------------------------------------------ 3a. the city (bars 9-11)
pc(T(9),D_+'bass/bdrum_ff_1.wav',-9); pc(T(9),'Percussion/cymbal-crash1_mf_rr1.wav',-16,.1,fo=1); sub(T(9),34,3,-13,.01,.5)
city={9:(['Bb1','F2','D3','F3','Bb3','D4'],['F2','Bb2','D3']),10:(['F1','C3','F3','A3','C4','F4'],['F2','A2','C3']),11:(['C2','G2','E3','G3','C4','E4'],['G2','C3','E3'])}
for b in (9,10,11):
    ch_,os=city[b]; sect(b,0,4.1,ch_,-15.5,0,.35,.8); pd(b,0,4,ch_[2:],-24,1700,.4,1.2); ch(b,0,4,ch_[-2:],-24,'o')
    for i in range(16):
        n=[os[0],os[1],os[2],os[1]][i%4]; a=2.5 if i%4==0 else (1 if i%2==0 else 0); dry['str'].add(T(b,i*.25)+hum(.006),I['spC'].note(m(n),.35,G(-15+a),1 if i%4==0 else 0,.001,.12),1,.35); 
        if i%2==0: dry['str'].add(T(b,i*.25)+hum(.006),I['spA'].note(m(n)+12,.3,G(-19+a),0,.001,.12),1,-.1)
        x=filt(noise(.09,i+b*50),'high',5200)*np.exp(-np.arange(int(.09*SR))/SR*(70 if i%4!=2 else 32))[:,None]; dry['elc'].add(T(b,i*.25),x.astype(np.float32),G(-31+(3 if i%4==2 else 0)),.3 if i%2 else -.3)
    for q in (0,1.5,2.5): sub(T(b,q),m(ch_[0]) if m(ch_[0])<36 else m(ch_[0])-12,.42,-15,.006,.25)
    for q in (0,2): pc(T(b,q),GI+'mallet/EthnicLargeMallet_hit_mf_1.wav',-17 if q else -14)
    for i in range(8): hp(b,i*.5,m(ch_[2+(i%4)])+12,-20,1.5)
for b,q,d,n in [(9,0,1,'D5'),(9,1,1,'F5'),(9,2,2,'Bb5'),(10,0,1.5,'A5'),(10,1.5,.5,'G5'),(10,2,1,'F5'),(10,3,1,'C5'),(11,0,1.5,'E5'),(11,1.5,.5,'F5'),(11,2,2,'G5')]: st('vln',b,q,d+.12,n,-15.5,0,.10,.35); st('vln',b,q,d+.12,m(n)-12,-18,0,.10,.35,pan=.2); st('hn',b,q,d+.1,m(n)-12,-20,0,.08,.35)

# ---- the city steps back: he is out of work (bar 14)
OFF=0
for i in range(16):
    n=['G2','Bb2','D3','Bb2'][i%4]; a=2.5 if i%4==0 else 0; f=1-i/20; dry['str'].add(T(14,i*.25)+hum(.006),I['spC'].note(m(n),.35,G(-19+a)*f,0,.001,.12),1,.35)
for q,n,g in [(0,'G2',-12),(.5,'D3',-15),(1,'Bb3',-13),(2,'F4',-10),(3,'D4',-12)]: pn(14,q,n,g+2,0,3.6)
sect(14,0,4.1,['G2','D3','Bb3'],-24,0,.9,.9,False); sub(T(14),31,3.0,-19,.05,.5); 
for q,d,n in [(0,1.5,'D5'),(1.5,.5,'C5'),(2,2,'Bb4')]: st('solo',14,q,d+.14,n,-17,0,.14,.5)
OFF=1
# ------------------------------------------------ 4. taken (bars 14-17), stops dead at 55.42
END=55.42+10/3
def cutadd(bus,t,x,g=1,pan=0): n=int((END-t)*SR); x=x[:max(0,n)].copy(); q=min(len(x),int(.05*SR)); 
sub(T(14),26,END-T(14),-13,2.5,.02); sub(T(15),27,END-T(15),-19,3,.02); sub(T(17),26,END-T(17),-14,1.5,.02,gl=5)
L4=[(14,['D1','D2','A2'],-14),(15,['D1','Eb2','Bb2'],-12.5),(16,['D1','D2','Ab2'],-11)]
for b,ns,g in L4:
    for n in ns: x=m(n); st('tba' if x<40 else 'tbn',b,0,3.7,x+12 if x<34 else x,g-3,0,1.4,.35); st('cb',b,0,4,x+12 if x<30 else x,g-3,1,.8,.4)
for n in ['D2','Eb2','A2','Bb2']: st('tbn',17,0,(END-T(17))/BT-.05,n,-13,0,1.8,.05)
for n in ['D1','D2']: st('cb',17,0,(END-T(17))/BT-.05,m(n)+12 if m(n)<30 else m(n),-12,1,.4,.05)
cl={14:['D5','Eb5'],15:['D5','Eb5','A5'],16:['D5','Eb5','Ab5','A5'],17:['Eb5','E5','A5','Bb5','D6']}
for b,ns in cl.items():
    for n in ns: L=4.1 if b<17 else (END-T(17))/BT-.05; st('vlnT',b,0,L,n,-27+3.0*(b-14),0,1.2 if b==14 else .6,.3 if b<17 else .04,pan=float(rng.uniform(-.7,.7)))
    for n in ns[:2]: st('vcT',b,0,4.1 if b<17 else (END-T(17))/BT-.05,m(n)-24,-23+2.2*(b-14),0,.8,.3 if b<17 else .04)
pts=[(14,0),(14,2.5),(15,0),(15,1.5),(15,2.5),(16,0),(16,1),(16,2),(16,2.75),(16,3.25)]+[(17,i*.5) for i in range(4)]+[(17,2+i*.125) for i in range(4)]
for i,(b,q) in enumerate(pts):
    if T(b,q)<END-.1: pc(T(b,q),GI+('mallet/EthnicLargeMallet_hit_ff_%d.wav'%(1+i%2) if b>14 else 'mallet/EthnicLargeMallet_hit_f_1.wav'),-13+min(6,i*.42),(-.35 if i%2 else .35),dur=min(3,END-T(b,q)),fo=.03)
pc(T(14),'Percussion/gongHit_mf.wav',-15,.2,dur=7,fo=2); pc(T(15,2),'Percussion/gongscrape_mf.wav',-17,-.4,dur=5,fo=1.5); pc(T(16),'Percussion/bassdrum_rub2_v1.wav',-14,.3)
dry['elc'].add(T(16),filt(noise(END-T(16),9),'band',[900,9000])*np.linspace(0,1,int((END-T(16))*SR))[:,None]**2.6,G(-20)); pc(END-2.6,'Percussion/susCymb1-cresc-Short_v1.wav',-9,0,dur=2.6,fo=.01)
x=saw(np.geomspace(110,880,int(3.2*SR)),int(3.2*SR),0); dry['elc'].add(END-3.2,filt(np.repeat(x[:,None],2,1),'low',2600)*np.linspace(0,1,len(x))[:,None]**2.2,G(-26))
pc(END,D_+'bass/bdrum_fff_1.wav',-4,dur=1.5,fo=1.1); sub(END,31,.18,-9,.004,.5,gl=-9)

OFF=0
# ---- it is not his fault (bar 19), then the box again (20-22)
for q,n,g in [(.2,'D3',-14),(.2,'A3',-10),(1.2,'D4',-11),(2.2,'F4',-10)]: pn(19,q,n,g+2,0,5)
pd(19,.2,3.4,['D3','A3'],-31,520,1.0,1.8)
for t,n in zip(A_IN,['A3','D4','F4','E4','G4','A4']): key(t,n,-8.5,3.0)
for t,n in zip(A_DEL,['A4','G4','E4','F4','D4','A3']): damp(t,n)
for i,t in enumerate(A_IN2): key(t,'D4',-13-.3*i,1.0)
sub(A0+7.5,26,2.2,-23,.02,1.2); pd(20,.5,9,['A2'],-34,420,2,2)
# ---- the room, rain (23-26)
RM={23:(['D2','A2'],['D3','F3','A3','E4']),24:(['Bb1','F2'],['Bb2','D3','A3','C4']),25:(['G1','D2'],['G2','Bb2','F3','A3']),26:(['A1','E2'],['A2','D3','E3','G3'])}
for b,(lo,ar) in RM.items():
    pn(b,0,lo[0] if m(lo[0])>=33 else m(lo[0])+12,-12,0,4.5); 
    for i,k in enumerate((0,1,2,3,2,1)): pn(b,.5+i*.5,m(ar[k])+12,-17+(1.5 if k==3 else 0),0,2.6)
    pd(b,0,4,ar[1:3],-31,620,1.4,1.8); sub(T(b),m(lo[0]) if m(lo[0])<36 else m(lo[0])-12,2.8,-24,.4,.6)
for b,q,d,n in [(23,1,1,'A4'),(23,2,2,'F4'),(24,0,1.5,'E4'),(24,1.5,.5,'D4'),(24,2,2,'F4'),(25,0,1.5,'D4'),(25,1.5,.5,'C4'),(25,2,2,'Bb3'),(26,0,2,'A3'),(26,2,2,'E4')]: pn(b,q,n,-7.5,0,3.8); st('vla',b,q,d+.15,m(n) if m(n)<72 else m(n)-12,-21+(b-23)*.8,0,.25,.5,pan=.05)
sect(25,0,8.2,['D3','A3'],-26,0,2.0,1.2,False); 
# ---- a long list (27-28), then two questions
for i in range(12):
    n=['D3','D3','F3','D3','C3','C3','E3','C3','Bb2','Bb2','D3','A2'][i]; dry['str'].add(T(27,i*.5),I['pzC'].note(m(n),1.0,G(-14+(1.5 if i%4==0 else 0)),0,.001,.25),1,.3)
    for h in (0,.25): dry['str'].add(T(27,i*.5+h),I['spA'].note(m(n)+12,.22,G(-24+(1.5 if h==0 else 0)),0,.001,.1),1,-.25)
pd(27,0,6,['D3','A3'],-30,700,.6,.8)
ai(V0+5.36,('A4','D5'),-19); ai(V0+7.46,('D5','F5'),-17)
for t,n in zip(V_IN,['D4','D4','D4','D4','A3']): key(t,n,-10.5,1.8)
sub(V0+11.75,26,1.6,-22,.01,1.0)
# ---- keys nobody presses (31-34): one pattern, more and more hands
KY={31:['D2','A2','D3','F3'],32:['C2','G2','E3','G3'],33:['Bb1','F2','D3','F3'],34:['A1','E2','D3','E3']}
for b,ns in KY.items():
    k=b-31; r_=m(ns[0]) if m(ns[0])<36 else m(ns[0])-12
    for i in range(16):
        if k==0 and i%4!=0 and i%8!=3: continue
        if k==1 and i%2==1 and i%8!=3: continue
        n=[ns[1],ns[2],ns[3],ns[2],ns[1],ns[3],ns[2],ns[3]][i%8]; a=2.0 if i%4==0 else 0
        dry['str'].add(T(b,i*.25)+hum(.004),I['spC'].note(m(n)-(12 if m(n)>52 else 0),.3,G(-20+2.2*k+a),1 if k>1 else 0,.001,.1),1,.35); dry['str'].add(T(b,i*.25)+hum(.004),I['spA'].note(m(n)+12 if m(n)<55 else m(n),.26,G(-23+2.4*k+a),1 if k>1 else 0,.001,.1),1,-.2)
        if k>=2: dry['str'].add(T(b,i*.25)+hum(.004),I['spV'].note(m(n)+24 if m(n)<57 else m(n)+12,.24,G(-25+2.6*(k-1)+a),1,.001,.1),1,-.35)
        x=filt(noise(.05,i+b*77),'high',4200)*np.exp(-np.arange(int(.05*SR))/SR*95)[:,None]; dry['elc'].add(T(b,i*.25),x.astype(np.float32),G(-32+2.2*k+(3 if i%4==0 else 0)),.35 if i%2 else -.35)
    for q in ((0,),(0,2),(0,1.5,2,3.5),(0,.5,1,1.5,2,2.5,3,3.5))[k]: sub(T(b,q),r_,.34,-19+1.5*k,.005,.2); pc(T(b,q),GI+'mallet/EthnicLargeMallet_hit_%s_1.wav'%('mf' if k<2 else 'f'),-21+2.6*k,.2 if q%1 else -.15)
    sect(b,0,4.1,ns,-27+3.2*k,0 if k<2 else 1,.9 if k<2 else .3,.5); pd(b,0,4,ns[1:],-30+1.5*k,600+350*k,.8,.8)
    if k>=2: ch(b,0,4,ns[-2:],-25+2.5*(k-2),'o',.5,.6); st('tbn',b,0,3.9,m(ns[1])+12 if m(ns[1])<40 else ns[1],-19+2*(k-2),0,.5,.3); st('hn',b,0,3.9,m(ns[2]),-18+2*(k-2),1,.5,.3)
for b,q,d,n in [(32,0,2,'E4'),(32,2,2,'G4'),(33,0,2,'F4'),(33,2,2,'Bb4'),(34,0,2,'A4'),(34,2,1.9,'E5')]: st('vln',b,q,d+.1,n,-21+2.4*(b-32),0 if b<34 else 1,.15,.3)
pc(T(35)-1.75,'Percussion/susCymb1-cresc-Short_v1.wav',-13,0,dur=1.75,fo=.04); pc(T(35),D_+'bass/bdrum_fff_1.wav',-3,dur=2.2,fo=1.6); pc(T(35),'Percussion/cymbal-crash1_mf_rr1.wav',-14,.1,dur=2,fo=1.6)
# ---- what did you want to do, yourself? (35-36)
Q0=340/3; ai(Q0+.86,('D5','A5'),-15); pd(35,1.0,5.6,['D3','A3','E4'],-31,700,2.0,1.8)
key(Q0+3.9,'A3',-15,3); 

def humv(tag=''): y,_=sf.read('hum/hum_%s.flac'%tag,dtype='float32'); return y
dry['voc']=Bus(TT); dry['crd']=Bus(TT); dry['spk']=Bus(TT)
def voice(bus,y,t0,a,b,g,pan=0,fi=.02,fo=.05): # seconds a..b of the humming, starting at t0
    x=y[int(a*SR):int(b*SR)].copy(); q=int(fi*SR); x[:q]*=np.linspace(0,1,q); q=int(fo*SR); x[-q:]*=np.linspace(1,0,q); dry[bus].add(t0,np.repeat(x[:,None],2,1),G(g),pan)
HP=humv('phone'); HC=humv('clean'); CR=[humv('clean_%d'%i) for i in range(1,10)]
# ---- weeks of the same request (37-38): the little machine of the CV again, thinner each time
L0=120.0
for i in range(14):
    n=['D3','D3','F3','D3','C3','C3','E3','C3','Bb2','Bb2','D3','Bb2','A2','A2'][i]; f=1-i/26; dry['str'].add(T(37,i*.5)+hum(.004),I['pzC'].note(m(n),1.0,G(-15+(1.5 if i%4==0 else 0))*f,0,.001,.25),1,.3)
    for h_ in (0,.25): dry['str'].add(T(37,i*.5+h_),I['spA'].note(m(n)+12,.22,G(-26+(1.5 if h_==0 else 0))*f,0,.001,.1),1,-.25)
pd(37,0,7,['D3','A3'],-32,620,.8,1.0)
for t,ns in ((L0+.75,('A4','D5')),(L0+3.8,('A4','D5')),(L0+6.15,('G4','C5'))): ai(t,ns,-23)
# ---- a recording (39-43). nothing else in the room
H0=120+8.333; voice('spk',HP,H0,0,15.3,-9.5,.05,.02,.4)
pd(39.5,0,8,['D3','A3'],-37,420,3,2); ai(136.45,('F#5','A5'),-17); key(133.0,'D4',-17,2); 
pd(42,.4,5.4,['G2','D3','B3'],-32,700,1.6,1.2); key(138.72,'B3',-14,3); key(138.72,'G2' if m('G2')>=31 else 'G3',-17,3)
# ---- a hundred songs a minute (44-46.5): perfect, and dead
Z0=T(44); STOP=Z0+10*BT; r2=np.random.default_rng(12); PC=[2,4,6,9,11]; 
for i in range(40):
    b_=i/4; t=Z0+i*BT/4; nn=int(min(26,round(1.0*2**(b_*.52)))) if i%2==0 or b_>2 else 0
    if b_<1: nn=1 if i%2==0 else 0
    for j in range(nn):
        o=int(r2.integers(4,8)); x=12*o+int(PC[(i*3+j*2)%5]); g=-19-1.05*np.sqrt(nn)*1.6+(2 if i%4==0 else 0); w_=j%4
        if w_==0: dry['prc'].add(t,I['glk'].note(min(108,x+12),.9,G(g-4),0,.001,.3),1,float(r2.uniform(-.95,.95)))
        elif w_==1: dry['hrp'].add(t,I['harp'].note(x,.6,G(g+1),0,.001,.2),1,float(r2.uniform(-.95,.95)))
        elif w_==2: L=int(.16*SR); q=saw(440*2**((x-69)/12),L,0)*np.exp(-np.arange(L)/SR*26); dry['elc'].add(t,np.repeat(filt(q.astype(np.float32),'low',2600+350*b_)[:,None],2,1),G(g-6),float(r2.uniform(-.95,.95)))
        else: dry['str'].add(t,I['spV'].note(min(88,x),.2,G(g-3),1,.001,.08),1,float(r2.uniform(-.95,.95)))
    if b_>=3: x=filt(noise(.045,i+900),'high',6000)*np.exp(-np.arange(int(.045*SR))/SR*110)[:,None]; dry['elc'].add(t,x.astype(np.float32),G(-37+1.1*(b_-3)+(3 if i%4==0 else 0)),.4 if i%2 else -.4)
for k in range(2,10): sub(Z0+k*BT,26 if k%4<2 else 33,.34,-21+1.0*k,.004,.12); pc(Z0+k*BT,D_+'bass/bdrum_ff_1.wav',-25+1.6*k,dur=.35,fo=.2)
for n,g in (('D2',-27),('A2',-28),('E3',-29),('B3',-30)): dry['elc'].add(Z0+4*BT,filt(pad(m(n),6*BT-.02,G(g),2600,3.6,.03),'high',90)) 
dry['elc'].add(STOP-2.2,filt(noise(2.2,77),'band',[900,9000])*(np.linspace(0,1,int(2.2*SR))[:,None]**2.6),G(-27)); sub(STOP,30,.25,-15,.004,.7,gl=-7)
# ---- his; and what grows on it (47-51)
S0=T(47); voice('spk',HP,S0,0,3.62,-10.5,0,.03,.25); BL=3.45
x=HC.copy(); t_=np.arange(len(x))/SR; voice('voc',x*np.interp(t_,[0,3.2,3.9,20],[0,0,1,1]).astype(np.float32),S0,0,15.3,-12.5,0,.02,.3); voice('spk',HP*np.interp(t_,[0,3.3,7.5,20],[0,1,0,0]).astype(np.float32)[:len(HP)],S0,3.3,8.0,-12,0,.25,.2)
AC={48:(['A2','E3','A3','C#4','E4'],'C#3'),49:(['B2','F#3','B3','D4','F#4'],'B2'),50:(['G2','D3','G3','B3','D4'],'G2')}
for b,(u,bs) in AC.items():
    k=b-48
    if b==50:
        for i,z in enumerate([0,2,3,4]): pn(b,i*.5,u[z],-12+(2 if i==0 else 0),1,1.8)
        for i,n in enumerate(['A2','C#4','E4','G4']): pn(b,2+i*.5,n,-11.5+(2 if i==0 else 0),1,1.8)
    else:
        for i,z in enumerate([0,2,3,4,3,2,3,4]): pn(b,i*.5,u[z],-14.5+(2 if i==0 else 0)+1.0*k,0 if k<1 else 1,1.8)
    pn(b,0,bs,-14+k,0,3.4)
    if k>=0:
        for q in ((0,2),(0,1.5,2,3),(0,1,1.5,2,2.5,3,3.5))[k]: n=bs if (b<50 or q<2) else 'A2'; dry['str'].add(T(b,q)+hum(.006),I['pzC'].note(m(n),1.2,G(-14+k+(1.5 if q==0 else 0)),0,.001,.3),1,.32)
    if k>=1:
        ww=u if b<50 else u
        for i in range(8 if k==1 else 16): st_=.5 if k==1 else .25; z=u[[1,2,3,4,3,2,3,4][i%8]] if (b<50 or i*st_<2) else ['E3','A3','C#4','E4'][i%4]; hp(b,i*st_,m(z)+12,-20+k*1.2+(1.5 if i%4==0 else 0),1.4)
        for i in range(8): x=filt(noise(.07,i+b*31),'high',5200)*np.exp(-np.arange(int(.07*SR))/SR*(60 if i%2==0 else 38))[:,None]; dry['elc'].add(T(b,i*.5),x.astype(np.float32),G(-35+2*k+(2.5 if i%2 else 0)),.25 if i%2 else -.2)
    if k>=2: sect(50,0,2.05,['G2','D3','G3','B3','D4'],-21,0,.5,.3); sect(50,2,2.05,['A2','E3','A3','C#4','E4'],-19.5,0,.3,.5)
    if k>=1:
        for q in (0,2) if k==1 else (0,1.5,2,3,3.5): pc(T(b,q),GI+'mallet/EthnicLargeMallet_hit_mf_1.wav',-19+1.8*k,.1)
# every cut of the days is another draft: the first notes, tried on something else
FL=[2.45,3.35,4.05,4.70,5.25,5.70,6.12,6.50,6.87,7.22,7.57,7.92,8.27,8.62]; DR=['fl','harp','solo','glk','hn','pno','vla','harp','fl','glk','solo','pno','hn','glk']; HN={0:['A4','C#5','E5'],1:['F#4','B4','D5'],2:['G4','B4','D5'],3:['A4','C#5','E5']}
for i,fl in enumerate(FL):
    t=T(48)+fl; bar=(t-T(48))/(4*BT); ch3=HN[0 if bar<1 else 1 if bar<2 else 2 if bar<2.5 else 3]; gap=(FL[i+1]-fl) if i<13 else .5; ins=DR[i]
    for j,n in enumerate(ch3[:3 if gap>.6 else 2 if gap>.4 else 1]):
        x=m(n)+(12 if ins in('glk','fl') else 0); d_=max(.16,gap*.36); y=I[ins].note(x if ins!='hn' else x-12,d_,G({'glk':-25,'harp':-14,'pno':-13,'fl':-19,'solo':-20,'hn':-17,'vla':-19}[ins]),0,.01,.12); dry[{'glk':'prc','harp':'hrp','pno':'pno','fl':'wnd','solo':'str','hn':'brs','vla':'str'}[ins]].add(t+j*gap*.30,y,1,(-.45,.45)[i%2])
sub(T(49),35,2.6,-20,.05,.4); sub(T(50),31,1.4,-18,.05,.2); sub(T(50,2),33,1.4,-17,.05,.2)
# the held breath before it leaves the room (51)
sect(51,0,4.05,['A1','A2','E3','A3','D4'],-22,0,.3,.25); ch(51,0,4,['A3','E4'],-22,'o',1.2,.4); pd(51,0,4,['A2','E3','A3'],-25,1500,.4,.8)
for i in range(22): t=T(51)+.3+2.6*(i/22)**.9; dry['prc'].add(t,I['glk'].note(int(rng.choice([86,88,90,93,95,98])),1.8,G(-32+i*.15),0,.001,.6),1,float(rng.uniform(-.7,.7)))
for q,d,n in [(2.7,.5,'A4'),(3.2,.4,'B4'),(3.6,.45,'C#5')]: st('solo',51,q,d+.08,n,-15,1,.08,.2)
dry['prc'].add(T(51,.5),smp('Percussion/Timpani/Rolls/Timpani1_Roll_v3_rr1_Sum.wav',G(-14),dur=2.9,fi=2.2,fo=.05)); pc(T(52)-3.0,'Percussion/susCymb1-cresc-Median_v1.wav',-11,0,dur=3.1,fo=.1)
for i in range(12): hp(51,2+i/6,62+[0,2,4,7,9,11,12,14,16,19,21,23][i],-18+i*.6,1.6)
OFF=30
# ------------------------------------------------ 6. all of them (bars 22-25) D major, everyone
full={22:['D1','D2','A2','F#3','A3','D4','F#4'],23:['C#2','A2','E3','A3','C#4','E4'],24:['B1','F#2','D3','A3','B3','D4','F#4'],25:['G1','D2','B2','G3','B3','D4','G4']}
th=[(22,0,1,'A4'),(22,1,1,'D5'),(22,2,2,'F#5'),(23,0,1.5,'E5'),(23,1.5,.5,'F#5'),(23,2,1,'E5'),(23,3,1,'C#5'),(24,0,1,'D5'),(24,1,1,'F#5'),(24,2,2,'B5'),(25,0,1.5,'A5'),(25,1.5,.5,'G5'),(25,2,1,'F#5'),(25,3,1.05,'E5')]
for b,ns in full.items():
    if b<25: sect(b,0,4.1,ns,-12,1,.16,.6)
    else: sect(25,0,2.05,ns,-12,1,.16,.4); sect(25,2,2.05,['A1','E2','A2','E3','A3','C#4','E4','G4'],-11.5,1,.16,.6)
    ch(b,0,4 if b<25 else 2,ns[-3:],-15.5,'a',.35,1.0); 
    if b==25: ch(25,2,2,['A3','C#4','E4'],-15,'a',.35,1.2)
    lo=ns[0]; 
    for n in ns[:3]: st('hn' if m(n)>45 else 'tba',b,0,3.9 if b<25 else 1.95,m(n)+(12 if m(n)<34 else 0),-17,2,.14,.4)
    r=m(lo) if m(lo)<36 else m(lo)-12; 
    for q in (0,1.5,2,3.5) if b<25 else (0,1.5): sub(T(b,q),r,.5,-13.5,.008,.3)
    if b==25: sub(T(25,2),33,1.4,-13.5,.008,.4)
    A=[x for x in ns if m(x)>=50]; 
    for i in range(16): n=A[[0,1,2,3,2,1,2,3][i%8]%len(A)] if b<25 or i<8 else ['E3','A3','C#4','E4'][i%4]; hp(b,i*.25,m(n)+12,-16.5+(2 if i%4==0 else 0),1.3); dry['str'].add(T(b,i*.25)+hum(.006),I['spV'].note(m(n)+12,.28,G(-20+(2 if i%4==0 else 0)),1,.001,.12),1,.25); dry['str'].add(T(b,i*.25)+hum(.006),I['spC'].note(m(n)-12 if m(n)>52 else m(n),.3,G(-17+(2.5 if i%4==0 else 0)),1,.001,.12),1,-.3)
    for q,gg in ((0,-7),(1.5,-12),(2,-9),(3,-12),(3.5,-11)): pc(T(b,q),GI+'mallet/EthnicLargeMallet_hit_ff_%d.wav'%(1+int(q*2)%2),gg-3,.2 if q%1 else -.2)
    pc(T(b),D_+'bass/bdrum_ff_1.wav',-9)
for b,q,d,n in th:
    x=m(n)
    for o,g,pan,lay in ((0,-9.5,-.35,1),(12,-14,-.2,1),(0,-12,.28,0)): st('vln',b,q,d+.14,x+o if x+o<=90 else x,g,lay,.07,.32,pan=pan,det=3 if pan>0 else 0)
    for k in range(3): st('hn',b,q,d+.1,x-12,-12.5,2 if k else 1,.06,.32,pan=[-.4,-.15,.1][k],det=[-5,4,0][k])
    ch(b,q,d,[x if x<79 else x-12],-19,'a',.12,.5); st('solo',b,q,d+.1,x+12 if x<74 else x,-19,1,.08,.3)
    if d>=1: dry['prc'].add(T(b,q),I['glk'].note(x+12 if x+12<=108 else x,2.4,G(-24),0,.001,.7),1,.35)
pc(T(22),'Percussion/cymbal-crash1_ff_rr1.wav',-9,-.2,fo=1.5); pc(T(24),'Percussion/cymbal-crash1_mf_rr2.wav',-14,.25,fo=1.5); pc(T(22),D_+'bass/bdrum_fff_2.wav',-5); pc(T(25,3)-1.4,'Percussion/susCymb1-cresc-Short_v1.wav',-17,0,dur=2.2,fo=.2)
for q in (0,2,4,6,8,10,12,14): dry['prc'].add(T(22,q),smp('Percussion/Timpani/Timpani%d_Hit_v3_rr1_Sum.wav'%(2 if q%4==0 else 3),G(-15)))


OFF=0
# the whole building hums it with him (52-55)
voice('voc',HC,T(52),0,15.3,-9.0,0,.02,.5)
for i,y in enumerate(CR): late=.0 if i%3==0 else .02*i/3; a0=0 if i<3 else (2*4*BT-.35 if i<6 else 4*4*BT*0+0); voice('crd',y,T(52)+late+a0,a0,15.3,(-14 if i<4 else -15.5)+(1.5 if i>=3 else 0),[-.75,.7,-.4,.45,-.95,.9,-.25,.25,.6][i],.25,.6)
# ---- over the city (56-58): the chord it was all for, and what it does not solve
ns=['D1','D2','A2','F#3','A3','D4','F#4','A4']; sect(56,0,3.6,ns,-11.5,1,.12,1.8); ch(56,0,3.2,['D4','F#4','A4'],-15,'a',.25,2.4); pd(56,0,4,['D3','A3','F#4'],-23,1700,.3,2.6); sub(T(56),26,3.2,-12.5,.01,1.2)
for n in ('D3','A3','D4','F#4'): st('hn' if m(n)>52 else 'tba',56,0,3.4,n,-14.5,2,.08,1.4)
for q,d,n in [(0,1,'A4'),(1,1,'D5'),(2,2.2,'F#5')]: st('vln',56,q,d+.12,m(n),-11,1,.08,.9); st('vln',56,q,d+.12,m(n)+12,-14.5,1,.08,.9,pan=.2); [st('hn',56,q,d+.1,m(n)-12,-13.5,2,.06,.7,pan=p) for p in (-.35,-.05)]
for i in range(14): hp(56,i*.25,[50,57,62,66,69,74,78,81,86,81,78,74,69,66][i]+12 if i>1 else 62,-17,2)
pc(T(56),'Percussion/cymbal-crash1_ff_rr1.wav',-9,.1,fo=2); pc(T(56),D_+'bass/bdrum_fff_2.wav',-5); dry['prc'].add(T(56),smp('Percussion/Timpani/Timpani2_Hit_v3_rr1_Sum.wav',G(-13)))
sect(57,0,4.15,['B1','F#2','D3','F#3','B3'],-19,0,1.0,1.2); sect(58,0,3.5,['G1','D2','B2','G3','A3'],-20.5,0,1.0,1.6); sub(T(57),35-12 if False else 35,3,-19,.4,.6); sub(T(58),31,2.6,-19,.4,1.0); pd(57,0,7.4,['D3','F#3','A3'],-28,900,1.2,1.6)
for b,x_,g in ((57,['D1','Eb2'],-25),(58,['D1','Eb2','Ab2'],-23.5)): # the dark thing still hums its own note
    for n in x_: st('tbn' if m(n)>=36 else 'tba',b,0,3.7,m(n)+12 if m(n)<34 else n,g,0,1.4,1.0)
for b,q,d,n in [(57,0,1.5,'D5'),(57,1.5,.5,'C#5'),(57,2,2,'B4'),(58,0,1.5,'A4'),(58,1.5,.5,'B4'),(58,2,1.8,'D5')]: st('solo',b,q,d+.14,n,-15,0,.14,.6)
# ---- the nineteenth version, out of a small speaker (59-62)
K0=T(59)
for n,g in (('D3',-13),('A3',-14),('D4',-12),('F#4',-10),('A4',-13)): _p=I['pno'].note(m(n),2.6,G(g),0,.002,.8); dry['spk'].add(K0+.02,_p,1,0)
voice('spk',HC,K0-.25,13.05,15.2,-13.5,0,.25,.4)
key(K0+2.45,'A3',-15,2.2); ai(K0+5.12,('A4','D5'),-17); pd(60,3.0,7.0,['D3','A3'],-34,560,2,2)
for t,n,g in ((K0+7.7,'F#4',-9),(K0+8.08,'A4',-8.5),(K0+8.54,'D4',-10)): key(t,n,g,4.2)
t=K0+10.47
for n,g in (('D2',-12),('A2',-13),('F#3',-12),('A3',-13),('D4',-12),('F#4',-13)): key(t,n,g,5)
b_=1+t/(4*BT); sect(b_,0,3.3,['D2','A2','F#3','A3','D4'],-24,0,.8,1.2); pd(b_,0,3.2,['D3','A3','F#4'],-28,1100,.6,1.6)
# ---- me; and him, passing through (63-65)
for b,ns in {63:['G1','D2','B2','F#3','A3'],64:['D2','A2','E3','F#3','A3'],65:['A1','E2','B2','D3','E3']}.items():
    pd(b,0,4,ns[1:],-26,1500,1.0,2.0); sub(T(b),m(ns[0]) if m(ns[0])<36 else m(ns[0])-12,3.0,-23,.5,.7); ch(b,0,4,ns[-2:],-29,'u',1.2,1.6)
    for i in range(8): dry['prc'].add(T(b,i*.5),I['glk'].note(m(ns[2+[0,1,2,1,0,2,1,2][i]])+24,2.2,G(-31+(2 if i==0 else 0)),0,.001,.7),1,(-.6,.6)[i%2]); hp(b,i*.5,m(ns[1+[0,1,2,3,2,3,1,2][i]])+12,-22+(1.5 if i==0 else 0),2)
voice('voc',HC,T(63.5),0,6.55,-9.5,-.1,.03,.35); voice('crd',HC,T(63.5),0,6.55,-20,.3,.03,.35)
for q,d,n in [(0,2,'D5'),(2,2,'C#5'),(4,2,'B4'),(6,3.4,'A4')]: st('solo',64,q,d+.14,n,-22,0,.3,.8)
# ---- your turn (66-70)
E0=T(66); pd(66,.3,8.4,['A2','E3'],-34,460,1.6,1.6); sub(E0+.1,26,3.0,-25,.6,1.2)
ai(E0+5.25,('F#5','A5'),-15); key(E0+5.25,'D4',-17,3)
for i,n in enumerate(('A3','D4','E4','F#4')): key(E0+7.7+[0,.27,.60,.90][i],n,-8.5,3.2)
damp(E0+10.2,'F#4',-22)
for i,n in enumerate(('E4','D4','A3')): damp(E0+11.0+[0,.42,.82][i],n,-10)
t=E0+12.3; b_=1+t/(4*BT)
for n,g in (('D2',-11),('A2',-12),('F#3',-11),('A3',-12),('D4',-10),('F#4',-10)): key(t,n,g,6)
sect(b_,0,6.6,['D2','A2','F#3','A3','D4'],-19,0,.8,2.4); pd(b_,0,6.4,['D3','A3','F#4'],-25.5,1100,.8,2.4); ch(b_,0,6.0,['D4','F#4'],-26,'o',1.0,2.4); sub(t,26,4.8,-19,.1,1.8); pn(b_+5/4,0,'A5',-13,0,5)
for q,n,g in [(1,'A4',-10),(2,'D5',-9.5),(3,'F#5',-10)]: pn(b_+q/4,0,n,g,0,5)
voice('voc',HC,t+BT,0,3.30,-13,0,.05,.5)
for j,n in enumerate(('D5','A5','D6')): dry['prc'].add(t+.09*j,I['glk'].note(m(n)+12 if m(n)<80 else m(n),3,G(-25-2*j),0,.001,.9),1,.2-.2*j); dry['hrp'].add(t+.09*j,I['harp'].note(m(n),3,G(-14-j),0,.001,.9),1,-.2)
np.savez('../build/dry.npz',**{k:v.b for k,v in dry.items()})
print({k:round(float(np.abs(v.b).max()),2) for k,v in dry.items()})
