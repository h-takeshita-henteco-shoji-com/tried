"""段階0-2(#191)の動画用の音。Row, Row, Row Your Boat を1回だけ鳴らす(記事の ex13・ex14 は2回くり返す)。

v-row-68: 8分の6拍子。低い音が1小節に2回
v-row-34: 4分の3拍子。低い音が1小節に3回
v-row-flat: 低い音も強弱もなし(6/8 でも 3/4 でも同じ音)
v-row-acc68 / v-row-acc34: 低い音なし、強弱だけで 6/8 / 3/4 に(記事の ex14-a/b の1回分)
v-poly3: ex09 の、3つの声部を重ねた部分だけ(4小節)
v-poly3457: ex10 の、4つの声部を重ねた部分だけ(4周期)
"""
import sys

from music21 import note

from tone import write_events

sys.argv += ["out"] if len(sys.argv) < 2 else []
import s0_2_six_eight as six  # noqa: E402  TUNE と BARS を使う(読み込むと記事用の音も作り直される)

out = sys.argv[1]
E8 = six.E8


def hz(n):
    return note.Note(n).pitch.frequency


for tag, beat in (("68", 3), ("34", 2), ("flat", None)):
    events, t = [], 0.0
    if beat:
        six.beats(events, 0.0, six.BARS, beat)
    for n, ln in six.TUNE:
        events.append((t, hz(n), E8 * ln * 0.9, 0.8))
        t += E8 * ln
    print(write_events(f"{out}/v-row-{tag}.wav", events))


for tag, beat in (("acc68", 3), ("acc34", 2)):  # 強弱だけ。小節の頭を強く、拍の頭を中くらい
    events, t, pos = [], 0.0, 0
    for n, ln in six.TUNE:
        vol = 1.0 if pos % 6 == 0 else 0.6 if pos % beat == 0 else 0.3
        events.append((t, hz(n), E8 * ln * 0.9, vol))
        t += E8 * ln
        pos += ln
    print(write_events(f"{out}/v-row-{tag}.wav", events))

import numpy as np  # noqa: E402

import s0_2_polymeter as pm  # noqa: E402  読み込むと記事用の ex09 も作り直される
import s0_2_polyrhythm_3457 as pr  # noqa: E402  読み込むと記事用の ex10 も作り直される
from tone import RATE, _save  # noqa: E402

events = []
for i in range(4):
    for f in (pm.A, pm.B, pm.C):
        events += f(i * pm.CYCLE, pm.CHORDS[i % len(pm.CHORDS)])
print(write_events(f"{out}/v-poly3.wav", events))

y = np.zeros(int((4 * pr.CYCLE + 2) * RATE))
for c in range(4):
    for k in (3, 4, 5, 7):
        fn, name, vol = pr.VOICES[k]
        for i in range(k):
            pr.add(y, c * pr.CYCLE + i * pr.CYCLE / k, fn(pr.hz(name), pr.CYCLE / k) * vol * (1.0 if i == 0 else 0.45))
print(_save(f"{out}/v-poly3457.wav", y, 0.4))
