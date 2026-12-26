import subprocess as sp,sys
from PIL import Image,ImageDraw
from pathlib import Path
import os
root=Path(os.environ['T'])/'rough'
for tag in sys.argv[1:]:
 v=sp.Popen(['ffmpeg','-v','error','-i',tag+'.mp4','-vf','fps=4,scale=1280:720','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
 for k in range(2):
  out=Image.new('RGB',(4*267,6*126))
  for j in range(24):
   im=Image.frombytes('RGB',(1280,720),v.stdout.read(1280*720*3))
   for p,x in enumerate([240,850]):
    out.paste(im.crop((x,95,x+210,295)).resize((130,124)),(267*(j%4)+p*132,126*(j//4)))
   ImageDraw.Draw(out).text((267*(j%4)+1,126*(j//4)+2),str(round(k*6+(j+.5)/4,2)),fill='yellow',stroke_width=1,stroke_fill='black')
  out.save(root/(tag+'check%d.jpg'%k),quality=95)
 v.wait()
