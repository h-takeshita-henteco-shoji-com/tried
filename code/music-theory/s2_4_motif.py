"""段階2-4(#207)の作曲課題: 共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、日本の4つの音階で書く。

4つの音階は、どれもドから: 核音は ド ファ ソ ド。中間音は、下の枠(ド〜ファ)と上の枠(ソ〜ド)に1つずつ。
モチーフの ド ソ ファ は、4つの音階のどれでも核音なので、そのまま残る。
残る ミ と レ は、下の枠(ド〜ファ)の中の音。枠の中には中間音が1つしかないので、ミとレをどう置き換えるかを案にする。
案A ミもレも中間音にする(ミ レ が同じ音の2回になる)
案B ミを中間音、レを下の核音ドにする(下がる動きを残す)
案C 案B のあと、上の枠も使って終わる: 最後のソから、上の中間音を通って上のドへ上がる
4つの音階を、民謡 → 律 → 都節 → 琉球 の順に並べる。12平均律で鳴らし、低いドを鳴らし続ける。

ex08-3つの案の楽譜(png, musicxml, mid)、ex09-3つの案の音(案A → 案B → 案C、それぞれ4つの音階)
使い方: python s2_4_motif.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import meter, note, pitch, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63

# 音階: (名前, 下の中間音, 上の中間音) 半音の番号(ド=0)
SCALES = [("民謡", 3, 10), ("律", 2, 9), ("都節", 1, 8), ("琉球", 4, 11)]
SPELL = {0: "C4", 1: "D-4", 2: "D4", 3: "E-4", 4: "E4", 5: "F4", 7: "G4", 8: "A-4", 9: "A4", 10: "B-4", 11: "B4", 12: "C5"}
JA = {0: "ド", 1: "レ♭", 2: "レ", 3: "ミ♭", 4: "ミ", 5: "ファ", 7: "ソ", 8: "ラ♭", 9: "ラ", 10: "シ♭", 11: "シ", 12: "ド"}


def plan(name, lo, hi):
    """(半音の番号, 拍) の並び。"""
    if name == "A":
        seq = [0, 7, 5, lo, lo, 5, lo, 7]
    else:
        seq = [0, 7, 5, lo, 0, 5, lo, 7]
    notes = [(s, 1) for s in seq[:-1]] + [(seq[-1], 2)]
    if name == "C":
        notes = [(s, 1) for s in seq] + [(hi, 1), (12, 2)]
    return notes


s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for p in "ABC":
    for k, (sname, lo, hi) in enumerate(SCALES):
        notes = plan(p, lo, hi)
        for i, (n, d) in enumerate(notes):
            x = note.Note(pitch.Pitch(SPELL[n]), quarterLength=d)
            x.addLyric(JA[n])
            if i == 0:
                x.addLyric(f"案{p} {sname}" if k == 0 else sname)
            s.append(x)
        used = sum(d for _, d in notes)
        rest = (4 - used % 4) % 4
        if rest:
            s.append(note.Rest(quarterLength=rest))
print(export(s, f"{out}/ex08-3つの案の楽譜", title="モチーフを日本の4つの音階で書く(主音ド。民謡 → 律 → 都節 → 琉球)"))

BEAT = 0.45
ev, t = [], 0.0
for p in "ABC":
    start = t
    for sname, lo, hi in SCALES:
        for n, d in plan(p, lo, hi):
            ev.append((t, C4 * 2 ** (n / 12), d * BEAT, 1.0))
            t += d * BEAT
        t += 0.5
    ev.append((start, C4 / 2, t - start, 0.4))
    t += 1.2
w = write_events(f"{out}/ex09-3つの案の音.wav", ev)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
