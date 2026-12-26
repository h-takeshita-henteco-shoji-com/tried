"""Render #268 from the approved v14 narration and edit list. --preview renders the opening."""
import sys, json, subprocess as sp, functools
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import soundfile as sf
import numpy as np
day=Path(__file__).resolve().parent
sys.path.insert(0,str(day.parents[1]/'code/henrobo'))
import build_video as v
root=Path.home()/'henrobo-video/268/v14'
events=json.loads((root/'timeline.json').read_text())
fps=30
audio,sr=sf.read(root/'narration.wav',dtype='float32')
assert sr==24000 and len(events)==177
levels=v.levels(audio)
faces=[]
base=Image.open(v.CHAR).convert('RGBA')
for i in range(22):
    face=v.face.mouth(base,i) if i<4 else v.face.glint(base,(i-3)/19)
    faces.append(face.resize((round(face.width*360/face.height),360),Image.Resampling.LANCZOS))
bg='#0c1926'; white='#fffaf1'; teal='#69e1ce'; gold='#ffd284'; muted='#a8baca'; panel='#192f43'
@functools.lru_cache(None)
def font(s):
    return ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc',s)
def txt(im,x,y,t,size=46,c=white,w=1450,anchor='lm'):
    d=ImageDraw.Draw(im)
    while d.textlength(t,font=font(size))>w:size-=1
    d.text((x,y),t,fill=c,font=font(size),anchor=anchor)
def box(im,x,y,w,h,c=panel):
    ImageDraw.Draw(im).rounded_rectangle((x,y,x+w,y+h),18,fill=c)
