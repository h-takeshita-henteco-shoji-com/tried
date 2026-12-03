"""段階0-2(#191): 「5/5 拍子」(全音符を5つに分けた音を5個で1小節)を鳴らす。

ふつうの楽譜では、4/4 の小節に4分音符の5連符を書いて表す。1小節の長さは 4/4 と同じで、中を5つに分ける。
ex08: 4/4(4分音符4つ)の小節と、5連符(5つ)の小節を並べた楽譜
ex08.wav: 4/4 を4小節 → 5つに分けた小節を4小節 → 両方を同時に4小節(高いドが5つ、低いソが4つ)
どれも1小節は2.4秒で同じ。小節の頭を強く鳴らす
"""
import sys

from music21 import articulations, clef, meter, note, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BAR = 2.4
C5, G4, C3 = (note.Note(n).pitch.frequency for n in ("C5", "G4", "C3"))

p = stream.Part()
p.append(clef.TrebleClef())
p.append(meter.TimeSignature("4/4"))
for n_in_bar in (4, 4, 5, 5):
    m = stream.Measure()
    for i in range(n_in_bar):
        n = note.Note("C5", quarterLength=4 / n_in_bar)
        if i == 0:
            n.articulations.append(articulations.Accent())
        m.append(n)
    p.append(m)
print(export(p, f"{out}/ex08-4つと5つ", title="同じ1小節を、4つに分ける(4/4)と5つに分ける(5連符)"))


def bars(events, t, count, n_in_bar, freq, vol):
    for b in range(count):
        for i in range(n_in_bar):
            start = t + b * BAR + i * BAR / n_in_bar
            if i == 0:
                events.append((start, C3, 0.2, 0.8))
            events.append((start, freq, BAR / n_in_bar * 0.85, vol if i == 0 else vol * 0.45))
    return t + count * BAR


events, t = [], 0.0
t = bars(events, t, 4, 4, C5, 1.0) + 1.2
t = bars(events, t, 4, 5, C5, 1.0) + 1.2
bars(events, t, 4, 5, C5, 1.0)
bars(events, t, 4, 4, G4, 0.8)
print(write_events(f"{out}/ex08-4つと5つ.wav", events))
