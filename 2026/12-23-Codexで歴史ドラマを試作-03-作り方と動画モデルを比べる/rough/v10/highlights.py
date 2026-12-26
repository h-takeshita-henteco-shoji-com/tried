from pathlib import Path as P
import subprocess as sp
import os
parts=[(179,190),(323,349),(379,391),(417,424),(488,512.5),(575,600)]
l=[]
for j,(a,b) in enumerate(parts):
 temp=P(os.environ['F'])/f'verify{j}.mp4'
 sp.run(['ffmpeg','-y','-v','error','-ss',str(a),'-t',str(b-a),'-i','feature.mp4','-map_chapters','-1','-map','0:v','-map','0:a','-vf','scale=960:540','-c:v','libx264','-crf','16','-preset','veryfast','-c:a','aac','-b:a','160k',temp],check=True)
 l.append(f'file {temp.name}\nduration {b-a}\n')
p=temp.parent/'verify.txt';p.write_text(''.join(l))
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',p,'-c','copy','-movflags','+faststart','highlights.mp4'],check=True)
