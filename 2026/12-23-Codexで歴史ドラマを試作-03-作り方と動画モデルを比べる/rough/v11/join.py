"""話者の口元を元の画面に戻す。画面外の台詞では両者の演技をそのまま使う。"""
from plan import *
from scipy.ndimage import gaussian_filter
def stream(f,w,h):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps=24,scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
def frame(p,w,h):
 buf=p.stdout.read(h*w*3)
 if not buf:return None
 return np.frombuffer(buf,np.uint8).reshape(h,w,3)
def build(i):
 src=stream(f'{i}-base.mp4',1280,720)
 patches={};masks={};regions={}
 for r,(offset,w,h,x,y,u,v) in zip('LR',faces[i]):
  p=stream(f'{i}{r}.mp4',w,h)
  m=np.zeros((h,w),np.float32);m[y:v,x-offset:u-offset]=1
  lo=max(offset,x-35);hi=min(offset+w,u+35)
  area=np.s_[y-35:v+35,lo-offset:hi-offset]
  masks[r]=gaussian_filter(m,10)[area][:,:,None]
  regions[r]=np.s_[y-35:v+35,lo:hi]
  patches[r]={}
  for s,e in blocks(i,r):
   for k in range(s,e):
    z=frame(p,w,h)
    if z is None:
     assert k>=e-3
     continue
    patches[r][k]=z[area].copy()
  p.stdout.read();assert p.wait()==0
 with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','24','-i','-','-i',f'{i}.wav','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',f'{i}.mp4'],stdin=sp.PIPE) as enc:
  for s,e,r in spans(i):
   for k in range(s,e):
    im=frame(src,1280,720).copy()
    if k in patches.get(r,{}):
     part=im[regions[r]]
     alpha=masks[r]*min(1,(k-s+1)/3,(e-k)/3)
     part[:]=np.rint(part*(1-alpha)+patches[r][k]*alpha)
    enc.stdin.write(im.tobytes())
 assert enc.returncode==0 and not src.stdout.read() and src.wait()==0
 print(i,'ok',flush=True)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):build(i)
