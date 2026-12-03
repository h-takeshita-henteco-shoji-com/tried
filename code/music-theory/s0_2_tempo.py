"""段階0-2(#191): 同じ楽譜(Row, Row, Row Your Boat の 8分の6拍子)を、3つの速さで鳴らす。1つの速さに1ファイル。

BPM は、付点4分音符(8分音符3つ)を1拍として数える。低い音が拍の位置で鳴る(1小節に2回)。
ex19-a: 70 BPM / ex19-b: 100 BPM(ex13-a と同じ速さ) / ex19-c: 140 BPM
"""
import sys

from music21 import note

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
TUNE = [("C5", 3), ("C5", 3), ("C5", 2), ("D5", 1), ("E5", 3),
        ("E5", 2), ("D5", 1), ("E5", 2), ("F5", 1), ("G5", 6),
        ("C6", 1), ("C6", 1), ("C6", 1), ("G5", 1), ("G5", 1), ("G5", 1),
        ("E5", 1), ("E5", 1), ("E5", 1), ("C5", 1), ("C5", 1), ("C5", 1),
        ("G5", 2), ("F5", 1), ("E5", 2), ("D5", 1), ("C5", 6)]
BARS = ["C3"] * 6 + ["G2", "C3"]


def hz(n):
    return note.Note(n).pitch.frequency


for tag, bpm in (("a", 70), ("b", 100), ("c", 140)):
    beat = 60 / bpm          # 1拍(付点4分音符)の秒数
    e8 = beat / 3            # 8分音符の秒数
    events, t = [], 0.0
    for i, b in enumerate(BARS):
        for k in range(2):
            events.append((i * 2 * beat + k * beat, hz(b), beat * 0.9, 0.9 if k == 0 else 0.5))
    for n, ln in TUNE:
        events.append((t, hz(n), e8 * ln * 0.9, 0.8))
        t += e8 * ln
    print(write_events(f"{out}/ex19-{tag}-同じ楽譜を{bpm}BPMで.wav", events))
