"""段階2-2(#205)の作曲課題: 共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)に、上がるときと下がるときの規則を付ける。

サをドに置いたバイラヴの音(ド レ♭ ミ ファ ソ ラ♭ シ)を使う。モチーフの音の動きは
ド↑ソ↓ファ↓ミ↓レ↑ファ↓ミ↑ソ(↑上がる、↓下がる)。
案A 音だけバイラヴにする: レをレ♭にする。ド ソ ファ ミ レ♭ ファ ミ ソ(バイラヴは上がりも下がりも7音なので、規則はない)
案B 上がりの規則を付ける: 「上がる動きでは、レ♭とラ♭を使わない(その音へ上がって着かない、その音から上がって出ない)。
     下がる動きでは、7つの音をすべて使ってよい」。ビームパラーシーが上がりでレとダを飛ばすのにならった、自作の規則。
     モチーフの レ♭→ファ が、レ♭から上がって出るので規則に反する。レ♭からはドへ下りてから上がる:
     ド ソ ファ ミ レ♭ ド ファ ミ ソ(9音)
案C バイラヴの決まりで終える: 案Aのあとに、バイラヴのパカド(ガ マ ダ ダ パ、ガ マ レ レ サ)を置き、
     ダ(ラ♭、いちばん重い音)とレ(レ♭)を揺らす(アンドラン): … ソ | ミ ファ ラ♭ ラ♭~ ソ | ミ ファ レ♭ レ♭~ ド

音は、低いサとパを鳴らし続ける(タンプーラの代わり)。揺れの深さと速さは s2_2_lecture.py と同じ(推論で決めた値)。
ex08-3つの案の楽譜(png, musicxml, mid)、ex09-3つの案の音(案A → 案B → 案C)
使い方: python s2_2_motif.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import meter, note, stream

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# (音名, 長さ(4分音符=1), 揺らすか)
A = [("C4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("D-4", 1), ("F4", 1), ("E4", 1), ("G4", 1)]
B = [("C4", 1), ("G4", 1), ("F4", 1), ("E4", 1), ("D-4", 1), ("C4", 1), ("F4", 1), ("E4", 1), ("G4", 2)]
C = A[:-1] + [("G4", 2), ("E4", 1), ("F4", 1), ("A-4", 1), ("A-4", 2, True), ("G4", 2),
              ("E4", 1), ("F4", 1), ("D-4", 1), ("D-4", 2, True), ("C4", 3)]
A = A[:-1] + [("G4", 2)]
JA = {"C": "ド", "D": "レ", "E": "ミ", "F": "ファ", "G": "ソ", "A": "ラ", "B": "シ"}


def ja(n):
    return JA[n[0]] + ("♭" if "-" in n else "")


s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for notes, lab in [(A, "案A"), (B, "案B"), (C, "案C")]:
    for i, (n, d, *a) in enumerate(notes):
        x = note.Note(n, quarterLength=d)
        x.addLyric(ja(n))
        if a:
            x.addLyric("揺らす")
        if i == 0:
            x.addLyric(lab)
        s.append(x)
    used = sum(d for _, d, *_ in notes)
    rest = (4 - used % 4) % 4 or 0
    if rest:
        s.append(note.Rest(quarterLength=rest))
print(export(s, f"{out}/ex08-3つの案の楽譜", title="モチーフに上がりと下がりの規則を付ける(サ＝ド、バイラヴの音)"))


# 音: s2_2_lecture.py と同じ作り方
def voice(fc, amp=1.0):
    ph = 2 * np.pi * np.cumsum(fc) / RATE
    y = sum(a * np.sin(k * ph) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    t = np.arange(len(fc)) / RATE
    return amp * y * np.minimum(1, t / 0.03) * np.minimum(1, (len(fc) / RATE - t) / 0.08)


def hz(n):
    from music21 import pitch
    return pitch.Pitch(n).frequency


BEAT = 0.5  # 4分音符 ＝ 120


def mel(notes):
    parts = []
    for n, d, *a in notes:
        t = np.arange(int(RATE * d * BEAT)) / RATE
        cents = (-15 - 15 * np.cos(2 * np.pi * 1.2 * t)) if a else np.zeros_like(t)
        parts.append(voice(hz(n) * 2 ** (cents / 1200)))
    return np.concatenate(parts)


body = np.concatenate([np.concatenate([mel(x), np.zeros(int(RATE * 1.2))]) for x in (A, B, C)])
lead = int(RATE * 1.5)
total = len(body) + lead + RATE
t = np.full(total, 1.0)
y = voice(t * hz("C3"), 0.35) + voice(t * hz("G3"), 0.25)
y[lead:lead + len(body)] += body
w = f"{out}/ex09-3つの案の音.wav"
_save(w, y, 0.3)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
