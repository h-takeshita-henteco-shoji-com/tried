"""段階2-3(#206)の作曲課題: 共通のモチーフ(ド ソ ファ ミ レ ファ ミ ソ)を、ジンス「ラスト」で書く。

モチーフは ド レ ミ ファ ソ の5音だけでできている。これはラストの5音(ドから 9・8・5・9 コマ)と同じ範囲。
主音(ドゥラク)をドに置き、低いドを鳴らし続ける。
案A トルコのラスト(53分割): レ ＝ 9コマ(約204セント)、ミ ＝ 17コマ(約385セント、ピアノより約15セント低い)、
     ファ ＝ 22コマ(約498セント)、ソ ＝ 31コマ(約702セント)
案B アラブのラスト(24分割の記譜): ミを半分のフラット(350セント)にする。レ 200、ファ 500、ソ 700
案C ジンスを入れ替えて戻る: 案A のあと、下の4音をヒジャーズのジンス(ド レ♭ ミ ファ ＝ 0・5・17・22 コマ)にして
     モチーフをもう一度弾き、最後にラストに戻って ソ ファ ミ レ ド と主音に下りる。
     タクスィームが、ほかのマカームへ移っても元に戻る、という決まりにならった
楽譜は、ピアノの鍵盤の音名で書き、ピアノとの差(セント)を歌詞の行に書く。案B の半分のフラットは記号で書く。

ex07-3つの案の楽譜(png, musicxml, mid)、ex08-3つの案の音(案A → 案B → 案C)
使い方: python s2_3_motif.py <出力フォルダ>
"""
import subprocess
import sys

from music21 import meter, note, pitch, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
KOMA = 1200 / 53
C4 = 261.63

MOTIF = ["C", "G", "F", "E", "D", "F", "E", "G"]
TR = {"C": 0, "D": 9 * KOMA, "E": 17 * KOMA, "F": 22 * KOMA, "G": 31 * KOMA}       # トルコのラスト
AR = {"C": 0, "D": 200, "E": 350, "F": 500, "G": 700}                                # アラブのラスト
HJ = {"C": 0, "D": 5 * KOMA, "E": 17 * KOMA, "F": 22 * KOMA, "G": 31 * KOMA}       # 下をヒジャーズにした形
ET = {"C": 0, "D": 200, "E": 400, "F": 500, "G": 700}                                # ピアノ
JA = {"C": "ド", "D": "レ", "E": "ミ", "F": "ファ", "G": "ソ"}

A = [(n, TR, 1) for n in MOTIF[:-1]] + [("G", TR, 2)]
B = [(n, AR, 1) for n in MOTIF[:-1]] + [("G", AR, 2)]
C = ([(n, TR, 1) for n in MOTIF[:-1]] + [("G", TR, 2)]
     + [(n, HJ, 1) for n in MOTIF[:-1]] + [("G", HJ, 2)]
     + [("G", TR, 1), ("F", TR, 1), ("E", TR, 1), ("D", TR, 1), ("C", TR, 2)])


def label(n, table):
    if table is HJ and n == "D":
        return "レ♭"
    return JA[n]


def spelled(n, table):
    """楽譜に書く音名。アラブのミは半分のフラット(E`)、ヒジャーズのレはレ♭。"""
    if table is AR and n == "E":
        return pitch.Pitch("E`4")
    if table is HJ and n == "D":
        return pitch.Pitch("D-4")
    return pitch.Pitch(n + "4")


def diff(n, table):
    p = pitch.Pitch("D-4") if (table is HJ and n == "D") else pitch.Pitch(n + "4")  # ピアノの鍵盤の音との差
    et = (p.ps - 60) * 100
    return round(table[n] - et)


s = stream.Stream()
s.append(meter.TimeSignature("4/4"))
for notes, lab in [(A, "案A"), (B, "案B"), (C, "案C")]:
    for i, (n, table, d) in enumerate(notes):
        x = note.Note(spelled(n, table), quarterLength=d)
        x.addLyric(label(n, table))
        df = diff(n, table)
        x.addLyric((f"+{df}" if df > 0 else f"\u2212{-df}") if df else "")
        if i == 0:
            x.addLyric(lab)
        s.append(x)
    used = sum(d for *_, d in notes)
    rest = (4 - used % 4) % 4
    if rest:
        s.append(note.Rest(quarterLength=rest))
print(export(s, f"{out}/ex07-3つの案の楽譜", title="モチーフをジンス「ラスト」で書く(主音ド。2段目の数字はピアノとの差、セント)"))

BEAT = 0.5
ev, t = [], 0.0
for notes in (A, B, C):
    start = t
    for n, table, d in notes:
        ev.append((t, C4 * 2 ** (table[n] / 1200), d * BEAT, 1.0))
        t += d * BEAT
    ev.append((start, C4 / 2, t - start, 0.5))
    t += 1.2
w = write_events(f"{out}/ex08-3つの案の音.wav", ev)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)
print("ok")
