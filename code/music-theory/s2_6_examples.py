"""段階2-6(#209)の座学: 形式ごとの例を、楽譜と音にする(12平均律、ハ長調)。

ex14-ロンドン橋落ちた(一部形式): 8小節。a(1〜4小節、ソで区切る)+ a'(5〜8小節、ドで終わる)
ex15-きらきら星(三部形式): 12小節。A(1〜4)B(5〜8)A(9〜12)
ex16-きらきら星の変奏(変奏曲): 主題(A の4小節)→ 変奏1 リズムを細かく → 変奏2 飾りの音を足す → 変奏3 短調(ミ→ミ♭、ラ→ラ♭)。
  変奏の方法をまねて作った例で、モーツァルト「きらきら星変奏曲」の楽譜の書き起こしではない
ex17-モチーフの12小節のブルース(作例): 和音 I I I I | IV IV I I | V IV I I。旋律は A(1〜4)A(5〜8)B(9〜12)。
  A はモチーフをブルース・スケールで、B は答えの旋律で、ドで終わる(Claude が作った例)
旋律はどれも、広く歌われている形を学習のために書き起こした(ロンドン橋、きらきら星は伝承の旋律)
各曲: png、musicxml、mid と、音(wav、mp3)。音の低音は、小節ごとの和音の根音
使い方: python s2_6_examples.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import meter, note, stream

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
CENT = {"C": 0, "D": 200, "E-": 300, "E": 400, "F": 500, "G-": 600, "G": 700, "A-": 800, "A": 900, "B-": 1000, "B": 1100}
ROOT = {"I": 0, "IV": 500, "V": 700}
S, E8, DE, Q, DQ, H, W = 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 4.0


def cents(p):
    name, octv = p[:-1], int(p[-1])
    return CENT[name] + 1200 * (octv - 4)


def tone(c, sec, amp=0.6):
    t = np.arange(int(RATE * sec)) / RATE
    f = C4 * 2 ** (c / 1200)
    y = sum(a * np.sin(2 * np.pi * k * f * t) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    return amp * y * np.minimum(1, t / 0.01) * np.minimum(1, (sec - t) / 0.05)


def make(name, title, ts, sections, chords, beat=0.42):
    """sections: [(ラベル, [(音名 or 'r', 長さ)], 終わりの説明)]。chords: 小節ごとの和音(I, IV, V)。"""
    s = stream.Stream()
    s.append(meter.TimeSignature(ts))
    mel = []
    for label, seq, end in sections:
        for i, (p, d) in enumerate(seq):
            x = note.Rest(quarterLength=d) if p == "r" else note.Note(p, quarterLength=d)
            if i == 0 and label:
                x.addLyric(label)
            if i == len(seq) - 1 and end:
                x.addLyric(end, lyricNumber=2)
            s.append(x)
            mel.append(np.zeros(int(RATE * d * beat)) if p == "r" else tone(cents(p), d * beat))
    print(export(s, f"{out}/{name}", title=title))
    bar = int(ts.split("/")[0]) * beat
    mel = np.concatenate(mel)
    bass = np.concatenate([tone(ROOT[ch] - 1200 - (1200 if ROOT[ch] > 600 else 0), bar, 0.35) for ch in chords])
    n = max(len(mel), len(bass))
    y = np.zeros(n + int(RATE * 0.8))
    y[:len(mel)] += mel
    y[:len(bass)] += bass
    w = f"{out}/{name}.wav"
    _save(w, y, 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
    return y


# ---- ex14 ロンドン橋落ちた(一部形式、4分の2拍子) ----
lb1 = [("G4", DE), ("A4", S), ("G4", E8), ("F4", E8), ("E4", E8), ("F4", E8), ("G4", Q),
       ("D4", E8), ("E4", E8), ("F4", Q), ("E4", E8), ("F4", E8), ("G4", Q)]
lb2 = lb1[:7] + [("D4", Q), ("G4", Q), ("E4", Q), ("C4", Q)]
make("ex14-ロンドン橋落ちた(一部形式)", "「ロンドン橋落ちた」一部形式(8小節)", "2/4",
     [("a(前楽節)", lb1, "ソで区切る"), ("a'(後楽節)", lb2, "ドで終わる")],
     ["I", "I", "V", "I", "I", "I", "V", "I"])

# ---- ex15 きらきら星(三部形式、4分の4拍子) ----
tA = [("C4", Q), ("C4", Q), ("G4", Q), ("G4", Q), ("A4", Q), ("A4", Q), ("G4", H),
      ("F4", Q), ("F4", Q), ("E4", Q), ("E4", Q), ("D4", Q), ("D4", Q), ("C4", H)]
tB = [("G4", Q), ("G4", Q), ("F4", Q), ("F4", Q), ("E4", Q), ("E4", Q), ("D4", H)] * 2
CA = ["I", "IV", "IV", "I"]  # 小節ごとの和音(簡単な付け方)
CB = ["I", "V", "I", "V"]
make("ex15-きらきら星(三部形式)", "「きらきら星」三部形式(12小節)", "4/4",
     [("A", tA, "ドで閉じる"), ("B", tB, "レで止まる"), ("A", tA, "ドで閉じる")], CA + CB + CA)

# ---- ex16 きらきら星の変奏(変奏曲) ----
v1 = []  # 変奏1: 4分音符を16分音符4つに細かくする
for p, d in tA:
    v1 += [(p, S)] * int(d / S)
up = {"C4": "D4", "D4": "E4", "E4": "F4", "F4": "G4", "G4": "A4", "A4": "B4"}
v2 = []  # 変奏2: 4分音符を「元の音、上の隣の音」の8分音符2つにする(飾りの音)
for p, d in tA:
    v2 += [(p, E8), (up[p], E8)] if d == Q else [(p, d)]
minor = {"E4": "E-4", "A4": "A-4"}
v3 = [(minor.get(p, p), d) for p, d in tA]  # 変奏3: 短調(ミ→ミ♭、ラ→ラ♭)
make("ex16-きらきら星の変奏(変奏曲)", "「きらきら星」の主題と変奏(変奏の方法をまねた例)", "4/4",
     [("主題", tA, ""), ("変奏1 リズムを細かく", v1, ""), ("変奏2 飾りの音", v2, ""), ("変奏3 短調", v3, "")],
     CA * 4)

# ---- ex17 モチーフの12小節のブルース(作例) ----
bA = [("C4", Q), ("G4", Q), ("F4", Q), ("E-4", Q), ("C4", Q), ("F4", Q), ("E-4", Q), ("G4", Q),
      ("B-4", Q), ("G4", Q), ("F4", H), ("r", W)]
bB = [("G4", Q), ("B-4", Q), ("G4", Q), ("F4", Q), ("G-4", Q), ("F4", Q), ("E-4", Q), ("C4", Q),
      ("C4", W), ("r", W)]
make("ex17-モチーフの12小節のブルース(作例)", "モチーフの12小節のブルース(作例。I I I I | IV IV I I | V IV I I)", "4/4",
     [("A(1〜4小節)", bA, ""), ("A(5〜8小節)", bA, ""), ("B(9〜12小節)", bB, "ドで終わる")],
     ["I", "I", "I", "I", "IV", "IV", "I", "I", "V", "IV", "I", "I"], beat=0.36)
print("ok")
