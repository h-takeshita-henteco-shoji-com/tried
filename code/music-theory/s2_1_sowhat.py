"""段階2-1(#204)の作曲課題の完成候補: 案Cに、リズムと「So What」のような和音の答えを付ける。

「So What」では、ベースが短いメロディーを弾き、ピアノが2つの和音で答える。答えの和音は、
完全4度を3つ積み、上に長3度を重ねた5音(So What コード)(Wikipedia「So What (composition)」英語版)。
原曲の D ドリアの答えは、ミ ラ レ ソ シ → レ ソ ド ファ ラ(全音下へ)。ここでは中心をドにするので、
  ドリア: レ ソ ド ファ ラ → ド ファ シ♭ ミ♭ ソ(全音下へ。原曲と同じ形を全音下げた)
  フリギア: ファ シ♭ ミ♭ ラ♭ ド → ド ファ シ♭ ミ♭ ソ(ドのフリギアの音だけで4度を積む。原曲の「全音下」の形は、
            フリギアの音だけでは作れないので、2つ目の和音を中心のドの上に置いた)
旋律(案C の12音)は、低い音域でベースが弾く。3つの区切りに分け、区切りごとに和音が2回答える。
  区切り1: ド ソ ファ ミ♭ / 区切り2: レ(フリギアはレ♭) ファ ミ♭ ソ / 区切り3: ラ(フリギアはレ♭) ソ(ミ♭) ミ♭(レ♭) ド
リズム: 1小節目に旋律(付点4分・8分・4分・4分)、2小節目の3拍目と4拍目に和音。テンポ 4分音符=132。
最後の区切りは、旋律の最後のドを伸ばし、そのあとに答えの和音を鳴らす。

ex27-完成-So Whatの形の楽譜(png, musicxml, mid): 上の段がピアノの和音、下の段がベースの旋律(ドリア → フリギア)
ex28-完成-So Whatの形の音: ドリア → フリギア

使い方: python s2_1_sowhat.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import tie, chord, clef, instrument, meter, note, pitch, stream, tempo

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
BPM = 132
BEAT = 60 / BPM

MEL = {"ドリア": [["C3", "G3", "F3", "E-3"], ["D3", "F3", "E-3", "G3"], ["A3", "G3", "E-3", "C3"]],
       "フリギア": [["C3", "G3", "F3", "E-3"], ["D-3", "F3", "E-3", "G3"], ["D-3", "E-3", "D-3", "C3"]]}
ANS = {"ドリア": (["D4", "G4", "C5", "F5", "A5"], ["C4", "F4", "B-4", "E-5", "G5"]),
       "フリギア": (["F4", "B-4", "E-5", "A-5", "C6"], ["C4", "F4", "B-4", "E-5", "G5"])}
RHY = [1.5, 0.5, 1, 1]  # 1小節目の旋律の長さ(拍)

score = stream.Score()
pno, bass = stream.Part(), stream.Part()
pno.insert(0, instrument.Piano())
bass.insert(0, instrument.Contrabass())
pno.append(tempo.MetronomeMark(number=BPM))
for p in (pno, bass):
    p.append(meter.TimeSignature("4/4"))
bass.append(clef.BassClef())
events = []
t = 0.0
for mode in ("ドリア", "フリギア"):
    for k, phrase in enumerate(MEL[mode]):
        last = k == 2
        # 1小節目: 旋律(最後の区切りは、最後のドを2小節目の2拍目まで伸ばす)
        for i, (n, d) in enumerate(zip(phrase, RHY)):
            dd = d + (1 if last and i == 3 else 0)
            x = note.Note(n, quarterLength=d)
            if last and i == 3:
                x.tie = tie.Tie("start")
            if i == 0 and k == 0:
                x.addLyric(mode)
            bass.append(x)
            events.append((t, pitch.Pitch(n).frequency, dd * BEAT * 0.95, 1.0))
            t += d * BEAT
        pno.append(note.Rest(quarterLength=4))
        # 2小節目: 旋律は休み(最後の区切りは伸ばす)、和音が3拍目と4拍目
        if last:
            y = note.Note(phrase[-1], quarterLength=1)
            y.tie = tie.Tie("stop")
            bass.append(y)
            bass.append(note.Rest(quarterLength=1))
        else:
            bass.append(note.Rest(quarterLength=2))
        bass.append(note.Rest(quarterLength=2))
        pno.append(note.Rest(quarterLength=2))
        for j, ch in enumerate(ANS[mode]):
            c = chord.Chord(ch, quarterLength=1)
            pno.append(c)
            for n in ch:
                events.append((t + (2 + j) * BEAT, pitch.Pitch(n).frequency, (0.9 if j == 0 else 0.45) * BEAT, 0.35))
        t += 4 * BEAT
    # 旋法の間に1小節の休み
    bass.append(note.Rest(quarterLength=4))
    pno.append(note.Rest(quarterLength=4))
    t += 4 * BEAT
score.insert(0, pno)
score.insert(0, bass)
print(export(score, f"{out}/ex27-完成-So Whatの形の楽譜", title="完成: 案C ＋ リズム ＋ So What の形の答え"))
wav = write_events(f"{out}/ex28-完成-So Whatの形の音.wav", events)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print("ok", round(t, 1))
