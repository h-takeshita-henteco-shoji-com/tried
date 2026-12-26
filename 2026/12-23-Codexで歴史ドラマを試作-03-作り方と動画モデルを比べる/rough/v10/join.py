from plan import *
from scipy.ndimage import gaussian_filter
def stream(f,w,h):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps=24,scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
def frame(p,w):
 buf=p.stdout.read(720*w*3)
 if not buf:return None
 return np.frombuffer(buf,np.uint8).reshape(720,w,3)
def build(i):
 src=stream(f'{i}-base.mp4',1280,720)
 patches={};masks={}
 boxes=[(220,110,548,394),(120,105,454,400)] if i!=262 else [(320,150,560,375),(15,145,252,365)]
 for r,(x,y,u,v) in zip('LR',boxes):
  p=stream(f'{i}{r}.mp4',640,720)
  m=np.zeros((720,640),np.float32);m[y:v,x:u]=1
  masks[r]=gaussian_filter(m,11)[y-35:v+35,max(0,x-35):u+35,None]
  patches[r]={}
  for s,e in blocks(i,r):
   for k in range(s,e):
    z=frame(p,640)
    if z is None:
     assert k>=e-3
     continue
    patches[r][k]=z[y-35:v+35,max(0,x-35):u+35].copy()
  p.stdout.read();assert p.wait()==0
 with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','24','-i','-','-i',f'{i}.wav','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{i}.mp4'],stdin=sp.PIPE) as enc:
  for s,e,r in spans(i):
   j='LR'.index(r);x,y,u,v=boxes[j]
   for k in range(s,e):
    im=frame(src,1280).copy()
    if k in patches[r]:
     part=im[y-35:v+35,j*640+max(0,x-35):j*640+u+35]
     alpha=masks[r]*min(1,(k-s+1)/3,(e-k)/3)
     part[:]=np.rint(part*(1-alpha)+patches[r][k]*alpha)
    enc.stdin.write(im.tobytes())
 assert enc.returncode==0 and not src.stdout.read() and src.wait()==0
 print(i,'ok',flush=True)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):build(i)
