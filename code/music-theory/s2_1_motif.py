"""段階2-1(#204)の作曲課題: 共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、ドリア旋法とフリギア旋法で書く。

モチーフは長音階(イオニア)のドを中心にした8音。音の度数(中心から何番目か)は 1 5 4 3 2 4 3 5。
案A 白鍵のまま中心を移す: 度数を白鍵の上でずらす。ドリアはレを中心に レ ラ ソ ファ ミ ソ ファ ラ、
     フリギアはミを中心に ミ シ ラ ソ ファ ラ ソ シ。高さ全体も変わる
案B 中心をドのまま、音を変える: ドリアは3番目と7番目を半音下げる(ミ→ミ♭)。フリギアは2・3・6・7番目を下げる(レ→レ♭、ミ→ミ♭)。
     モチーフに出てくる音では、ドリアは ド ソ ファ ミ♭ レ ファ ミ♭ ソ、フリギアは ド ソ ファ ミ♭ レ♭ ファ ミ♭ ソ
     (モチーフは6番目と7番目を使わないので、ドリアとエオリアの違い(6番目)は出ない)
案C 案Bに、旋法の性格を決める音を使って中心に落ち着く4音を足す(12音):
     ドリア: … ソ | ラ(ドリアの6番目。エオリアならラ♭) ソ ミ♭ ド
     フリギア: … ソ | レ♭(フリギアの2番目) ミ♭ レ♭ ド(半音上から中心に下りる)
音は、中心の音(案Aはレとミ、案B・Cはド)を1オクターブ下で鳴らし続ける。

ex24-案Aと案Bの楽譜、ex25-案Cの楽譜(png, musicxml, mid)
ex26-3つの案の音: 案A ドリア → 案A フリギア → 案B ドリア → 案B フリギア → 案C ドリア → 案C フリギア。比べるため、各案の前に長音階のモチーフは鳴らさない

使い方: python s2_1_motif.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"

A_DOR = ["D4", "A4", "G4", "F4", "E4", "G4", "F4", "A4"]
A_PHR = ["E4", "B4", "A4", "G4", "F4", "A4", "G4", "B4"]
B_DOR = ["C4", "G4", "F4", "E-4", "D4", "F4", "E-4", "G4"]
B_PHR = ["C4", "G4", "F4", "E-4", "D-4", "F4", "E-4", "G4"]
C_DOR = B_DOR + ["A4", "G4", "E-4", "C4"]
C_PHR = B_PHR + ["D-4", "E-4", "D-4", "C4"]
JA = {"C": "ド", "D": "レ", "E": "ミ", "F": "ファ", "G": "ソ", "A": "ラ", "B": "シ"}


def ja(n):
    s = JA[n[0]]
    return s + ("♭" if "-" in n else "")


def part(notes, label):
    m = stream.Stream()
    for i, n in enumerate(notes):
        x = note.Note(n, quarterLength=2 if i == len(notes) - 1 and len(notes) == 12 else 1)
        x.addLyric(ja(n))
        if i == 0:
            x.addLyric(label)
        m.append(x)
    return m


s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for notes, lab in [(A_DOR, "案A ドリア"), (A_PHR, "案A フリギア"), (B_DOR, "案B ドリア"), (B_PHR, "案B フリギア")]:
    for x in part(notes, lab):
        s.append(x)
print(export(s, f"{out}/ex24-案Aと案Bの楽譜", title="案A(中心を移す)と案B(中心ドのまま)"))
s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for notes, lab in [(C_DOR, "案C ドリア"), (C_PHR, "案C フリギア")]:
    for x in part(notes, lab):
        s.append(x)
    s.append(note.Rest(quarterLength=2))
print(export(s, f"{out}/ex25-案Cの楽譜", title="案C(性格を決める音で中心に落ち着く)"))

from music21 import pitch


def hz(n):
    return pitch.Pitch(n).frequency


gap = ([], 1.0)
seq = []
for notes, center in [(A_DOR, "D3"), (A_PHR, "E3"), (B_DOR, "C3"), (B_PHR, "C3"), (C_DOR, "C3"), (C_PHR, "C3")]:
    for i, n in enumerate(notes):
        d = 1.2 if i == len(notes) - 1 else 0.55
        seq.append(([hz(center), hz(n)], d))
    seq.append(gap)
wav = write_wav(f"{out}/ex26-3つの案の音.wav", seq)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print("ok")
