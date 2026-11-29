"""段階0-1(#190): 同じ「ドレミファソラ」を、基準の高さを変えて鳴らす。

中世の ut re mi fa sol la は、音どうしの間隔(全・全・半・全・全)を表す名前で、
周波数は決まっていなかった。基準(ラ=A4の周波数)を変えても、旋律は同じに聴こえることを確かめる。

- A4=440Hz: 1939年のロンドン国際会議の値。今の標準(ISO 16)
- A4=415Hz: 古楽の演奏でよく使う低めの値
- A4=392Hz: さらに低い例。バロック期のフランスの一部で使われたとされる
"""
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"

# ドから見た半音の数。ut re mi fa sol la = 全・全・半・全・全
STEPS = [0, 2, 4, 5, 7, 9]

notes = []
for a4 in (440, 415, 392):
    c4 = a4 * 2 ** (-9 / 12)  # 平均律で、ラから半音9つ下がド
    notes += [(c4 * 2 ** (s / 12), 0.45) for s in STEPS] + [([], 0.8)]
print(write_wav(f"{out}/ex04-基準を変えたドレミ.wav", notes))
