import subprocess as sp,json,os
from pathlib import Path
tmp=Path(os.environ['F'])
def run(*args):
 return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror',*args])
def digest(path):
 return run('-i',path,'-frames:v','14400','-map','0:v','-an','-c:v','rawvideo','-f','hash','-')
old=digest('v11/feature.mp4')
new=digest('final/feature.mp4')
print('same frames',old==new,flush=True)
assert old==new
for file in ['feature','voice','ambient']:
 path='final/'+file+'.mp4'
 meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-of','json',path]))
 st={s['codec_type']:s for s in meta['streams']}
 print(file,st['video']['nb_frames'],st['audio']['duration'],len(meta['chapters']),flush=True)
 assert int(st['video']['nb_frames'])==14880 and abs(float(st['audio']['duration'])-620)<.03 and len(meta['chapters'])==11
 assert float(meta['chapters'][-1]['start_time'])==600
 assert run('-i',path,'-map','0:s','-f','srt','-').decode().strip()==Path('final/ja.srt').read_text().strip()
 tag=run('-i',path,'-map','0:v','-c','copy','-f','hash','-')
 if file=='feature':ref=tag
 else:assert tag==ref
