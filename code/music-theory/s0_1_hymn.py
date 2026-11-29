"""段階0-1(#190): 聖ヨハネ賛歌の第1節を五線譜にする。

出典: Wikimedia Commons「Ut queant.jpg」(Pierre-Étienne Nataf、CC BY-SA 3.0)の現代譜を読み取った。
https://commons.wikimedia.org/wiki/File:Ut_queant.jpg
旋律そのものは中世の聖歌で、著作権はない。

グレゴリオ聖歌には拍子がないため、拍子記号は書かず、半行(句)ごとに区切る。
音の長さはすべて同じにし、1つの音節に複数の音が付く所はスラーでつなぐ。
6つの句の最初の音(ut re mi fa sol la)を赤くする。
"""
import sys

from music21 import bar, clef, meter, note, spanner, stream

from hymn import PHRASES
from score import export

out = sys.argv[1] if len(sys.argv) > 1 else "out"


part = stream.Part()
for i, phrase in enumerate(PHRASES):
    m = stream.Measure()
    if i == 0:
        m.append(clef.TrebleClef())
    count = sum(len(p) if isinstance(p, list) else 1 for p, _ in phrase)
    ts = meter.TimeSignature(f"{count}/4")
    ts.style.hideObjectOnPrint = True
    m.append(ts)
    for j, (pitches, syl) in enumerate(phrase):
        group = pitches if isinstance(pitches, list) else [pitches]
        notes = []
        for k, p in enumerate(group):
            n = note.Note(p, quarterLength=1)
            n.stemDirection = "noStem"
            if k == 0:
                n.lyric = syl
                if j == 0 and i < 6:
                    n.style.color = "#d00000"
            notes.append(n)
            m.append(n)
        if len(notes) > 1:
            m.insert(0, spanner.Slur(notes))
    m.rightBarline = bar.Barline("final" if i == len(PHRASES) - 1 else "short")
    part.append(m)

export(part, f"{out}/ex10-聖ヨハネ賛歌-第1節", title="聖ヨハネ賛歌(Ut queant laxis) 第1節")
