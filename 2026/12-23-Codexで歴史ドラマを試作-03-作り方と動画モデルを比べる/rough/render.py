"""Run from this directory with python3 render.py. Needs Pillow, macOS fonts and ffmpeg."""
from pathlib import Path as P
from PIL import Image,ImageFont,ImageDraw
import os,subprocess as sp,tempfile,concurrent.futures as cf,json,re
tmp=tempfile.TemporaryDirectory()
out=P(tmp.name)
fonts=P('/System/Library/Fonts')
serif=next(fonts.glob('*明朝*ProN.ttc'))
sans=next(fonts.glob('*角*W3.ttc'))
root=next(P('../..').glob('12-22-*02-史料*/assets/cast'))
cast={'elder':'takatoshi','pair':'pair','clerk':'seikichi-solo','family':'okinu-oharu','young':'takatomi'}
ink='#102633';cream='#fcf3dd';gold='#e4b773';faint='#91b7bd'
def letters(i,tag,caption):
 card=tag.startswith('!')
 im=Image.new('RGBA',(1280,720),ink if card else (0,0,0,0));d=ImageDraw.Draw(im)
 def txt(x,y,s,n=40,c=cream,style=0,anchor='mm'):
  font=ImageFont.truetype(sans if style else serif,n,index=0 if style else 1)
  d.text((x,y),s,font=font,anchor=anchor,fill=c)
 def line(x,y,w,col=gold): d.line((x,y,x+w,y),fill=col,width=2)
 def heading(title,sub):
  txt(640,100,sub,24,gold,1);txt(640,182,title,54);line(573,250,134)
 def footer(s):txt(640,626,s,26,faint,1)
 def twocol(title,sub,l,r,foot):
  heading(title,sub)
  for x,(k,v) in zip([365,915],[l,r]):
   txt(x,342,k,31,gold,1);txt(x,451,v,58)
  d.line((640,323,640,504),fill='#486373',width=2);footer(foot)
 if card:
  for j in range(0,721,5):d.line((0,j,1280,j),fill='#132a37')
  line(50,45,1180,'#36505a');line(50,675,1180,'#36505a')
 if tag=='!title':
  txt(640,317,'値切らなくていい店',85);line(529,416,222);txt(640,488,'三井高利と越後屋の挑戦',32,gold)
 elif tag=='!notice':
  txt(640,307,'史料をもとにした創作です。',48);txt(640,407,'母娘と奉公人は架空の人物です。',35,gold)
 elif tag=='!price':
  heading('店が最初に伝える値段','江戸の呉服屋')
  d.rectangle((180,327,758,436),fill='#326078');d.rectangle((760,327,1100,436),fill=gold)
  txt(466,380,'店が売りたい値段',36);txt(930,380,'掛け値',39,ink)
  txt(930,497,'値切られる分の上乗せ',24,gold,1);footer('値切らない客は、上乗せ分も払うことになります。')
 elif tag=='!life':
  heading('松坂から江戸へ','三井高利の歩み')
  for x,age,town,desc in [(250,'生まれ','松坂','今の三重県松阪市'),(640,'十四歳','江戸','兄の店へ'),(1030,'二十八歳','松坂','故郷で資金を蓄える')]:
   txt(x,332,age,29,gold,1);txt(x,414,town,55);txt(x,513,desc,26,cream,1)
  for x in (445,835):txt(x,412,'→',44,faint)
 elif tag in ('!towns','!roles'):
  txt(640,72,'一六七三年　｜　高利　数え五十二歳',23,gold,1)
  txt(640,130,'越後屋を開く' if tag=='!towns' else '三つの町を結ぶ',49)
  line(582,176,116)
  for x,town,n,desc in [(256,'京都','長男　高平','布を仕入れる'),(640,'松坂','父　高利','二つの店を動かす'),(1024,'江戸','次男　高富','布を売る')]:
   d.ellipse((x-100,196,x+100,396),outline=gold,width=3)
   txt(x,435,town,46);txt(x,491,n,33,gold);txt(x,542,desc,27,cream,1)
  for x in (448,832):d.line((x,248,x,540),fill='#37525e',width=1)
  txt(640,602,'京都で仕入れた布を江戸へ',25,faint,1)
 elif tag=='!compare':twocol('同じ一反、二つの値段','清吉の答え',('値切った客','八匁'),('値切らなかった客','十匁'),'金額は説明用の例です。')
 elif tag=='!eight':
  heading('初めから、同じ値で','高利の提案');txt(640,385,'八匁',106,gold);footer('金額は説明用の例です。')
 elif tag=='!rules':twocol('越後屋の二つの工夫','商いの仕組み',('代金','いつ払うか'),('値段','どう決めるか'),'')
 elif tag=='!pay':twocol('現金売り','一　／　代金を受け取る時期',('後払い','後でまとめて'),('現金売り','買ったその場で'),'')
 elif tag=='!fair':twocol('掛け値なし','二　／　値段の決め方',('掛け値あり','上乗せする'),('掛け値なし','初めから同じ値'),'値切りの上手下手で、値段は変わりません。')
 elif tag=='!move':
  heading('江戸の店を移す','一六八三年　天和三年')
  txt(345,401,'本町一丁目',56);txt(640,401,'→',67,gold);txt(935,401,'駿河町',67,gold)
  footer('移転に力を尽くしたのは、次男の高富。')
 elif tag=='!sales':
  heading('江戸出店から十年で五倍に','越後屋の売り上げ')
  for y,t,w,num,c in [(338,'出店時',126,'1',faint),(466,'十年後',630,'5',gold)]:
   txt(310,y,t,31,cream,1,'rm');d.rectangle((362,y-35,361+w,y+35),fill=c);txt(410+w,y,num,48,c)
  footer('出店時を１とした比較　　出典　三井文庫')
 elif tag.startswith('!names'):
  for j,(x,t) in enumerate([(331,'三'),(462,'井'),(694,'越'),(825,'後'),(956,'屋')]):
   chosen=(j==0 and tag!='!names') or (j==2 and tag=='!names3')
   txt(x,350,t,109,gold if chosen else cream)
   if chosen:line(x-50,451,100)
 elif tag=='!reveal':txt(640,349,'三 越',147,gold)
 elif caption:
  if caption.startswith('#'):
   text={'#unit':'匁（もんめ）は銀の重さの単位。金額は説明用の例です。','#record':'三井家の記録『商売記』より　台所に向けて便所を造られたという。','#fiction':'越後屋の売り方をもとにした創作です。','#lion':'日本橋三越本店　｜　イメージ','#last':'三井高利　1622〜1694年　　人物は想像図　／　生涯の参考　三井文庫'}[caption]
   w=len(text)*28+70;d.rectangle((640-w//2,601,640+w//2,674),fill=(8,25,35,224));txt(640,637,text,27,cream,1)
  else:
   w=len(caption)*35+76;d.rectangle((57,567,57+w,648),fill=(11,31,42,225));d.rectangle((57,567,62,648),fill=gold);txt(94,606,caption,35,cream,0,'lm')
 elif card:raise ValueError(tag)
 path=out/f'type{i}.png';im.save(path);return path
cuts=[]
for row in P('cuts.txt').read_text().splitlines():
 t,f,*cap=row.split(' ',2);cuts.append((float(t),f,cap[0] if cap else ''))
cues=json.loads(P('../reading/cues.js').read_text().split('=',1)[1][:-1])
chapters=[0,45,105,165,258,323,417,450,528,555,600]
def run(args):sp.run(['ffmpeg','-v','error','-y',*map(str,args)],check=True)
def shot(i):
 _,src,cap=cuts[i]
 tag,_,zoom=src.partition('@')
 dest=out/f'{i:03}.jpg'
 if tag in ('!towns','!roles'):
  args=['-i',letters(i,tag,cap)]
  filters=[]
  for j,(name,x) in enumerate(zip(('takahira','takatoshi','takatomi'),(256,640,1024)),1):
   args+=['-i',P('faces')/(name+'.jpg')]
   filters.append(f"[{j}:v]scale=232:232:flags=lanczos,crop=192:192:20:5,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip(96-hypot(X-95.5,Y-95.5),0,1)'[p{j}]")
   prev='0:v' if j==1 else 'v'+str(j-1)
   filters.append(f'[{prev}][p{j}]overlay={x-96}:200:format=rgb[v{j}]')
  card=P('faces')/(tag[1:]+'.png')
  run(args+['-filter_complex',';'.join(filters),'-map','[v3]','-frames:v',1,card])
  run(['-i',card,'-frames:v',1,'-pix_fmt','yuvj420p','-q:v',2,dest]);return
 if tag.startswith('!'):
  run(['-i',letters(i,tag,cap),'-frames:v',1,'-pix_fmt','yuvj420p','-q:v',2,dest]);return
 if tag in cast:img=root/(cast[tag]+'-nb3.png');w,h=1344,756;x=y=0
 elif tag in ('purse','silk'):img=P('stills')/(tag+'.jpg');w,h=1280,720;x=y=0
 else:
  img=P('stills')/(tag[:-1]+'.jpg');j=int(tag[-1])-1
  w,h=1328,747;x=1360*(j%2)+16;y=765*(j//2)+9
 if zoom:
  z,cx,cy=map(float,zoom.split(','));a=int(w/z/16)*16;b=a//16*9
  x+=min(w-a,max(0,int(w*cx-a/2)));y+=min(h-b,max(0,int(h*cy-b/2)));w,h=a,b
 vf=f'crop={w}:{h}:{x}:{y}:exact=1,scale=1280:720:flags=lanczos,setsar=1'
 args=['-i',img]
 if cap:args+=['-i',letters(i,tag,cap),'-filter_complex','[0:v]'+vf+'[frame];[frame][1:v]overlay=0:0']
 else:args+=['-vf',vf]
 run(args+['-frames:v',1,'-pix_fmt','yuvj420p','-q:v',2,dest])
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(shot,range(len(cuts))))
print('frames',len(cuts),flush=True)
for part in range(3):
 run(['-reinit_filter','0','-start_number',part*48,'-i',out/'%03d.jpg','-vf','scale=192:-2,tile=6x8:padding=2','-frames:v','1',P(os.environ.get('REVIEW',str(out)))/f'review{part}.jpg'])
meta=out/'chapter.txt'
meta.write_text(';FFMETADATA1\ntitle=値切らなくていい店　第7稿　静止画試写\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={a*1000}\nEND={b*1000}\ntitle={t.split("｜")[0]}\n' for a,b,t in zip(chapters,chapters[1:],cues[2])))
proc=sp.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate','4','-vcodec','mjpeg','-reinit_filter','0','-i','-','-i','../reading/reading.mp3','-i',str(meta),'-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2','-vf','fps=24,format=yuv420p','-c:v','libx264','-threads','6','-preset','veryfast','-tune','stillimage','-crf','18','-g','240','-c:a','aac','-b:a','160k','-movflags','+faststart','story.mp4'],stdin=sp.PIPE)
for i,(t,src,cap) in enumerate(cuts):
 end=cuts[i+1][0] if i<len(cuts)-1 else 600
 data=(out/f'{i:03}.jpg').read_bytes()
 for _ in range(round((end-t)*4)):proc.stdin.write(data)
proc.stdin.close()
assert proc.wait()==0
