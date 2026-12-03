"""段階0-2(#191): リズムの「表(おもて)」と「裏(うら)」を鳴らし分ける。

表: 拍そのもの(「イチ・ニ・サン・シ」の数字の位置)。裏: 拍と拍のちょうど真ん中(「ト」の位置)。
4/4拍子、1拍0.5秒。どの部分も、拍の位置に低いドの手拍子役を鳴らし、その上に高い音を重ねる。
ex11.wav: 表だけ高い音 4小節 → 裏だけ高い音 4小節 → 2拍目と4拍目を強く(アフタービート) 4小節
"""
import sys

from music21 import note

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BEAT = 0.5
C3, G4, C5 = (note.Note(n).pitch.frequency for n in ("C3", "G4", "C5"))

events, t = [], 0.0
for part in ("表", "裏", "後"):
    for b in range(16):  # 4小節 × 4拍
        s = t + b * BEAT
        events.append((s, C3, 0.2, 0.9 if b % 4 == 0 else 0.6))  # 拍の位置(表)
        if part == "表":
            events.append((s, C5, 0.2, 0.8))
        elif part == "裏":
            events.append((s + BEAT / 2, C5, 0.2, 0.8))
        elif b % 2 == 1:  # 2拍目と4拍目
            events.append((s, G4, 0.25, 1.0))
    t += 16 * BEAT + 1.2
print(write_events(f"{out}/ex11-表と裏.wav", events))
