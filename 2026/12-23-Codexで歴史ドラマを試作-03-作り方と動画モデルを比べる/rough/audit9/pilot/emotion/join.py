"""同期済みの口元だけを元の演技に戻す。元の画面の大きさは変えない。"""
from pathlib import Path
import sys,subprocess as sp, numpy as np
from scipy.ndimage import gaussian_filter
def load(f,w,h,n):
 data=sp.check_output(['ffmpeg','-v','error','-i',str(f),'-vf',f'fps=24,scale={w}:{h}','-an','-pix_fmt','rgb24','-f','rawvideo','-'])
 x=np.frombuffer(data,dtype=np.uint8).reshape(-1,h,w,3)
 print(f,len(x),n)
 if abs(len(x)-n)>4:raise ValueError('duration mismatch')
 return x
edges=[0,108,164,214,288]
src=load('../../../motion/256.mp4',1280,720,288)
for tag in sys.argv[1:]:
 outs=[load(tag+'0.mp4',640,720,158),load(tag+'1.mp4',640,720,130)]
 masks=[]
 for x1,y1,x2,y2 in [(235,149,500,360),(174,132,440,380)]:
  mask=np.zeros((720,640),np.float32); mask[y1:y2,x1:x2]=1
  masks.append(gaussian_filter(mask,12)[:,:,None])
 with sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-s','1280x720','-pix_fmt','rgb24','-r','24','-i','-','-i',tag+'.wav','-c:v','libx264','-crf','15','-preset','veryfast','-c:a','aac','-b:a','192k','-pix_fmt','yuv420p','-movflags','+faststart',tag+'.mp4'],stdin=sp.PIPE) as enc:
  for j,(a,b) in enumerate(zip(edges,edges[1:])):
   side=j%2;start=0 if j<2 else edges[side+1]-edges[side]
   for i in range(a,b):
    frame=src[i].copy()
    part=frame[:,side*640:side*640+640]
    patch=outs[side][min(len(outs[side])-1,start+i-a)]
    alpha=masks[side]*min(1,(i-a+1)/3,(b-i)/3)
    part[:]=np.rint(part*(1-alpha)+patch*alpha)
    enc.stdin.write(frame.tobytes())
 assert enc.returncode==0
