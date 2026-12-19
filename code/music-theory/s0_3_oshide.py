"""段階0-3(#192): 箏の左手の奏法(押し手、後押し、引き色)で、音の高さがどう変わるかを合成した音で聴く。

平調子の九の弦(ラ#、A#4)を使う。奏法の意味は log.md の「感想への答え」に書いた資料による。
  押し手: 弾く前に、柱の左で弦を押して音を上げておく。ここでは全音上げてド(C5)にする(縦譜の記号はオ)
  後押し: 弾いたあとで弦を押し、鳴っている音を上げる。ここではラ#から全音上のドまで上げる
  引き色: 弾いたあとで弦を柱の方へ引き、音を半音ほど下げてから戻す
上げ下げにかける時間はAIが決めた値で、実際の奏者の速さを測ったものではない。音は合成で、箏の録音ではない。

ex06-a-押し手: ラ#(押さない)→ド(押し手で弾く前に上げる)を順に鳴らす
ex06-b-後押し: ラ#を弾き、鳴っている間にドまで上げる。2回
ex06-c-引き色: ラ#を弾き、鳴っている間に半音下げて戻す。2回

使い方: python s0_3_oshide.py <出力フォルダ>
"""
import subprocess
import sys

import numpy as np

from tone import RATE, _save

out = sys.argv[1] if len(sys.argv) > 1 else "out"
A_SHARP4 = 293.66 * 2 ** (8 / 12)  # 九の弦(レから8半音上)
SEC = 2.0


def pluck(semitone_curve):
    """音の高さの変化(九の弦からの半音の数を、時刻ごとに並べたもの)に沿って鳴る、減衰する音。"""
    t = np.arange(len(semitone_curve)) / RATE
    f = A_SHARP4 * 2 ** (semitone_curve / 12)
    phase = 2 * np.pi * np.cumsum(f) / RATE  # 高さが変わっても音が途切れないよう、周波数を足し合わせて位相にする
    y = sum(np.sin(k * phase) * np.exp(-t * (1.5 + 0.8 * k)) / k for k in range(1, 7))
    return y * np.minimum(1, t / 0.003)


def ramp(t, start, length, a, b):
    """時刻 start から length 秒かけて、a から b へなめらかに移る(半音の数)。"""
    x = np.clip((t - start) / length, 0, 1)
    return a + (b - a) * (1 - np.cos(np.pi * x)) / 2


t = np.arange(int(RATE * SEC)) / RATE
STEADY_OPEN = np.zeros_like(t)
STEADY_UP = np.full_like(t, 2.0)
ATOOSHI = ramp(t, 0.35, 0.3, 0, 2)  # 弾いて0.35秒後から0.3秒で全音上げる
HIKIIRO = ramp(t, 0.35, 0.15, 0, -1) + ramp(t, 0.6, 0.35, 0, 1)  # 半音下げてから戻す


def write(name, curves):
    y = np.concatenate([pluck(c) for c in curves])
    wav = f"{out}/{name}.wav"
    print(_save(wav, y, 0.5))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)


write("ex06-a-押し手", [STEADY_OPEN, STEADY_UP])
write("ex06-b-後押し", [ATOOSHI, ATOOSHI])
write("ex06-c-引き色", [HIKIIRO, HIKIIRO])
