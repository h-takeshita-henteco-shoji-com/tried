"""段階0-2(#191): 同じ和音の進み方を、ワルツ(3拍子)と行進曲(2拍子)の伴奏で鳴らす。

ワルツの伴奏は、1拍目に低い音、2・3拍目に和音を軽く鳴らす(ズン・チャッ・チャッ)。
行進曲の伴奏は、1拍目に低い音、2拍目に和音(ズン・チャッ)。
和音は ド ミ ソ(C) → ソ シ レ ファ(G7) の繰り返し。1小節に1つの和音。
ex05.wav: ワルツ8小節 → 行進曲8小節
"""
import sys

from music21 import note

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BEAT = 0.42  # 1拍の秒数
CHORDS = [("C3", ["E4", "G4", "C5"]), ("C3", ["E4", "G4", "C5"]),
          ("G2", ["F4", "G4", "B4"]), ("G2", ["F4", "G4", "B4"])] * 2


def hz(n):
    return note.Note(n).pitch.frequency


events, t = [], 0.0
for beats in (3, 2):
    for bass, chord in CHORDS:
        events.append((t, hz(bass), BEAT * 0.9, 1.0))
        for b in range(1, beats):
            events += [(t + b * BEAT, hz(c), BEAT * 0.5, 0.35) for c in chord]
        t += beats * BEAT
    t += 1.5
print(write_events(f"{out}/ex05-ワルツと行進曲の伴奏.wav", events))
