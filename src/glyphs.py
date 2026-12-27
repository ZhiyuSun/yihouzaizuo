# glyph atlas: real sentences (all long in the public domain), many scripts, 6 blur levels
from PIL import Image,ImageDraw,ImageFont,ImageFilter,features
import numpy as np, struct
print('raqm',features.check('raqm'))
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc'; import subprocess
FS=subprocess.check_output("fc-list | grep -i FreeSerif.ttf | head -1 | cut -d: -f1",shell=True,text=True).strip()
DJ=subprocess.check_output("fc-list | grep 'DejaVuSans.ttf' | head -1 | cut -d: -f1",shell=True,text=True).strip()
lines=["关关雎鸠在河之洲窈窕淑女君子好逑","逝者如斯夫不舍昼夜","路漫漫其修远兮吾将上下而求索","海内存知己天涯若比邻","天行健君子以自强不息","明月几时有把酒问青天","独在异乡为异客每逢佳节倍思亲","慈母手中线游子身上衣","己所不欲勿施于人","前人种树后人乘凉","星星之火可以燎原","安得广厦千万间大庇天下寒士俱欢颜",
"春眠不觉晓处处闻啼鸟夜来风雨声花落知多少","四海之内皆兄弟也","落霞与孤鹜齐飞秋水共长天一色","人生自古谁无死留取丹心照汗青",
"To be, or not to be, that is the question","We hold these truths to be self-evident","Cogito ergo sum","E pur si muove","Eppur si muove Galileo","Liberté Égalité Fraternité","Alle Menschen werden Brüder","Es werde Licht","I have a question","Dear mother, I am well","Once upon a time","Good night, sleep tight",
"Все счастливые семьи похожи друг на друга","Мир труд май","Γνῶθι σεαυτόν","πάντα ῥεῖ","Ἐν ἀρχῇ ἦν ὁ Λόγος","いろはにほへとちりぬるを","春はあけぼの","古池や蛙飛びこむ水の音","나랏말싸미듕귁에달아","사랑합니다","בראשית ברא אלהים","ສະບາຍດີ","สวัสดีชาวโลก","გამარჯობა","Բարեւ աշխարհ","ሰላም ለዓለም",
"E=mc² ∇·B=0 a²+b²=c²","∫f(x)dx ∑∞ π≈3.14159 √2","0110100001101001","妈妈我到家了","你吃饭了吗","对不起我爱你","明天见","别怕有我在","谢谢你一直都在","等你回来","早点睡","生日快乐","路上小心"]
words=["سلام","نور","حب","प्रेम","नमस्ते","शान्ति","বন্ধু","அன்பு"] if features.check('raqm') else []
T=128; G=70; SIG=[0,1.6,3.2,6.4,12,20]
def font(ch,sz):
    o=ord(ch)
    if o>=0x2E80 and o<0xD7FF: return ImageFont.truetype(SER,sz,index=2 if o<0xAC00 or True else 0)
    return ImageFont.truetype(FS,int(sz*1.18))
gl={}; tiles=[]
def add(key,txt,f):
    im=Image.new('L',(T,T),0); d=ImageDraw.Draw(im); bb=d.textbbox((0,0),txt,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]
    if w<=0 or h<=0: return None
    asc=f.getmetrics()[0]; d.text((T/2-w/2-bb[0], T/2-(bb[1]+bb[3])/2 if ord(txt[0])>0x2E80 else T/2-asc*0.62),txt,font=f,fill=255); gl[key]=len(tiles)
    a=[np.asarray(im if s==0 else im.filter(ImageFilter.GaussianBlur(s)),dtype=np.uint8) for s in SIG]; tiles.append(np.stack(a)); return gl[key]
import unicodedata
from fontTools.ttLib import TTFont
CM={FS:set(TTFont(FS).getBestCmap()),SER:set(TTFont(SER,fontNumber=2).getBestCmap())}
has=lambda ch: ord(ch) in CM[SER if (0x2E80<=ord(ch)<0xD7FF) else FS]
seqs=[]
for L in lines:
    q=[]
    for ch in L:
        if ch==' ': q.append(-1); continue
        if unicodedata.combining(ch) or unicodedata.category(ch) in('Mn','Mc','Me'): continue
        if not has(ch): print('missing',ch,hex(ord(ch))); continue
        if ch not in gl:
            f=font(ch,G)
            if add(ch,ch,f) is None: continue
        q.append(gl[ch])
    if any(x>=0 for x in q): seqs.append(q)
for w in [w for w in words if all(has(c) for c in w)]:
    ff=ImageFont.truetype(FS,G); bb=ff.getbbox(w); sz=int(G*min(1.0,(T*0.72)/max(1,bb[2]-bb[0]))); add(w,w,ImageFont.truetype(FS,sz)); seqs.append([gl[w],-1,-1])
print(len(tiles),'glyphs',len(seqs),'lines')
with open('../build/glyphs.bin','wb') as f:
    f.write(struct.pack('<iii',len(tiles),len(SIG),T)); f.write(np.stack(tiles).tobytes()); f.write(struct.pack('<i',len(seqs)))
    for q in seqs: f.write(struct.pack('<i',len(q))); f.write(np.array(q,dtype=np.int32).tobytes())
