"""第4版と第5版の会話を同時に見る。"""
from pathlib import Path as P
from PIL import Image,ImageFont,ImageDraw
from tempfile import TemporaryDirectory
import subprocess as sp
def compare(folder):
    f=ImageFont.truetype(next(P('/System/Library/Fonts').glob('*角*W3.ttc')),33)
    labels=Image.new('RGB',(1920,72),'#102633')
    d=ImageDraw.Draw(labels)
    for x,msg,col in [(480,'第４版　修正前','#c4d4d8'),(1440,'第５版　目線の修正後','#f4cf83')]:
        d.text((x,36),msg,font=f,fill=col,anchor='mm')
    labels.save(folder/'labels.png')
    args=['ffmpeg','-v','error','-y','-filter_complex_threads','3']
    graph=[]
    for i,(start,end) in enumerate([(45.75,57.5),(279,297),(471,485.25)]):
        for name in ('feature-v4.mp4','feature.mp4'):
            args+=['-threads','2','-ss',str(start),'-t',str(end-start),'-i',name]
        graph.extend([f'[{i*2}:v][{i*2+1}:v]hstack,scale=1920:540,pad=1920:612:0:72,setpts=PTS-STARTPTS[v{i}]',f'[{i*2+1}:a]asetpts=PTS-STARTPTS[a{i}]'])
    graph.extend(['[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[film][audio]','[film][6:v]overlay,drawbox=x=959:y=0:w=2:h=ih:color=0xe4b773:t=fill[screen]'])
    sp.run(args+['-i',folder/'labels.png','-filter_complex',';'.join(graph),'-map','[screen]','-map','[audio]','-map_chapters','-1','-c:v','libx264','-crf','15','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart','gaze.mp4'],check=True)
with TemporaryDirectory() as tmp:compare(P(tmp))
