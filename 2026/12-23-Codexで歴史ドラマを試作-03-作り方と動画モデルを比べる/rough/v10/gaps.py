import subprocess as sp,re,glob
for f in sorted(glob.glob('v10line*.mp3')):
 out=sp.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=n=-37dB:d=0.115','-f','null','-'],stderr=sp.PIPE,text=True).stderr
 print(f,re.search(r'Duration: (.*?),',out)[1],[tuple(round(float(z),2) for z in y) for y in re.findall(r'silence_start: ([0-9.]+).*?silence_end: ([0-9.]+)',out,re.S)])
