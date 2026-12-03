"""段階0-2(#191): 「きらきら星」の最初の4小節(4分の2拍子)を、左手の音の長さだけ変えて3通りに鳴らす。

右手のメロディー(ド ド ソ ソ ラ ラ ソー)は3通りとも同じ。左手だけを変える。
    ex03-a: 左手なし(テーマ)
    ex03-b: 左手が16分音符(1拍に4つ)
    ex03-c: 左手が3連符(1拍に3つ)
左手の音形は、和音の音を順に弾くだけの簡単なもの。モーツァルトの楽譜を写したものではない。
ex03.wav: a → b → c の順に鳴らす
"""
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# 右手: (音, 拍)。4分の2拍子で4小節
MELODY = [("C5", 1), ("C5", 1), ("G5", 1), ("G5", 1), ("A5", 1), ("A5", 1), ("G5", 2)]
# 1拍ごとの和音。ド ミ ソ(C)と、ド ファ ラ(F)
CHORDS = ["C", "C", "C", "C", "F", "F", "C", "C"]
SIXTEENTH = {"C": ["C3", "G3", "E3", "G3"], "F": ["C3", "A3", "F3", "A3"]}
TRIPLET = {"C": ["C3", "E3", "G3"], "F": ["C3", "F3", "A3"]}

VERSIONS = {
    "a": ("テーマ(左手なし)", None),
    "b": ("左手が16分音符(1拍に4つ)", SIXTEENTH),
    "c": ("左手が3連符(1拍に3つ)", TRIPLET),
}
BEAT = 0.6  # 1拍の秒数(1分に100拍)

events, t0 = [], 0.0
for key, (title, pattern) in VERSIONS.items():
    rh, lh = stream.Part(), stream.Part()
    rh.append(clef.TrebleClef())
    lh.append(clef.BassClef())
    for p in (rh, lh):
        p.append(meter.TimeSignature("2/4"))
    t = t0
    for pitch, beats in MELODY:
        rh.append(note.Note(pitch, quarterLength=beats))
        events.append((t, note.Note(pitch).pitch.frequency, beats * BEAT * 0.95, 1.0))
        t += beats * BEAT
    for b, ch in enumerate(CHORDS):
        if pattern is None:
            break
        figure = pattern[ch]
        ql = 1 / len(figure)
        for k, pitch in enumerate(figure):
            lh.append(note.Note(pitch, quarterLength=ql))
            events.append((t0 + (b + k * ql) * BEAT, note.Note(pitch).pitch.frequency, ql * BEAT * 0.9, 0.55))
    sc = stream.Score()
    sc.insert(0, rh)
    if pattern is not None:  # テーマは右手の段だけを描く
        sc.insert(0, lh)
    print(export(sc, f"{out}/ex03-{key}-きらきら星", title=title))
    t0 += len(CHORDS) * BEAT + 1.5
print(write_events(f"{out}/ex03-きらきら星を3通りに.wav", events))
