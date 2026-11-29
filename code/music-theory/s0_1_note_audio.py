"""段階0-1(#190): note の記事に埋め込む音を作り、MP3 に変換する。

note の記事に入れられる音声は MP3 と AAC だけなので、WAV から MP3 に変換する。
新しく作る音:
    ex32: ドとミ(3度)を、きれいな比(5/4倍)→ 12平均律(2の12分の4乗倍)の順に鳴らす
    motif: 共通のモチーフを12平均律で鳴らす
"""
import subprocess
import sys

from music21 import pitch

from motif import MOTIF
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63

write_wav(f"{out}/ex32-3度のきれいな比と12平均律.wav", [
    ([C4, C4 * 5 / 4], 3.0), ([], 0.8),
    ([C4, C4 * 2 ** (4 / 12)], 3.0),
])
write_wav(f"{out}/motif-ド-ソ-ファ-ミ-レ-ファ-ミ-ソ.wav",
          [(pitch.Pitch(n).frequency, 0.5) for n in MOTIF] + [([], 0.6)]
          + [(pitch.Pitch(n).frequency, 0.5) for n in MOTIF])

NOTE_AUDIO = [
    "ex04-基準を変えたドレミ",
    "ex23-半音の位置を変えた音階",
    "ex26-ピタゴラス音律と12平均律の5度",
    "ex32-3度のきれいな比と12平均律",
    "q4-聴き分け",
    "motif-ド-ソ-ファ-ミ-レ-ファ-ミ-ソ",
]
for name in NOTE_AUDIO:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{out}/{name}.wav",
                    "-codec:a", "libmp3lame", "-b:a", "192k", f"{out}/{name}.mp3"], check=True)
    print(name + ".mp3")