def stream(path,t,w,h,n):
    vf=f'fps=30,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x0c1926,setsar=1'
    with sp.Popen(['ffmpeg','-v','error','-ss',str(t),'-i',str(day/path),'-an','-vf',vf,'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE) as p:
        last=None
        for j in range(n):
            b=p.stdout.read(w*h*3)
            if b:last=Image.frombytes('RGB',(w,h),b)
            elif j<n-3:raise ValueError((path,j,n))
            yield last
        assert p.wait()==0
@functools.lru_cache(14)
def still(path,t,w,h):
    return list(stream(path,t,w,h,1))[0]
tests=['演技の自然さ','感情表現','人物の一貫性','リップシンクの精度','目線と聞き手の反応','掛け合いの自然さ']
picks=['PixVerse V7','HappyHorse','Kling V4','MiniMax H3 Max','MiniMax H3 Max','Eleven v3 Dialogue']
def start_of(i):return round(events[i]["start"]*fps)
def layout(i,n):
    e=events[i];s=e['scene'];im=Image.new('RGB',(1920,1080),bg)
    d=ImageDraw.Draw(im); d.rectangle((0,950,1920,1080),fill='#05111c')
    d.rectangle((0,949,1920,951),fill='#314559')
    box(im,44,32,10,56,teal)
    title=['','試作' if i<6 else '完成版','動画生成AIと音声生成AIを比べてみた','六つの検証',*tests,'完成版で使った三つのAI','六つの検証で選んだAI'][s]
    txt(im,78,60,title,48)
    txt(im,1870,60,f'検証  0{s-3}  /  06' if 4<=s<=9 else 'へんロボ   /   AI 実験室',33,teal,440,'rm')
    movies=[]
    def shot(k,t=None,x=56,y=118,w=1424,h=810,index=0,play=False):
        a=events[k];path=a['file'].split(',')[index]
        if play: movies.append((x,y,stream(path,a['offset'],w,h,n)))
        else:im.paste(still(path,a['offset']+(t or 0),w,h),(x,y))
    def side(lines):
        for j,line in enumerate(lines):txt(im,1530,240+j*80,line,38,gold if j==0 else white,355)
    if i<=9 or 13<=i<=16:
        k=4 if i<6 else 7
        shot(k,3.6 if i in (8,9,13,14) else .55 if i==5 else 0,56,110,1424,740,play=i==k)
        for j,label in enumerate(['店の主人','店で働く若者'] if i<13 else ['店の主人　三井高利','奉公人　清吉']):
            x=412+j*712;active=j==0 or i>0
            box(im,x-270,855,540,74,teal if active else panel)
            txt(im,x,890,label,38,bg if active else muted,510,'mm')
        side(['注目するところ','右の若者の口元'] if i<6 else ['注目するところ','話す順番と表情'] if i<10 else ['歴史ドラマ','値切らなくていい店'])
    elif i<=12 or i>=175:
        shot(7,3.5,54,145,800,695)
        txt(im,910,302,'へんロボの検証記録',38,gold)
        for a,line in enumerate(['動画生成AIと','音声生成AIを','6つの基準で比べてみた'] if i<=12 else ['へんロボでした。','それでは、また。']):
            txt(im,910,420+106*a,line,76,white,710)
    elif i<=22:
        im.paste(still('dialogue/solo/assets/minimax.mp4',.75,740,526),(50,185))
        shot(107,7,810,185,740,526)
        for x,label in [(420,'一人で話す'),(1180,'二人で話す')]:
            txt(im,x,772,label,52,teal,690,'mm')
        side(['比較のポイント','口の動き','目線','聞き手の表情'])
    elif s in (3,11):
        selected={24:[0,1],25:[2],26:[3],27:[4],28:[5],167:[0],168:[1],169:[2],170:[3,4],171:[4],172:[5]}.get(i,[])
        for j,t in enumerate(tests):
            x=50+505*(j%3);y=168+327*(j//3)
            active=j in selected
            box(im,x,y,480,296,'#1c4c51' if active else panel)
            txt(im,x+30,y+48,'0'+str(j+1),36,teal)
            txt(im,x+30,y+119,t,45,white,420)
            if s==11:
                txt(im,x+30,y+200,picks[j],40,gold,425)
                if j==4:txt(im,x+30,y+255,'目線は原画と指示も修正',27)
        txt(im,54,875,'各条件で1回ずつ生成した結果を比較' if s==3 else '今回の素材と指示で比べた結果',36,muted)
    elif i in (32,81,82):
        a=0 if i==32 else 3
        txt(im,110,250,'第1章' if not a else '第2章',54,teal)
        txt(im,100,430,'一人の演技' if not a else '二人の会話',120)
        for j in range(3):txt(im,120,635+j*87,f'0{a+j+1}    '+tests[a+j],48,gold)
    elif s in (4,5):
        k=36 if s==4 else 51
        names=events[k]['text'].split('左上から')[1].split('、')
        for j,name in enumerate(names):
            x=48+747*(j%2);y=106+421*(j//2)
            box(im,x,y,737,51,teal if j==0 else panel)
            txt(im,x+368,y+24,name,32,bg if j==0 else white,715,'mm')
            if i in (37,38) and j<2:
                delta=start_of(i)-start_of(37)
                movies.append((x,y+53,stream(events[k]['file'].split(',')[j],delta/30,736,362,min(180-delta,start_of(i+1)-start_of(i)))))
            else:shot(k,0 if i<=k else 5.5,x,y+53,736,362,j,play=i==k)
        side(['今回の第一候補',picks[s-4],'','視線とうなずき' if s==4 else '目元と口元'])
    elif s==6:
        if 76<=i<=78:
            shot(i,play=True)
            side(['Kling V4',events[i]['text'].split('　')[-1]])
        else:
            t='2' if i<65 else '5.5'
            board=Image.open(day/f'assets/henrobo/identity-{t}.jpg')
            first,count=(0,1) if i<=63 else (0,2) if 66<=i<=70 else (2,2) if 71<=i<=72 else (0,4)
            w=[0,1456,1456,0,904][count]
            y=[0,275,154,0,118][count]
            x=(1536-w)//2
            ratio=board.width/400
            for j in range(4):txt(im,x+(j+.5)*w/4,y+21,['開始時','一礼','布を広げる','話す'][j],32,white,w/4-12,'mm')
            for j in range(count):
                top=21+81.75*(first+j);h=round(w*67/400)
                row=board.crop((0,round(top*ratio),board.width,round((top+67)*ratio))).resize((w,h))
                pos=y+46+j*(h+43)
                im.paste(row,(x,pos))
                txt(im,768,pos+h+19,['Kling V4','Wan 3.0','Grok Imagine 1.5','MiniMax Hailuo 2.3'][first+j],29,gold,750,'mm')
            side(['今回の第一候補','Kling V4','','開始から'+t+'秒','同じ原画で比較'])
    elif s==7:
        pause=i>=93
        shot(89,1.5 if pause else .2,play=i in (89,96))
        side(['今回の第一候補','MiniMax H3 Max','','言葉の切れ目' if pause else '最初の「お」','約1.5秒' if pause else '約0.2秒','時刻は目安です'])
    elif s==8:
        if 110<=i<=113:
            for j,k in enumerate([107,109]):
                shot(k,7,45+j*753,224,740,480)
                txt(im,417+j*753,760,['MiniMax H3 Max','LTX 2.5 Fast'][j],42,gold,720,'mm')
            side(['聞き手の反応','左の店員に注目'])
        else:
            k=118 if i>=114 else 109 if i>=108 else 107
            shot(k,7.5 if i>=121 else 1,play=i==k)
            side(['目線の比較','左　修正前','右　修正後','','原画と指示を変更'] if k==118 else ['聞き手の反応','MiniMax H3 Max' if k==107 else 'LTX 2.5 Fast','','左　店員','右　おきぬ'])
    elif s==9:
        if 136<=i<=138 or 143<=i<=145:
            short=i>=143
            txt(im,90,210,'同じ録音で比較' if short else '返事までの間',62)
            for j,(label,val) in enumerate([('短縮した録音',.32),('元の録音',.84)] if short else [('Eleven v3 Dialogue',.84),('Eleven v4',.33)]):
                y=408+j*180
                txt(im,90,y,label,44,white,460)
                box(im,575,y-28,790*val,56,teal if val==.84 else gold)
                txt(im,1270,y,f'約{val:.2f}秒',45)
            txt(im,90,814,'音量が小さくなった区間を測った目安',36,muted)
        else:
            label='Eleven v3 Dialogue' if i<=129 else 'Eleven v4' if i<139 else '同じ録音で比較　／　'+('元の録音' if i==142 else '間を短縮')
            txt(im,78,192,label,56,gold)
            for j,(name,lines) in enumerate([('店員',['お嬢さんの晴れ着で？','ほら、お天道様にかざすと、いい色でしょう。']),('おきぬ',['あの子、この色に目がなくってねえ。','これだけありゃ、袖も長めに取れるね。'])]):
                y=307+j*265
                box(im,78,y,1440,233)
                txt(im,118,y+111,name,43,teal)
                if i>=139:lines=[['「いい色でしょう」','「あの子……」'][j]]
                for a,line in enumerate(lines):txt(im,328,y+78+74*a,line,46,white,1140)
    elif s==10:
        k=159 if i<160 else 160
        shot(k,3.8,56,110,1424,710,play=i==k)
        if i<156:
            for j,line in enumerate(['演技　Wan 3','声　Eleven v3 Dialogue','口の動き　Sync 3']):
                if i>=[149,151,152][j]:txt(im,265+497*j,877,line,39,gold,465,'mm')
            side(['完成版','左　三井高利','右　清吉'])
        else:
            txt(im,770,872,'同じ配役、同じ身ぶり、違う読み方',46,gold,1400,'mm')
            side(['読み方の比較','B　最初の録音' if i==159 else 'C　喜びを強調' if i>=160 else '清吉の返事'])

    return im,movies
def render():
    preview='--preview' in sys.argv
    stop=10 if preview else len(events)
    total=events[stop]['start'] if preview else len(audio)/sr
    dest=root/('opening.mp4' if preview else 'henrobo-268.mp4')
    args=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-i',str(root/'narration.wav'),'-i',str(root/'chapters.txt'),'-map','0:v','-map','1:a','-map_chapters','-1' if preview else '2','-map_metadata','2','-t',str(total),'-c:v','h264_videotoolbox','-b:v','5000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(dest)]
    with sp.Popen(args,stdin=sp.PIPE) as p:
        for i,e in enumerate(events[:stop]):
            start=round(e['start']*fps) if i else 0
            end=round((events[i+1]['start'] if i+1<stop else total)*fps)
            length=round(e['end']*fps)-start
            if i%5==0:print(i,e['scene'],start,end)
            im,movies=layout(i,length)
            cache={}
            for j in range(end-start):
                for x,y,it in movies:
                    pic=next(it,None)
                    if pic is not None:im.paste(pic,(x,y))
                speech=e['kind']=='speech'
                lv=levels[start+j] if speech and j<length and start+j<len(levels) else 0
                if e.get('glint') and 5<=j-length<23:lv=4+j-length-5
                sub=speech and j<length+8
                key=(lv,sub)
                if movies or key not in cache:
                    frame=im.copy()
                    if sub:txt(frame,806,1010,e['text'],48,v.SUB_COLOR,1550,'mm')
                    if speech or e['kind']=='chime':
                        f=faces[lv];frame.paste(f,(1904-f.width,710),f)
                    cache[key]=frame.tobytes()
                p.stdin.write(cache[key])
            for _,_,it in movies:assert next(it,None) is None
        p.stdin.close()
        assert p.wait()==0
if __name__=='__main__':render()

def finish():
    # Use viewer-facing chapter titles and align them to the first frame of each section.
    labels=['試作と完成版','歴史ドラマで困ったこと','六つの検証',*tests,'完成版で使った三つのAI','まとめ']
    marks=[0]+[start_of(next(i for i,e in enumerate(events) if e['scene']==s))*800 for s in range(2,12)]+[len(audio)]
    chapters=root/'video-chapters.txt'
    chapters.write_text(';FFMETADATA1\ntitle=動画生成AIと音声生成AIを6つの基準で比べてみた\nartist=へんロボ\n'+''.join(
        f'[CHAPTER]\nTIMEBASE=1/24000\nSTART={marks[j]}\nEND={marks[j+1]}\ntitle={label}\n' for j,label in enumerate(labels)))
    video=root/'henrobo-268.mp4'
    temp=root/'268-chaptered.mp4'
    sp.run(['ffmpeg','-v','error','-y','-i',str(video),'-i',str(chapters),'-map','0:v','-map','0:a','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(temp)],check=True)
    temp.replace(video)
    sheet=Image.new('RGB',(1280,720))
    for j,i in enumerate([2,7,16,26,36,51,66,89,107,118,129,137,154,160,171,176]):
        b=sp.check_output(['ffmpeg','-v','error','-ss',str(events[i]['start']+.75),'-i',str(video),'-frames:v','1','-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-'])
        sheet.paste(Image.frombytes('RGB',(320,180),b),(j%4*320,j//4*180))
    sheet.save(root/'frames.jpg',quality=94)

if __name__=='__main__' and '--preview' not in sys.argv:finish()
