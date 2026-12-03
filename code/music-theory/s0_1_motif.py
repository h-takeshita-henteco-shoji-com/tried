"""段階0-1(#190): 共通のモチーフの案を3つ作る。リズムは 0-2 で付けるので、長さはそろえる。

案1 アーチ: 1音ずつ上がって戻る。聖ヨハネ賛歌の「1音ずつ上がる」にちなむ。カノンにしやすい
案2 5度の跳躍: ドからソへ跳んで、半音を通って降りる。段階1の純正5度の聴き比べに使える
案3 ジグザグ: 3度上がって2度下がる型を繰り返す。型の繰り返しはリズムや反復の課題に向く
"""
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"

MOTIFS = {
    "案1 アーチ": ["C4", "D4", "E4", "F4", "G4", "E4", "D4", "C4"],
    "案2 5度の跳躍": ["C4", "G4", "F4", "E4", "D4", "E4", "C4"],
    "案3 ジグザグ": ["C4", "E4", "D4", "F4", "E4", "G4"],
}

wav = []
for i, (name, pitches) in enumerate(MOTIFS.items(), 1):
    s = stream.Part()
    s.append(clef.TrebleClef())
    s.append(meter.TimeSignature(f"{len(pitches)}/4"))
    s.timeSignature.style.hideObjectOnPrint = True
    for p in pitches:
        n = note.Note(p, quarterLength=1)
        s.append(n)
    export(s, f"{out}/motif{i}", title=name)
    wav += [(note.Note(p).pitch.frequency, 0.45) for p in pitches] + [([], 1.2)]
print(write_wav(f"{out}/motif-3案.wav", wav))
