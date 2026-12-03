"""段階0-2(#191): 同じ12個の4分音符を、2拍子と3拍子にまとめて聴き比べる。

拍子は、拍を何個ずつまとめるか。まとまりの最初の拍(強拍)を強く鳴らすと、まとまりが聞こえる。
ex04-2 / ex04-3: 4分の2拍子と4分の3拍子の楽譜。強拍にアクセント記号(>)を付ける。
    拍子の違う2段を1つの譜にすると、小節の数がそろわず MuseScore が読めないので、2つに分ける
ex04.wav: 2拍子(強 弱 | 強 弱 …) → 3拍子(強 弱 弱 | …)。音の高さはすべてド。強拍だけ大きく、低いドも重ねる
"""
import sys

from music21 import articulations, clef, meter, note, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
N = 12
BEAT = 0.5  # 1拍の秒数(1分に120拍)
C5, C3 = note.Note("C5").pitch.frequency, note.Note("C3").pitch.frequency

events, t = [], 0.0
for top in (2, 3):
    p = stream.Part()
    p.append(clef.TrebleClef())
    p.append(meter.TimeSignature(f"{top}/4"))
    for i in range(N):
        n = note.Note("C5", quarterLength=1)
        strong = i % top == 0
        if strong:
            n.articulations.append(articulations.Accent())
            events.append((t, C3, BEAT * 0.9, 0.8))
        p.append(n)
        events.append((t, C5, BEAT * 0.9, 1.0 if strong else 0.35))
        t += BEAT
    t += BEAT * 3
    print(export(p, f"{out}/ex04-{top}拍子", title=f"{top}拍子: 同じ12個の音を{top}つずつまとめる"))
print(write_events(f"{out}/ex04-2拍子と3拍子.wav", events))
