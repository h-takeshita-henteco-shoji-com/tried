"""段階0-2(#191): 3つの楽団が別の拍子で同時に鳴る様子を、簡単な形で鳴らす(ポリメーター)。

「ドン・ジョヴァンニ」第1幕の舞踏会の場面にならい、3つの声部を1つずつ足していく。
音の並びは和音の音を順に弾くだけの簡単なもので、モーツァルトの楽譜を写したものではない。
速さの比も、3つの頭が1.8秒ごとにそろうように決めたもので、実際の楽譜の比とは限らない。

    A: 3拍子(メヌエット風)   1小節1.8秒に4分音符3つ。高い音
    B: 2拍子(コントルダンス風) 1.8秒に2小節。1小節に8分音符4つ。低い音
    C: 3拍子(ドイツ舞曲風)   1.8秒に3小節。1小節に8分音符3つ。いちばん高い音
各声部の小節の頭だけ強く鳴らす。
ex09.wav: A だけ4小節 → A+B 4小節 → A+B+C 4小節 → C だけ2小節 → B だけ2小節
"""
import sys

from music21 import note

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"
CYCLE = 1.8  # A の1小節。3つの声部の頭がそろう間隔
CHORDS = ["C", "G", "G", "C"]  # 1.8秒ごとの和音
TONES = {"C": ["C", "E", "G"], "G": ["G", "B", "D"]}


def hz(name):
    return note.Note(name).pitch.frequency


def voice(t, chord, notes_per_bar, bars_per_cycle, octave, vol, pattern):
    """1.8秒ぶんの1つの声部。pattern は和音の何番目の音を弾くかの並び。"""
    ev = []
    unit = CYCLE / (notes_per_bar * bars_per_cycle)
    for k in range(notes_per_bar * bars_per_cycle):
        name = TONES[chord][pattern[k % len(pattern)]]
        strong = k % notes_per_bar == 0
        ev.append((t + k * unit, hz(f"{name}{octave}"), unit * 0.85, vol if strong else vol * 0.4))
    return ev


def A(t, ch):
    return voice(t, ch, 3, 1, 5, 1.0, [0, 1, 2])


def B(t, ch):
    return voice(t, ch, 4, 2, 3, 0.9, [0, 2, 1, 2])


def C(t, ch):
    return voice(t, ch, 3, 3, 6, 0.6, [2, 1, 0])


events, t = [], 0.0
for layers, n in (([A], 4), ([A, B], 4), ([A, B, C], 4), ([C], 2), ([B], 2)):
    for i in range(n):
        ch = CHORDS[i % len(CHORDS)]
        for f in layers:
            events += f(t, ch)
        t += CYCLE
    t += 0.9
print(write_events(f"{out}/ex09-3つの拍子を重ねる.wav", events))
