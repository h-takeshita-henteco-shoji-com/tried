from pathlib import Path
import subprocess as sp,json,numpy as np
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',f]))
def extract(f,a,b):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-']),np.float32)
for f in ('feature.mp4','ambient.mp4','voice.mp4'):
 info=probe(f)
 streams={v['codec_type']:v for v in info['streams']}
 print(f,[(k,v.get('duration'),v.get('nb_frames')) for k,v in streams.items()],len(info['chapters']))
 assert int(streams['video']['nb_frames'])==14400 and abs(float(streams['audio']['duration'])-600)<.05
 assert len(info['chapters'])==10 and 'subtitle' in streams
for a,b,f in [(165,179,260),(179,190,261),(195,208.25,267),(323,337,262),(367,379,265),(379,391,'../audit9/pilot/emotion/C'),(391,407.625,266),(488,512.5,'../audit9/trio/dialogue')]:
 ref=extract(f'{f}.wav',0,b-a)
 y=extract('feature.mp4',a,b)
 from scipy.signal import correlate
 lag=correlate(y,ref,method='fft').argmax()-len(ref)+1
 print(f,'delay ms',lag/16,'correlation',round(np.corrcoef(y,ref)[0,1],3))
 assert abs(lag)<=160 and np.corrcoef(y,ref)[0,1]>.88
