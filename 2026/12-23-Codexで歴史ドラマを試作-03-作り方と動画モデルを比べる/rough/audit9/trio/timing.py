"""最初の構図のまま4発言をつなぐ。元映像は30fps、出力は24fps。"""
from speech import sp,spans
# 638コマ目から別の構図に変わるため使わない。
boundaries=[0,262,480,575,638]
graph=[]
for i,(a,b,_) in enumerate(spans):
 lo,hi=boundaries[i:i+2]
 graph.append(f'[0:v]trim=start_frame={lo}:end_frame={hi},settb=1/24000,setpts=N*1000*{b-a}/{hi-lo},fps=24,tpad=stop_mode=clone:stop_duration=0.2,trim=end_frame={b-a},setpts=PTS-STARTPTS[v{i}]')
graph.append('[v0][v1][v2][v3]concat=n=4:v=1:a=0[out]')
sp.run(['ffmpeg','-y','-v','error','-i','../../motion/257.mp4','-filter_complex',';'.join(graph),'-map','[out]','-an','-crf','12','-preset','veryfast','-c:v','libx264','-pix_fmt','yuv420p','acting.mp4'],check=True)
