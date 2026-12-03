"""段階0-2(#191): 2拍と3拍のまとまりが混ざるリズムを鳴らす。

ex06-a: 5拍子を「3+2」に分ける(強 弱 弱 強 弱 | …)。Take Five と同じまとめ方
ex06-b: 同じ6つの音を「3つずつ2組」と「2つずつ3組」に、1小節ごとに交互にまとめる。
    ミュージカル「ウエスト・サイド・ストーリー」の「アメリカ」で知られる形(8分の6拍子と4分の3拍子の交互)
どちらも音の高さはド。まとまりの最初の音だけ大きくし、低いドを重ねる。
ex06.wav: a を4小節 → b を8小節
"""
import sys

from music21 import note

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C5, C3 = note.Note("C5").pitch.frequency, note.Note("C3").pitch.frequency


def play(groups, unit, t, events):
    """groups はまとまりの大きさの並び。unit は音1つの秒数。"""
    for g in groups:
        for k in range(g):
            strong = k == 0
            if strong:
                events.append((t, C3, unit * 0.9, 0.8))
            events.append((t, C5, unit * 0.9, 1.0 if strong else 0.35))
            t += unit
    return t


events, t = [], 0.0
t = play([3, 2] * 4, 0.36, t, events)
t += 1.5
t = play([3, 3, 2, 2, 2] * 4, 0.22, t, events)
print(write_events(f"{out}/ex06-2拍と3拍が混ざる.wav", events))
