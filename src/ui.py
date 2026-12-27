# every word and icon that lives inside a screen in the film, as small bitmaps at the screen's own resolution
from PIL import Image,ImageDraw,ImageFont; import numpy as np,struct
P='/usr/share/fonts/opentype/noto/NotoSansCJK-'
T=[('T1','我是不是没用了',26,'Medium'),('T2','我还能做什么',26,'Medium'),('T3','帮我改一下简历',26,'Medium'),('PH','想问点什么',26,'Regular'),
('A1','改好了。',22,'Medium'),('A2','你当年，为什么学这个？',22,'Medium'),('T4','好找工作。',26,'Medium'),('A3','有没有一直想做，还没做的事？',22,'Medium'),
('C0','个人简历',24,'Bold'),('C1','求职意向：后端开发工程师',15,'Medium'),('C2','工作经验：10 年',15,'Medium'),('C3','专业技能',18,'Bold'),
('C4','熟练掌握 Java，了解 JVM 调优',15,'Regular'),('C5','精通 Spring 全家桶',15,'Regular'),('C6','熟悉 MySQL、Redis、Kafka',15,'Regular'),('C7','熟练使用 Linux、Docker、K8s',15,'Regular'),('C8','参与过大型分布式系统建设',15,'Regular'),('C9','自我评价',18,'Bold'),('C10','学习能力强，抗压能力强',15,'Regular'),('C11','能适应快节奏，接受加班',15,'Regular'),('C12','服从安排',15,'Regular'),
('F1','以后再做.m4a',14,'Medium'),('F2','0:14',12,'Regular'),('F3','以后再做_第19版.mp3',14,'Medium'),('F4','3:21',12,'Regular'),
('G1','简历再改一版。',22,'Medium'),('G2','这个岗位，我合适吗？',22,'Medium'),('G3','他们说不招了。',22,'Medium'),('G4','再改一版。',22,'Medium'),('G5','年龄能不写吗？',22,'Medium'),
('S1','星期三 02:14',12,'Regular'),('S2','星期五 01:40',12,'Regular'),('S3','星期一 03:05',12,'Regular'),('S4','星期六 23:26',12,'Regular'),
('Q1','能做成歌吗？',22,'Medium'),('Q2','能。',22,'Medium'),('Q3','以前上班，哪有空弄这个。',22,'Medium'),
('L1','你觉得好听吗？',22,'Medium'),('L2','我说不准。你喜欢吗？',22,'Medium'),('L3','喜欢。',26,'Medium'),('L4','你呢？',22,'Medium'),('L5','以后再做',26,'Medium')]
ids=[];f=open('../build/ui.bin','wb'); f.write(struct.pack('<i',len(T)))
for k,s,z,w in T:
    F=ImageFont.truetype(P+w+'.ttc',z,index=2); xs=[0]; 
    for i in range(len(s)): xs.append(int(round(F.getlength(s[:i+1]))))
    W=xs[-1]+4; H=int(z*1.5); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); d.text((1,int(z*.02)),s,font=F,fill=255); f.write(struct.pack('<iii',W,H,len(s))+np.array(xs,np.int32).tobytes()+np.asarray(im).tobytes()); ids.append(k)
f.close(); open('ui_ids.h','w').write('enum{ '+','.join('U_'+k for k in ids)+' };\n'); print(len(ids))
