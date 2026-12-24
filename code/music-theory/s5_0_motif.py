"""段階5-0(#261)の作曲課題: モチーフ(ド ソ ファ ミ レ ファ ミ ソ)をハ長調・イ短調・ハ短調で書き、短調では導音を使う。

どの調でも、モチーフ(2小節)のあとに、導音から主音へ着く2小節を足して、4小節の1まとまりにする。
- ハ長調: ド ソ ファ ミ | レ ファ ミ ソ | ファ ミ レ シ | ド(導音 シ → ド)
- イ短調(平行調): 白鍵の上で2つ下へずらす。ラ ミ レ ド | シ レ ド ミ | レ ド シ ソ♯ | ラ(導音 ソ♯ → ラ。和声的短音階)
- ハ短調(同主調): ミ を ミ♭ に。ド ソ ファ ミ♭ | レ ファ ミ♭ ソ | ファ ミ♭ レ シ | ド(導音 シ → ド。和声的短音階)
低音は小節ごとに 主和音 → 属和音 → 属和音 → 主和音 の根音(Claude が付けた)
案A 3つの調を順に並べる(課題そのもの)
案B イ短調 → ハ長調 → イ短調(平行調を行き来する。「エリーゼのために」の A → B → A にならう)
案C ハ短調 → ハ短調 → ハ長調(同主調で暗から明へ。「運命」や「トルコ行進曲」にならう)
ex18-3つの案の楽譜(png, musicxml, mid)、ex19-3つの案の音(案A → 案B → 案C。12平均律)
使い方: python s5_0_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import key, meter, note, stream

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
SEMI = {"C": 0, "D": 2, "E-": 3, "E": 4, "F": 5, "G#": 8, "G": 7, "A": 9, "B": 11}

PH = {
    "ハ長調": (["C4", "G4", "F4", "E4", "D4", "F4", "E4", "G4", "F4", "E4", "D4", "B3"], "C4", 0, 7),
    "イ短調": (["A3", "E4", "D4", "C4", "B3", "D4", "C4", "E4", "D4", "C4", "B3", "G#3"], "A3", -3, 4),
    "ハ短調": (["C4", "G4", "F4", "E-4", "D4", "F4", "E-4", "G4", "F4", "E-4", "D4", "B3"], "C4", 0, 7),
}
PLANS = {"A": ["ハ長調", "イ短調", "ハ短調"], "B": ["イ短調", "ハ長調", "イ短調"], "C": ["ハ短調", "ハ短調", "ハ長調"]}
LEAD = {"ハ長調": "B3", "イ短調": "G#3", "ハ短調": "B3"}


def semi(p):
    name, octv = p[:-1], int(p[-1])
    return SEMI[name] + 12 * (octv - 4)


# 楽譜
s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for plan, keys in PLANS.items():
    for j, k in enumerate(keys):
        quarters, final, _, _ = PH[k]
        for i, p in enumerate(quarters):
            n = note.Note(p.replace("#", "#"), quarterLength=1)
            if i == 0:
                n.addLyric((f"案{plan} " if j == 0 else "") + k)
            if p == LEAD[k] and i == len(quarters) - 1:
                n.addLyric("導音", lyricNumber=2)
            s.append(n)
        s.append(note.Note(final, quarterLength=4))
print(export(s, f"{out}/ex18-3つの案の楽譜", title="モチーフを3つの調で(案A 順に並べる、案B 平行調を行き来、案C 同主調で暗から明へ)"))


# 音
def tone(sm, sec, amp=0.55):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (sm / 12)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.06)


BEAT = 0.42


def phrase(k):
    quarters, final, tonic, dom = PH[k]
    mel = np.concatenate([tone(semi(p), BEAT) for p in quarters] + [tone(semi(final), 4 * BEAT)])
    roots = [tonic, tonic + dom, tonic + dom, tonic]
    bass = np.concatenate([tone(r - 24 + (12 if r - 24 < -27 else 0), 4 * BEAT, 0.33) for r in roots])
    return mel + bass


gap = np.zeros(int(RATE * 1.2))
parts = []
for plan, keys in PLANS.items():
    parts += [np.concatenate([phrase(k) for k in keys]), gap]
w = f"{out}/ex19-3つの案の音.wav"
_save(w, np.concatenate(parts), 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
