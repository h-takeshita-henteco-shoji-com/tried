"""段階0-2(#191): 8分の6拍子(6/8)と4分の3拍子(3/4)を、別々のファイルで鳴らす。

どちらも1小節に8分音符6つ。違いはまとめ方で、6/8 は3つずつ2組(拍が2つ)、3/4 は2つずつ3組(拍が3つ)。
低い音が拍の位置を打つ(6/8 は1小節に2回、3/4 は3回)。8分音符1つは0.2秒。

ex12-a / ex12-b: 高いドの8分音符を、6/8 と 3/4 のまとめ方で8小節ずつ
ex13-a / ex13-b: 「Row, Row, Row Your Boat」(英語圏の童謡。作者不詳で著作権は切れている)を2回ずつ
    a は元の 6/8。b は音の高さと長さを変えずに 3/4 で区切り直したもの。低い音は7小節目だけソ、ほかはド
ex14-a / ex14-b: 同じ曲を低い音なしで、メロディーの強弱だけで弾き分ける。2回ずつ
    小節の頭で始まる音を強く、拍の頭で始まる音を中くらい、それ以外を弱く鳴らす
ex14-c: 低い音なし、強弱なし。6/8 と 3/4 で同じ音になるので1つだけ
"""
import sys

from music21 import clef, meter, note, stream

from score import export
from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
E8 = 0.2  # 8分音符の秒数
METERS = {"6/8": ("8分の6拍子", 3), "3/4": ("4分の3拍子", 2)}  # 1拍が8分音符いくつ分か

# Row, Row, Row Your Boat。(音, 8分音符いくつ分)
TUNE = [("C5", 3), ("C5", 3), ("C5", 2), ("D5", 1), ("E5", 3),
        ("E5", 2), ("D5", 1), ("E5", 2), ("F5", 1), ("G5", 6),
        ("C6", 1), ("C6", 1), ("C6", 1), ("G5", 1), ("G5", 1), ("G5", 1),
        ("E5", 1), ("E5", 1), ("E5", 1), ("C5", 1), ("C5", 1), ("C5", 1),
        ("G5", 2), ("F5", 1), ("E5", 2), ("D5", 1), ("C5", 6)]
BARS = ["C3"] * 6 + ["G2", "C3"]  # 1小節ごとの低い音


def hz(n):
    return note.Note(n).pitch.frequency


def beats(events, t, bass_per_bar, beat):
    """低い音で拍を打つ。小節の頭を強く。"""
    for i, b in enumerate(bass_per_bar):
        for k in range(6 // beat):
            events.append((t, hz(b), beat * E8 * 0.9, 0.9 if k == 0 else 0.5))
            t += beat * E8


for tag, (ts, (name, beat)) in zip("ab", METERS.items()):
    # 刻み: 高いドの8分音符6つを、拍ごとにまとめる
    events, t = [], 0.0
    beats(events, t, ["C3"] * 8, beat)
    for i in range(8 * 6):
        k = i % 6
        events.append((t + i * E8, hz("C5"), E8 * 0.85, 1.0 if k == 0 else 0.7 if k % beat == 0 else 0.3))
    print(write_events(f"{out}/ex12-{tag}-刻み-{name}.wav", events))

    # 曲
    p = stream.Part()
    p.append(clef.TrebleClef())
    p.append(meter.TimeSignature(ts))
    for n, ln in TUNE:
        p.append(note.Note(n, quarterLength=ln / 2))
    print(export(p.makeNotation(), f"{out}/ex13-{tag}-曲-{name}", title=f"Row, Row, Row Your Boat({name} {ts})"))
    events, t = [], 0.0
    for _ in range(2):
        beats(events, t, BARS, beat)
        for n, ln in TUNE:
            events.append((t, hz(n), E8 * ln * 0.9, 0.8))
            t += E8 * ln
    print(write_events(f"{out}/ex13-{tag}-曲-{name}.wav", events))

    # 低い音なし、メロディーの強弱だけ
    events, t, pos = [], 0.0, 0
    for _ in range(2):
        for n, ln in TUNE:
            vol = 1.0 if pos % 6 == 0 else 0.6 if pos % beat == 0 else 0.3
            events.append((t, hz(n), E8 * ln * 0.9, vol))
            t += E8 * ln
            pos += ln
    print(write_events(f"{out}/ex14-{tag}-強弱だけ-{name}.wav", events))

events, t = [], 0.0
for _ in range(2):
    for n, ln in TUNE:
        events.append((t, hz(n), E8 * ln * 0.9, 0.8))
        t += E8 * ln
print(write_events(f"{out}/ex14-c-強弱なし.wav", events))
