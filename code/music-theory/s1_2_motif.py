"""段階1-2(#197)の作曲課題: 共通のモチーフ(motif.py)を、ピタゴラス音律と平均律で聴き比べる。

モチーフ ド ソ ファ ミ レ ファ ミ ソ(ド4 ＝ 261.63Hz から)を、1音0.6秒で鳴らす。
ピタゴラス音律: ド 1、レ 9/8、ミ 81/64、ファ 4/3、ソ 3/2。平均律: 半音 n 個上を 2^(n/12) 倍。
メロディーだけでは違いが聞き取りにくかったので、ペロタンの曲にならって低い声部を重ねる案も作る。案は AI(Claude)が決めた。
  案A: メロディーだけ
  案B: 1オクターブ下のド(ド3)を伸ばし続け、その上でメロディーを鳴らす(ペロタンの低い声部のように)
  案C: メロディーの5度下を、もう1つの声部として同時に鳴らす(5度で平行に動く。ピタゴラス音律では ×2/3、平均律では半音7個下)

ex16-モチーフをピタゴラス音律と平均律で: 案A → 案B → 案C の順。各案で ピタゴラス音律 → 0.6秒の無音 → 平均律、案の間は1.2秒の無音

使い方: python s1_2_motif.py <出力フォルダ>
"""
import subprocess
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
PYTH = {"ド": 1, "レ": 9 / 8, "ミ": 81 / 64, "ファ": 4 / 3, "ソ": 3 / 2}
SEMI = {"ド": 0, "レ": 2, "ミ": 4, "ファ": 5, "ソ": 7}
MOTIF = ["ド", "ソ", "ファ", "ミ", "レ", "ファ", "ミ", "ソ"]
DUR = 0.6


def f(name, pyth):
    return C4 * (PYTH[name] if pyth else 2 ** (SEMI[name] / 12))


def case(kind, pyth):
    notes = []
    for i, n in enumerate(MOTIF):
        m = f(n, pyth)
        d = DUR * (2 if i == len(MOTIF) - 1 else 1)
        if kind == "A":
            notes.append((m, d))
        elif kind == "B":
            notes.append(([C4 / 2, m], d))
        else:
            low = m * 2 / 3 if pyth else m * 2 ** (-7 / 12)
            notes.append(([low, m], d))
    return notes


notes = []
for kind in "ABC":
    notes += case(kind, True) + [([], 0.6)] + case(kind, False) + [([], 1.2)]
wav = write_wav(f"{out}/ex16-モチーフをピタゴラス音律と平均律で.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print(wav)
