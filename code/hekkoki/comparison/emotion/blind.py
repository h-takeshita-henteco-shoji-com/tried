"""python blind.py 作業フォルダ 出力先 [種] : 表現の名前を隠し、0.25秒ごとの24コマを1枚に並べる(#279)。別のAIに読み取らせるときに使う。

出力: 01.jpg … と、答え key.json(読み手には渡さない場所に置く)。平静も混ぜる。
"""

import json
import random
import subprocess
import sys
from pathlib import Path

work, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
clips = json.loads((work / "clips.json").read_text())
random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 279).shuffle(clips)
for i, c in enumerate(clips, 1):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(work / "mp4" / f"{c['name']}.mp4"), "-vf", "fps=4,crop=560:560:80:10,scale=320:320,tile=6x4:padding=4", "-frames:v", "1", "-q:v", "3", str(out / f"{i:02d}.jpg")], check=True)
(work / "key.json").write_text(json.dumps({f"{i:02d}": c["name"] for i, c in enumerate(clips, 1)}, ensure_ascii=False, indent=1))
print(len(clips))
