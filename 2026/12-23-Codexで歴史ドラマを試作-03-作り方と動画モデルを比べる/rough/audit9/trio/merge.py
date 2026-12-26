"""話者の発言区間だけ口元を重ねる。見切れや背景変更を避けるため原画の横幅を保つ。"""
from speech import sp,spans,np
from setup import boxes,src
from scipy.ndimage import gaussian_filter
from pathlib import Path
def decode(f,w,h):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'fps=24,scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
def image(p,w,h):
 buf=p.stdout.read(w*h*3)
 if len(buf)!=w*h*3:raise EOFError()
 return np.frombuffer(buf,dtype=np.uint8).reshape(h,w,3)
orig=decode(src,1280,720)
# 固定の画角で、対象者の口元が移動する範囲
regions=[(244,154,510,371),(570,124,823,343),(882,135,1130,355)]
targets=[];masks=[]
for k,(x,y,w,h) in enumerate(boxes):
 targets.append(decode('T%d.mp4'%k,w,h))
 x1,y1,x2,y2=regions[k]
 m=np.zeros((h,w),np.float32);m[y1-y:y2-y,x1-x:x2-x]=1
 masks.append(gaussian_filter(m,12)[:,:,None])
counts=[0]*3
with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','24','-i','-','-i','dialogue.wav','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','trio.mp4'],stdin=sp.PIPE) as enc:
 for a,b,k in spans:
  x,y,w,h=boxes[k]
  for n in range(a,b):
   im=image(orig,1280,720).copy()
   try:patch=image(targets[k],w,h)
   except EOFError:
    assert n>=b-2
    patch=im[y:y+h,x:x+w]
   part=im[y:y+h,x:x+w]
   alpha=masks[k]*min(1,(n-a+1)/3,(b-n)/3)
   part[:]=np.rint(part*(1-alpha)+patch*alpha)
   enc.stdin.write(im.tobytes());counts[k]+=1
assert enc.returncode==0
for stream in targets+[orig]:
 while stream.stdout.read(1048576): pass
 assert stream.wait()==0
print(counts)
