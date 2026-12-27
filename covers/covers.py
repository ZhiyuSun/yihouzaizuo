# the three covers, in every size the four platforms ask for
# needs build/film and Google Chrome or Chromium (CHROME=path if it is somewhere else); writes to build/covers
import io,os,glob,shutil,subprocess
from PIL import Image
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); R=HERE+'/../build/covers'
CHROME=os.environ.get('CHROME') or next((p for p in map(shutil.which,('google-chrome','chromium','chromium-browser')) if p),None)
SZ={'16x9':(1920,1080),'4x3':(1440,1080),'6x7':(1080,1260),'3x4':(1080,1440)}
FILES={'cover_bilibili_1920x1080':'16x9','cover_bilibili_1440x1080':'4x3','cover_shipinhao_1080x1260':'6x7','cover_shipinhao_1920x1080':'16x9','cover_xiaohongshu_1080x1440':'3x4','cover_douyin_1080x1440':'3x4','cover_douyin_1920x1080':'16x9'}
HEAD='''<meta charset=utf-8><style>*{box-sizing:border-box;margin:0}body{width:var(--w);height:var(--h);overflow:hidden;position:relative;font-family:"Noto Sans CJK SC"}.c{position:absolute;left:0;right:0;text-align:center;white-space:nowrap}</style>'''
def song(k,W,H):
    p=H>W; f={'16x9':138,'4x3':122,'6x7':136,'3x4':150}[k]; t={'16x9':.115,'4x3':.115,'6x7':.105,'3x4':.115}[k]*H; q={'16x9':50,'4x3':48,'6x7':46,'3x4':50}[k]
    L=[('我一分钟能写一百首歌','#fff6e6'),('没有一首是我想写的','#ffc46b')]
    if p: L=[('我一分钟写一百首歌','#fff6e6'),('没有一首是我想写的','#ffc46b')]; f=109
    body=''.join(f'<div class="l" style="color:{c}">{x}</div>' for x,c in L)
    return f'''<style>body{{background:url(song_{k}.png) 50% 0%/{'106%' if p else '115%'}}}.v{{position:absolute;inset:0;background:linear-gradient(rgba(5,7,14,.88),rgba(5,7,14,.66) {'34%' if not p else '30%'},transparent {'56%' if not p else '50%'})}}.x{{position:absolute;left:0;right:0;top:{t}px;text-align:center;white-space:nowrap}}.l{{font:900 {f}px/1.2 "Noto Serif CJK SC";letter-spacing:.02em;text-shadow:0 4px 26px rgba(0,0,0,.9),0 0 5px rgba(0,0,0,.7)}}.n{{position:absolute;left:0;right:0;text-align:center;top:{H*.035:.0f}px;font:700 {q}px/1 "Noto Serif CJK SC";color:#e9d2a8;letter-spacing:.12em;text-shadow:0 0 12px #000}}</style><div class=v></div><div class=n>《以后再做》</div><div class=x>{body}</div>'''
def box(k,W,H):
    p=H>W; f={'16x9':300,'4x3':262,'6x7':212,'3x4':214}[k]; top={'16x9':.235,'4x3':.255,'6x7':.27,'3x4':.29}[k]*H; q={'16x9':66,'4x3':62,'6x7':62,'3x4':66}[k]
    return f'''<style>body{{background:radial-gradient(ellipse 80% 60% at 50% 40%,#10151f,#04060a)}}.i{{position:absolute;left:50%;transform:translateX(-50%);top:{top}px;display:flex;align-items:center;padding:{f*.24:.0f}px {f*.30:.0f}px;border-radius:{f*.26:.0f}px;background:#121824;border:3px solid #2c3850;box-shadow:0 30px 90px rgba(0,0,0,.6);white-space:nowrap}}.a{{font:900 {f}px/1.16 "Noto Sans CJK SC";color:#8b95a8;background:#27406e}}.b{{font:900 {f}px/1.16 "Noto Sans CJK SC";color:#ffc873;text-shadow:0 0 {f*.22:.0f}px rgba(255,170,70,.55)}}.u{{width:{f*.05:.0f}px;height:{f*1.08:.0f}px;background:#ffb45c;margin:0 {f*.05:.0f}px;box-shadow:0 0 30px #ff9d3c}}.t{{top:{top+f*2.05:.0f}px;font:700 {q}px/1.45 "Noto Sans CJK SC";color:#dfe5ef;letter-spacing:.03em}}.t b{{color:#ffc873}}</style><div class=i><span class=a>以后再</span><span class=u></span><span class=b>做</span></div><div class="c t">{"一部由 AI 来讲的短片"}</div>'''
