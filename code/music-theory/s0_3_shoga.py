"""段階0-3(#192): 学習者が唱歌で書き直したモチーフを、音と五線譜にする。

学習者の唱歌: シャン トン シャン トトン トン　シャシャテン トトン　シャシャテン
唱歌の8語を、モチーフ「ソ レ ド シ ラ ド シ レ」の8音に1語ずつあて、1語を1拍とした(AIの解釈)。
奏法の意味は東京藝術大学 小泉文夫記念資料室「箏(地歌箏曲)のひきかた 右手」による。
  シャン: 合わせ爪。中指と親指で1弦ずつを同時にひく
  トン: 中指で1本の弦をひく
  トトン: 中指で、おなじ弦を2回ひく
  シャシャテン: 割り爪。となり同士の2弦をいっしょに2回ひき、親指で別の弦をはじく
どの弦を組むか、1拍の中の長さの割り方は資料に書かれていないので、AIが決めた。
  シャン: メロディーの音と、その下の弦(ソは二と七で1オクターブ、ドは七と九で4度)
  トトン: 8分音符2つ。シャシャテン: 16分音符2つ(七と八を同時)と8分音符1つ(メロディーの音)
押し手の音は、音を上げる途中を鳴らさず、上げたあとの高さで鳴らす。音は合成で、箏の録音ではない。

ex03-a-モチーフ: 元のモチーフ(4分音符8つ)
ex03-b-唱歌のモチーフ: 唱歌で書き直したモチーフ。五線譜(唱歌を歌詞に付けたもの)も書き出す
ex03-c-シャシャを半音に: b のシャシャ(七と八、全音で重なる)を、八と九(半音で重なる)に替えたもの
ex03-d-平調子の弦だけ: c のメロディーから押し手を外し、平調子の弦だけで弾ける形(ソ レ ラ# ラ ソ ラ# ラ レ)にしたもの

使い方: python s0_3_shoga.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np
from music21 import chord, clef, meter, note, stream

from score import export
from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
D4 = 293.66  # 12平均律のレ
BEAT = 0.6  # 1拍の秒数
NAME = {-7: "G3", 0: "D4", 5: "G4", 7: "A4", 8: "A#4", 9: "B4", 10: "C5", 12: "D5"}  # レからの半音の数 → 音名

# (拍の位置, 長さ[拍], レからの半音の数のリスト, 唱歌)。唱歌は語の最初の音にだけ付ける
def shoga(m, pair):
    """唱歌の8語を、メロディー m(8音、レからの半音の数)にあてる。pair はシャシャテンで同時に鳴らす2弦。"""
    return [
        (0, 1, [m[0] - 12, m[0]], "シャン"),
        (1, 1, [m[1]], "トン"),
        (2, 1, [m[0], m[2]], "シャン"),
        (3, 0.5, [m[3]], "トトン"), (3.5, 0.5, [m[3]], ""),
        (4, 1, [m[4]], "トン"),
        (5, 0.25, pair, "シャシャテン"), (5.25, 0.25, pair, ""), (5.5, 0.5, [m[5]], ""),
        (6, 0.5, [m[6]], "トトン"), (6.5, 0.5, [m[6]], ""),
        (7, 0.25, pair, "シャシャテン"), (7.25, 0.25, pair, ""), (7.5, 0.5, [m[7]], ""),
    ]


MOTIF = [5, 12, 10, 9, 7, 10, 9, 12]  # ソ レ ド シ ラ ド シ レ(ドとシは押し手)
OPEN = [5, 12, 8, 7, 5, 8, 7, 12]  # ソ レ ラ# ラ ソ ラ# ラ レ(平調子の弦だけで弾ける形)
SHOGA = shoga(MOTIF, [5, 7])  # シャシャ: 七と八(ソとラ、全音)
ORIGINAL = [(i, 1, [s], "") for i, s in enumerate(MOTIF)]


def pluck(f, sec=1.4):
    """弦をはじいたように、すぐ減衰する音。高い倍音ほど早く消える。"""
    t = np.arange(int(RATE * sec)) / RATE
    y = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (2.5 + k)) / k for k in range(1, 7))
    return y * np.minimum(1, t / 0.003)


def render(name, events):
    y = np.zeros(int((8 * BEAT + 1.6) * RATE))
    for pos, _, semis, _ in events:
        j = int(pos * BEAT * RATE)
        for s in semis:
            x = pluck(D4 * 2 ** (s / 12))
            y[j:j + len(x)] += x[:len(y) - j]
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", f"{out}/{name}.mp3"], check=True)


def score(name, events):
    p = stream.Part()
    p.append(clef.TrebleClef())
    p.append(meter.TimeSignature("4/4"))
    for _, ql, semis, word in events:
        n = chord.Chord([NAME[s] for s in semis], quarterLength=ql) if len(semis) > 1 else note.Note(NAME[semis[0]], quarterLength=ql)
        if word:
            n.lyric = word
        p.append(n)
    base = f"{out}/{name}"
    export(p.makeNotation(), base, title="")
    print(base + "-1.png")


render("ex03-a-モチーフ", ORIGINAL)
render("ex03-b-唱歌のモチーフ", SHOGA)
score("ex03-b-唱歌のモチーフ", SHOGA)
# 「洋風に聞こえる」への試し。半音で重なる2弦と、平調子の弦だけのメロディー
render("ex03-c-シャシャを半音に", shoga(MOTIF, [7, 8]))  # シャシャ: 八と九(ラとラ#、半音)
render("ex03-d-平調子の弦だけ", shoga(OPEN, [7, 8]))
score("ex03-d-平調子の弦だけ", shoga(OPEN, [7, 8]))
