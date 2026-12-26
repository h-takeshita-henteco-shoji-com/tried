from pathlib import Path as P
import subprocess as sp,os
for name in ('feature','ambient','voice'):
 dest=P(name+'.mp4')
 sp.run(['ffmpeg','-v','error','-y','-i','base.mp4','-i','../v10/'+dest.name,'-map','0:v','-map','1:a','-map','1:s','-map_chapters','1','-c','copy','-movflags','+faststart','new.mp4'],check=True)
 os.replace('new.mp4',dest)
