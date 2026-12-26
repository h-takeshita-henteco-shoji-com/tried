"""本編から音を聴き比べやすい区間を抜き出す。"""
import subprocess as sp
parts=[(0,11),(294.25,310.75),(336.5,346.75),(417,424),(509.375,548)]
args=['ffmpeg','-y','-v','error','-filter_complex_threads','2']
for a,b in parts:
 args+=['-threads','2','-ss',str(a),'-t',str(b-a),'-i','feature.mp4']
graph=''.join(f'[{i}:v][{i}:a]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=1:a=1[v][a]'
sp.run(args+['-filter_complex',graph,'-map','[v]','-map','[a]','-map_chapters','-1','-c:v','libx264','-preset','veryfast','-crf','17','-c:a','aac','-b:a','224k','-movflags','+faststart','sound-check.mp4'],check=True)
