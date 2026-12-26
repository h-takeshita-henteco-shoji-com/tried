from prepare import pcm,save,sp,np
# 24コマ毎秒、48kHzの音声は各コマに2000サンプル
edges=[0,108,164,214,288]
for side in (0,1):
 blocks=[(edges[i],edges[i+1]) for i in (side,side+2)]
 filt=f"fps=24,scale=1280:720,crop=640:720:{640*side}:0,select='"+'+'.join(f'between(n,{a},{b-1})' for a,b in blocks)+"',setpts=N/24/TB"
 sp.run(['ffmpeg','-v','error','-y','-i','../../../motion/256.mp4','-vf',filt,'-an','-crf','12','-pix_fmt','yuv420p','-c:v','libx264',f'side{side}.mp4'],check=True)
 for tag in ('B','C'):
  x=pcm(tag+'.wav')
  save(f'{tag}{side}.wav',np.concatenate([x[2000*a:2000*b] for a,b in blocks]))
