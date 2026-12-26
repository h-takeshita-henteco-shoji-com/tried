"""note本文用の比較GIFと、動画サイト用の音声付き試聴素材を既存の試作から書き出す。"""
import subprocess as sp
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image,ImageFont,ImageDraw

root=Path(__file__).resolve().parent
out=Path.home()/'henrobo-video/268/note'
out.mkdir(exist_ok=True,parents=True)
font='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'

def run(*args):
    sp.run(['ffmpeg','-v','error','-y',*map(str,args)],cwd=root,check=True)

def heading(labels,w,h,cols,size):
    im=Image.new('RGB',(w*cols,h*(len(labels)//cols)),'#102c38')
    d=ImageDraw.Draw(im)
    for i,label in enumerate(labels):
        x,y=(i%cols)*w,(i//cols)*h
        f=ImageFont.truetype(font,size)
        assert d.textlength(label,font=f)<w-16,label
        d.text((x+w//2,y+h//2-2),label,font=f,fill='#ffdc98',anchor='mm')
    im.save(tmp/'head.png')

def gif(name,labels,files,start=0,dur=6):
    cols=2 if len(files)==4 else 1
    w,h,bar=(368,208,44) if cols==2 else (576,324,52)
    heading(labels,w,bar,cols,24 if cols==2 else 27)
    args=[];filters=[]
    for i,file in enumerate(files):
        args+=['-ss',start,'-t',dur,'-i',file]
        filters.append(f'[{i}:v]setpts=PTS-STARTPTS,fps=10,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x102c38,setsar=1[v{i}]')
    args+=['-i',tmp/'head.png']
    filters.append(f'[{len(files)}:v]split[h0][h1]')
    for r in range(2):
        filters.append(f'[h{r}]crop={w*cols}:{bar}:0:{bar*r}[b{r}]')
        cells=''.join(f'[v{r*cols+c}]' for c in range(cols))
        filters.append(cells+('hstack' if cols==2 else 'null')+f'[row{r}]')
    filters.append('[b0][row0][b1][row1]vstack=inputs=4,split[x][y]')
    filters.append('[x]palettegen=stats_mode=full[p];[y][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle[g]')
    path=root/'assets'/f'note-{name}.gif'
    run(*args,'-filter_complex',';'.join(filters),'-map','[g]','-an','-t',dur,'-loop','0',path)
    print(path.name,path.stat().st_size,flush=True)
    assert path.stat().st_size<20_000_000

def movie():
    paths=['pair.mp4','emotion/B.mp4','emotion/C.mp4']
    labels=['A　最初の試作　｜　二人の声をまとめて処理','B　口と演技を修正　｜　声は A と同じ','C　声を録り直す　｜　演技は B と同じ']
    for i,(path,label) in enumerate(zip(paths,labels)):
        heading([label],1280,92,1,41)
        run('-i','rough/audit9/pilot/'+path,'-i',tmp/'head.png','-filter_complex',
            '[0:v]fps=24,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x102c38,setsar=1[v];[1:v][v]vstack[out]',
            '-map','[out]','-map','0:a:0','-t','12','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-c:a','pcm_s16le','-ar','48000','-ac','2',tmp/f'{i}.mkv')
    (tmp/'list').write_text(''.join(f"file '{i}.mkv'\n" for i in range(3)))
    run('-f','concat','-safe','0','-i',tmp/'list','-vf','setpts=N/(24*TB)','-r','24','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'dialogue-ABC.mp4')

def dialogue(name,files,start,duration,cues):
    """発話順を示す帯を映像の外に置く。元の画角と速度、上下の時刻をそろえる。"""
    w=608 if len(files)==2 else 704
    h=w*9//16
    args=[]; graph=[]; stack=[]
    for i,(file,label) in enumerate(files):
        source=args.count('-i')
        args+=['-ss',start,'-t',duration,'-i',file]
        graph.append(f'[{source}:v]setpts=PTS-STARTPTS,fps=25/2,scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x102c38,setsar=1[v{i}]')
        if label:
            heading([label],w,48,1,27)
            path=tmp/f'row-{i}.png'
            (tmp/'head.png').rename(path)
            args+=['-i',path]
            stack.append(f'[{source+1}:v]')
        stack.append(f'[v{i}]')
    graph.append(''.join(stack)+f'vstack=inputs={len(stack)}[film]' if len(stack)>1 else '[v0]null[film]')
    # 字幕の変更時刻は元の録音に合わせる。
    for i,(at,text) in enumerate(cues):
        heading([text],w,60,1,27 if w==608 else 26)
        path=tmp/f'cue-{i}.png'
        (tmp/'head.png').rename(path)
        args+=['-i',path]
        n=args.count('-i')-1
        if i==0:
            graph.append(f'[film][{n}:v]vstack[c0]')
        else:
            graph.append(f"[c{i-1}][{n}:v]overlay=0:H-h:enable='gte(t,{at})'[c{i}]")
    graph.append(f'[c{len(cues)-1}]split[x][y];[x]palettegen[p];[y][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle[g]')
    path=root/'assets'/f'note-{name}.gif'
    run(*args,'-filter_complex',';'.join(graph),'-map','[g]','-an','-t',duration,'-loop','0',path)
    print(path.name,path.stat().st_size,flush=True)
    assert path.stat().st_size<20_000_000

with TemporaryDirectory() as folder:
    tmp=Path(folder)
    dialogue('speaker',[('rough/audit9/pilot/pair.mp4','試作　　二人分をまとめて処理'),
                        ('rough/audit9/pilot/emotion/B.mp4','修正後　話す人ごとに処理')],
             164/24,124/24,[(0,'左の高利「客は喜んでおるか？」'),(50/24,'右の清吉「それはもう」'),(2.95,'右の清吉「大変な評判でございます」')])
    dialogue('trio',[('rough/final/feature.mp4','')],501.1,7.84,
             [(0,'店の人「お値も、お二人おんなじでございます」'),
              (3.7,'左のお客「おやまあ！」'),(4.84,'左のお客「そいつじゃ、あたしの出る幕がないねえ」')])
    gif('bow',['PixVerse V7','HappyHorse','Wan 3.0','Grok Imagine 1.5'],[f'assets/{k}.mp4' for k in 'IGBE'])
    gif('fabric',['Wan 3.0','Kling V4','Grok Imagine 1.5','MiniMax Hailuo 2.3'],[f'cloth/assets/{k}.mp4' for k in 'BHEA'])
    gif('listener',['第9版　問いの前後でおきぬに寄る','完成版　二人の表情を一緒に映す'],['rough/feature-v9.mp4','rough/final/feature.mp4'],77,6.8)
    if "--mp4" in sys.argv:
        movie()
