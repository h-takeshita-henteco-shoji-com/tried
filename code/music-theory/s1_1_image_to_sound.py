"""段階1-1(#196): へんロボの立ち絵を音に変え、その音のスペクトログラムで絵が戻るかを確かめる(Aphex Twin「Windowlicker」の方法をまねる)。

立ち絵は #132 で作ったもの(code/henrobo/build_video.py の CHAR)。
絵の横を時間(5秒)、縦を周波数(下 300Hz 〜 上 8000Hz、等間隔)、明るさを正弦波の大きさにする。
オレンジの体を明るく、クリーム色の線と背景を暗くする(めがねやネクタイの線が、音のない筋として残る)。
縦 160 行のそれぞれが1つの正弦波。位相はばらばらにする(そろえると、一瞬に大きな音が集まるため)。

ex17-へんロボを音にする: 5秒の音
ex18-へんロボのスペクトログラム: 左に元の絵(白黒にしたもの)、右に ex17 のスペクトログラム

使い方: python s1_1_image_to_sound.py <出力フォルダ>
"""
import os
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from PIL import Image

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.join(HERE, "../../2026/10-29-AIと図面のコラボレーション-01-AIに図面が何を表すか説明させる/assets/charactor/henrobo-front.png")
SEC, ROWS, COLS, LO, HI = 5.0, 160, 240, 300.0, 8000.0

img = Image.open(CHAR).convert("RGBA")
w, h = img.size
canvas = Image.new("RGBA", (int(h * 1.1), h), (0, 0, 0, 0))  # 横長にして、時間の幅を取る
canvas.paste(img, ((canvas.width - w) // 2, 0), img)
a = np.asarray(canvas.resize((COLS, ROWS), Image.LANCZOS)).astype(float) / 255
r, g, b, alpha = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
orange = np.clip((r - b) * 1.6, 0, 1)  # オレンジは赤が強く青が弱い。クリーム色の線は青も強いので暗くなる
bright = orange * alpha  # 行0が絵の上
amp = bright[::-1]  # 行0を低い周波数(絵の下)にする

n = int(RATE * SEC)
t = np.arange(n) / RATE
freqs = np.linspace(LO, HI, ROWS)
col_pos = np.linspace(0, COLS - 1, n)
rng = np.random.default_rng(1)
y = np.zeros(n)
for i, f in enumerate(freqs):
    env = np.interp(col_pos, np.arange(COLS), amp[i])
    if env.max() == 0:
        continue
    y += env * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi))
y *= np.clip(np.minimum(t / 0.05, (SEC - t) / 0.05), 0, 1)
y /= np.max(np.abs(y))
wav = f"{out}/ex17-へんロボを音にする.wav"
print(_save(wav, y, 0.35))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].imshow(bright, cmap="gray", aspect="auto")
axes[0].set_title("元の絵(明るい所が音になる)", fontsize=12)
axes[0].set_xticks([])
axes[0].set_yticks([])
axes[1].specgram(y + 1e-6 * np.random.default_rng(2).standard_normal(len(y)),  # 無音の所を黒く描くため、ごく小さな雑音を足す
                  NFFT=2048, Fs=RATE, noverlap=1792, cmap="gray", vmin=-75)
axes[1].set_ylim(0, 8500)
axes[1].set_xlabel("時間(秒)")
axes[1].set_ylabel("周波数(Hz)")
axes[1].set_title("へんロボの音のスペクトログラム", fontsize=12)
fig.suptitle("へんロボの立ち絵を音にして、スペクトログラムで見る", fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(f"{out}/ex18-へんロボのスペクトログラム.png", dpi=120)
print("ok")