def chat(k,W,H):
    p=H>W; f={'16x9':196,'4x3':158,'6x7':206,'3x4':206}[k]; pad={'16x9':170,'4x3':84,'6x7':70,'3x4':70}[k]; lab={'16x9':52,'4x3':50,'6x7':48,'3x4':52}[k]; t={'16x9':.075,'4x3':.10,'6x7':.06,'3x4':.075}[k]*H; f2={'16x9':150,'4x3':140,'6x7':118,'3x4':122}[k]; g={'16x9':64,'4x3':90,'6x7':56,'3x4':120}[k]
    ls=['我是不是','没用了'] if p else ['我是不是没用了']; car='<i></i>'
    L=''.join(f'<div class=x><span>{x}</span>{car if j==len(ls)-1 else ""}</div>' for j,x in enumerate(ls))
    return f'''<style>body{{background:#dfe6ee}}.w{{position:absolute;left:{pad}px;right:{pad}px;top:{t}px}}.h{{display:flex;justify-content:space-between;align-items:center;margin-bottom:{lab*.6:.0f}px}}.t{{font:900 {lab*1.05:.0f}px/1 "Noto Serif CJK SC";color:#1c2733;margin-right:-.4em}}.l{{font:700 {lab}px/1 "Noto Sans CJK SC";color:#526172}}
.i{{background:#fff;border-radius:{f*.24:.0f}px;padding:{f*.24:.0f}px {f*.26:.0f}px;box-shadow:0 {f*.06:.0f}px {f*.24:.0f}px rgba(40,60,90,.17);margin-bottom:{g}px;white-space:nowrap}}.x{{display:flex;align-items:center;height:{f*1.17:.0f}px}}.x span{{display:block;font:900 {f}px/{f*1.17:.0f}px "Noto Sans CJK SC";height:{f*1.17:.0f}px;color:#1c2733;background:#ffcfc4;padding:0 {f*.05:.0f}px}}.x span b{{position:relative}}.x i{{width:{f*.065:.0f}px;height:{f*1.08:.0f}px;background:#e5482d;margin-left:{f*.07:.0f}px}}
.r{{text-align:right}}.r .l{{margin-bottom:{lab*.55:.0f}px}}.m{{display:inline-block;background:#1f6bff;color:#fff;font:700 {f2}px/1.12 "Noto Sans CJK SC";padding:{f2*.24:.0f}px {f2*.36:.0f}px {f2*.28:.0f}px;border-radius:{f2*.36:.0f}px {f2*.36:.0f}px {f2*.08:.0f}px {f2*.36:.0f}px;white-space:nowrap}}</style>
<div class=w><div class=h><div class=l>他打了一行字，又删掉了</div><div class=t>《以后再做》</div></div><div class=i>{L}</div><div class=r><div class=l>最后发出去的是</div><div class=m>帮我改一下简历</div></div></div>'''
os.makedirs(R,exist_ok=True)
for k,(w,h) in SZ.items(): # the picture behind cover A comes straight from the renderer
    subprocess.run([HERE+'/../build/film',str(w),str(h),'list','172.2' if h>w else '172.1',R+'/_s'],cwd=HERE+'/../src',check=True,stderr=subprocess.DEVNULL); f=glob.glob(R+'/_s_*.ppm')[0]; Image.open(f).save(f'{R}/song_{k}.png'); os.remove(f)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox','--allow-file-access-from-files'])
    for n,draw in {'A_窗外的歌':song,'B_输入框':box,'C_对话框':chat}.items():
        os.makedirs(f'{R}/{n}',exist_ok=True); im={}
        for k,(W,H) in SZ.items():
            h=f'{R}/_t.html'; open(h,'w').write(HEAD+f'<style>:root{{--w:{W}px;--h:{H}px}}</style><body>'+draw(k,W,H)); pg=b.new_page(viewport={'width':W,'height':H}); pg.goto('file://'+h); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250); im[k]=Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); pg.close()
        for f,k in FILES.items(): im[k].save(f'{R}/{n}/{f}.jpg',quality=95,subsampling=0)
    b.close()
for f in glob.glob(R+'/song_*.png')+[R+'/_t.html']: os.remove(f)
print('build/covers')
