"""三人を話者ごとに取り出す。顔の周囲は本編へ戻す前提で余白を設ける。"""
from speech import spans,sp
import sys
# 左端、上端、幅、高さ。顔を確認した後、人物ごとに調整。
boxes=[(126,0,448,544),(476,0,400,544),(832,0,448,544)]
src='acting.mp4'
def split():
 for k,(x,y,w,h) in enumerate(boxes):
  blocks=[(a,b) for a,b,s in spans if s==k]
  filt=f"fps=24,scale=1280:720,crop={w}:{h}:{x}:{y},select='"+'+'.join(f'between(n,{a},{b-1})' for a,b in blocks)+"',setpts=N/24/TB"
  sp.run(['ffmpeg','-v','error','-y','-i',src,'-vf',filt,'-an','-crf','12','-pix_fmt','yuv420p','-c:v','libx264',f'side{k}.mp4'],check=True)
if __name__=='__main__':split()
