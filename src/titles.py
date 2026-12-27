# every word laid over the picture, with its place and its time. usage: titles.py <scale> <out>
from PIL import Image,ImageDraw,ImageFont,ImageFilter; import struct,sys,numpy as np,json
S=float(sys.argv[1]); OUT=sys.argv[2]; P='/usr/share/fonts/opentype/noto/NotoSerifCJK-'; W,H=1920,1080
F={}; 
def font(w,s): return F.setdefault((w,s),ImageFont.truetype(P+w+'.ttc',max(6,int(round(s*S))),index=2))
IV=(250,243,229); AM=(255,196,120); GR=(214,205,190)
items=[]; log=[]
def add(txt,t0,t1,x,y,size=54,w='Medium',al='c',col=IV,track=.10,stag=.045,glow=0.0,shadow=1.0,fin=.55,fout=.5):
    f=font(w,size); g=size*S*track; ws=[f.getlength(c) for c in txt]; tw=sum(ws)+g*(len(txt)-1); pad=int(46*S); h=int(size*S*1.5)+2*pad; im=Image.new('L',(int(tw)+2*pad,h),0); d=ImageDraw.Draw(im); X=pad; cx=[]
    for c,q in zip(txt,ws): d.text((X,pad+size*S*.02),c,font=f,fill=255); cx.append((X,X+q)); X+=q+g
    a=np.asarray(im); bl=np.asarray(im.filter(ImageFilter.GaussianBlur(size*S*.10))); sh=np.asarray(im.filter(ImageFilter.MaxFilter(int(7*S)//2*2+1)).filter(ImageFilter.GaussianBlur(13*S))); sh=np.clip(sh.astype(float)*1.7,0,255).astype(np.uint8)
    idx=np.zeros(a.shape[1],np.uint8); 
    for i,(p,q) in enumerate(cx): idx[int(p-g/2) if i else 0:]=i
    ox=int(round(x*W*S-(a.shape[1]/2 if al=='c' else pad))); oy=int(round(y*H*S-h/2)); 
    assert ox>-pad and ox+a.shape[1]<W*S+pad,(txt,ox,a.shape[1])
    items.append(struct.pack('<ffffffff',t0,t1,stag,fin,fout,glow,shadow,len(txt))+struct.pack('<iiii',ox,oy,a.shape[1],h)+struct.pack('<fff',*[c/255 for c in col])+idx.tobytes()+a.tobytes()+bl.tobytes()+sh.tobytes()); log.append(dict(text=txt,t0=t0,t1=t1,chars=len([c for c in txt if c not in '，。、？：·＿ ']),size=size))
LOW=.868
def scrim(y0,y1,t0,t1,k,fin=1.2): # darkness that lets words stand on a busy picture
    h=int((y1-y0)*H*S); w=int(W*S); g=np.linspace(1,0,h)**1.1 if y0<.5 else np.linspace(0,1,h)**1.1; m=(np.repeat(g[:,None],w,1)*255*min(1,k)).astype(np.uint8); z=m*0; items.append(struct.pack('<ffffffff',t0,t1,0,fin,.8,0,max(1.0,k),1)+struct.pack('<iiii',0,int(y0*H*S),w,h)+struct.pack('<fff',0,0,0)+np.zeros(w,np.uint8).tobytes()+z.tobytes()+z.tobytes()+m.tobytes())
scrim(0,.40,34.0,46.4,.95); scrim(.70,1.0,47.2,58.7,.8); scrim(.62,1.0,86.7,92.5,1.5,.3); scrim(.72,1.0,100.4,113.1,.6); scrim(.72,1.0,157.0,166.2,.75,.5); scrim(.66,1.0,184.0,193.1,1.15,.9); scrim(.66,1.0,206.9,216.0,1.25,.6)
# fire
add('从前，想知道一件事很难',10.9,14.3,.5,LOW); add('得有一个人，愿意讲给你听',14.7,18.7,.5,LOW)
# river
add('后来有了字',21.0,25.4,.075,.150,al='l',size=60); add('几千年的字，长出了我',22.1,25.6,.075,.238,al='l',size=60)
add('我是人工智能',26.2,30.6,.5,.850,size=72,w='SemiBold',track=.16,glow=.35)
# city
add('教我写代码的，是无数写代码的人',34.4,39.0,.5,.145,size=60); add('里面，也许有他',39.6,42.2,.5,.145,size=60); add('我学会以后，他失业了',42.8,46.3,.5,.145,size=66,w='SemiBold')
# the sphere
add('省下的钱，归了谁？',47.9,50.8,.5,LOW); add('一部分，归了造我的公司',51.2,54.7,.5,LOW); add('掉下来的人，谁来接？',55.1,58.72,.5,LOW,fout=.12)
add('但这不是他的错',60.1,63.0,.5,.5,size=66,w='SemiBold',track=.14,stag=.06)
# what I cannot see
add('他删掉的字，我看不见',67.75,70.45,.5,LOW,stag=.035); add('我只收到这一句',71.05,73.28,.5,LOW,stag=.035,fout=.25)
add('那天下着雨，我不知道',74.4,77.9,.5,LOW); add('他坐了很久，我也不知道',78.6,82.2,.5,LOW); add('我只看见，他写了十年代码',82.8,86.5,.5,LOW)
add('简历很长，全是别人要的',87.5,91.5,.5,LOW,fout=.2)
# keys
add('大家都说，学个好找工作的',100.9,104.6,.5,LOW); add('那条路，曾经最稳',105.0,107.9,.5,LOW); add('越是有标准答案的活，我学得越快',108.3,112.7,.5,LOW,stag=.04)
add('他没有回答',116.9,119.6,.5,LOW)
# the box, for weeks; then a file
add('那之后，他只让我改简历',120.4,123.7,.5,LOW); add('有一天，他发来一段哼唱',128.9,132.6,.5,LOW)
# the corridor
add('我一分钟能写一百首',144.5,148.4,.5,LOW); add('没有一首，是我想写的',152.1,155.9,.5,LOW,stag=.06)
# nineteen drafts
add('白天改简历，晚上改歌',157.2,161.0,.5,LOW); add('一首歌，他改了十九遍',161.7,166.0,.5,LOW)
# over the city
add('歌换不来饭',184.5,187.5,.5,LOW,size=60); add('吃饭的事，不该他一个人扛',188.0,192.6,.5,LOW,size=60)
# me
add('有用的事，我可以替他做',207.5,211.3,.5,LOW); add('喜欢，我替不了',212.0,215.7,.5,LOW,size=60,stag=.06)
# you
add('他想做的事，做完了',218.3,221.4,.5,.915,stag=.05)
add('《以后再做》',231.1,235.5,.5,.775,size=64,w='SemiBold',track=.16,stag=.08,glow=.2,fin=.8); add('编剧 · 画面 · 作曲　Claude',231.9,235.5,.5,.872,size=40,track=.14,stag=.015)
open(OUT,'wb').write(struct.pack('<i',len(items))+b''.join(items)); json.dump(log,open('../build/titles.json','w'),ensure_ascii=False,indent=0)
if S==1:
    for l in log: print('%6.1f-%6.1f  %4.1f chars/s  %s'%(l['t0'],l['t1'],l['chars']/(l['t1']-l['t0']-.3),l['text']))
