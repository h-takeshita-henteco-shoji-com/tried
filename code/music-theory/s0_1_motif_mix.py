"""段階0-1(#190): 学習者の選択「案2の始まり、案3の終わり」の組み合わせを3通り作る。

案2: ド ソ ファ ミ レ ミ ド / 案3: ド ミ レ ファ ミ ソ
組合せA: 案2の最後のドだけを、案3の終わり「ミ ソ」に替える(7音)
組合せB: 案2の前半4音 + 案3の後半3音「ファ ミ ソ」(7音)
組合せC: 案2の前半4音 + 案3の後半4音「レ ファ ミ ソ」(8音)
"""
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"

MIX = {
    "組合せA": ["C4", "G4", "F4", "E4", "D4", "E4", "G4"],
    "組合せB": ["C4", "G4", "F4", "E4", "F4", "E4", "G4"],
    "組合せC": ["C4", "G4", "F4", "E4", "D4", "F4", "E4", "G4"],
}

wav = []
for key, pitches in MIX.items():
    s = stream.Part()
    s.append(clef.TrebleClef())
    s.append(meter.TimeSignature(f"{len(pitches)}/4"))
    s.timeSignature.style.hideObjectOnPrint = True
    for p in pitches:
        s.append(note.Note(p, quarterLength=1))
    export(s, f"{out}/motif-mix-{key[-1]}", title=key)
    wav += [(note.Note(p).pitch.frequency, 0.45) for p in pitches] + [([], 1.2)]
print(write_wav(f"{out}/motif-mix-3通り.wav", wav))
