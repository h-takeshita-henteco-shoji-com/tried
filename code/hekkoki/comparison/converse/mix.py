"""python mix.py 音声のフォルダ 連番のフォルダ 出力.mp4 [場面の名前] : 場面の時刻に台詞を置き、映像と合わせる(#281)。ffmpeg を使う。"""

import importlib
import subprocess
import sys
from pathlib import Path

voice, frames, out = [Path(p) for p in sys.argv[1:4]]
S = importlib.import_module(sys.argv[4] if len(sys.argv) > 4 else "scene3")
first = min(int(p.stem[1:]) for p in frames.glob("f*.png"))
cmd = ["ffmpeg", "-v", "error", "-y", "-framerate", "24", "-start_number", str(first), "-i", str(frames / "f%04d.png")]
for x in S.LINES:
    cmd += ["-i", str(voice / f"{x['name']}.wav")]
mix = "".join(f"[{i + 1}:a]aresample=48000,adelay={round(x['at'] * 1000)}:all=1[a{i}];" for i, x in enumerate(S.LINES))
mix += "".join(f"[a{i}]" for i in range(len(S.LINES))) + f"amix=inputs={len(S.LINES)}:normalize=0,apad=whole_dur={S.END}[a]"
subprocess.run([*cmd, "-filter_complex", mix, "-map", "0:v", "-map", "[a]", "-t", str(S.END), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
