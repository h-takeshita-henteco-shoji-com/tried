"""段階2-1(#204): オルガンとピアノの鍵盤の移り変わりの図。

ex22-鍵盤の並びの移り変わり:
  上: 初期の鍵盤(聖歌に合わせ、白鍵8つ。シ♭とシの両方が白鍵)と、15世紀からの白鍵7つ・黒鍵5つ(Wikipedia「Musical keyboard」英語版)
  中: 短いオクターブ(いちばん下の鍵盤はミと書いてあるがドが鳴る。C/E 型)(Wikipedia「Short octave」英語版)と、
      分割された黒鍵(1つの黒鍵の前と後ろで、ソ♯とラ♭のように別の高さを鳴らす)(Wikipedia「Split sharp」英語版)
ex23-ピアノの音域の広がり: 発明時 約4オクターブ → モーツァルト 約5 → 1790年代末 6 → ベートーヴェン晩年 約6.5 → 19世紀 7と1/3(88鍵、1870年ごろから)
  (Wikipedia「Fortepiano」「Musical keyboard」英語版)

使い方: python s2_1_keyboard_history.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

fig, ax = plt.subplots(figsize=(15, 10))


def white_row(x0, y0, names, hi=None, w=0.9, h=1.8):
    hi = hi or {}
    for i, n in enumerate(names):
        ax.add_patch(Rectangle((x0 + i * w, y0), w, h, facecolor=hi.get(i, "white"), edgecolor="#333", zorder=1))
        ax.text(x0 + i * w + w / 2, y0 + 0.2, n, ha="center", fontsize=10, zorder=3)


# 上段左: 初期 白鍵8つ
ax.text(0, 11.6, "① 初期の鍵盤(聖歌に合わせた): 1オクターブに白鍵8つ・黒鍵4つ", fontsize=12, weight="bold")
white_row(0, 9.4, ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ♭", "シ"], hi={6: "#dbe8ff", 7: "#dbe8ff"})
ax.text(0, 9.0, "シ♭とシの両方が白鍵(青)。黒鍵4つがどの音かは、出典に書かれていない", fontsize=10, color="#555")
# 上段右: 7+5
ax.text(8.2, 11.6, "② 15世紀から: 白鍵7つ・黒鍵5つ(今と同じ)", fontsize=12, weight="bold")
names = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
white_row(8.2, 9.4, names)
for i in [0, 1, 3, 4, 5]:
    ax.add_patch(Rectangle((8.2 + (i + 1) * 0.9 - 0.27, 10.3), 0.54, 0.9, facecolor="#222", zorder=2))
ax.text(8.2, 9.0, "最も早い例は、ハルバーシュタットのオルガン(1361年、1495年に拡張)の鍵盤の絵", fontsize=10, color="#555")

# 中段左: 短いオクターブ
ax.text(0, 7.9, "③ 短いオクターブ(16〜18世紀): 低音の鍵盤を減らす", fontsize=12, weight="bold")
lab = ["ミ", "ファ", "ソ", "ラ", "シ", "ド"]
snd = ["ド", "ファ", "ソ", "ラ", "シ", "ド"]
white_row(0, 5.4, lab, hi={0: "#ffe4b5"})
for i, s in enumerate(snd):
    ax.text(i * 0.9 + 0.45, 5.0, s, ha="center", fontsize=10, color="#b05a00" if i == 0 else "#555")
for i, (k, s) in enumerate([("ファ♯", "レ"), ("ソ♯", "ミ")]):
    x = (i + 2) * 0.9 - 0.27
    ax.add_patch(Rectangle((x, 6.3), 0.54, 0.9, facecolor="#e07b00", zorder=2))
    ax.text(x + 0.27, 7.3 + i * 0.35, f"{k}の鍵で{s}", ha="center", fontsize=9, color="#e07b00")
ax.text(0, 4.6, "鍵盤の中の字は鍵盤の名前、鍵盤の下の字は実際に鳴る音。めったに使わない低いファ♯とソ♯を省き、\nよく使う低いドとレを鳴らす。費用と場所を減らすため", fontsize=10, color="#555", va="top")

# 中段右: 分割された黒鍵
ax.text(8.2, 7.9, "④ 分割された黒鍵(16世紀〜): 1つの黒鍵で2つの高さ", fontsize=12, weight="bold")
white_row(8.2, 5.4, ["ソ", "ラ"])
ax.add_patch(Rectangle((8.2 + 0.9 - 0.3, 6.25), 0.6, 0.45, facecolor="#222", zorder=2))
ax.add_patch(Rectangle((8.2 + 0.9 - 0.3, 6.75), 0.6, 0.45, facecolor="#555", zorder=2))
ax.text(10.2, 6.45, "手前: ソ♯", fontsize=10, va="center")
ax.text(10.2, 6.95, "奥: ラ♭", fontsize=10, va="center")
ax.text(8.2, 4.6, "ミーントーン(3度を純正に近づける調律)では、ソ♯とラ♭が\n違う高さになる。両方を弾けるように黒鍵を前後に分けた", fontsize=10, color="#555", va="top")

# 下段: その他
ax.text(0, 2.9, "⑤ その他の変化", fontsize=12, weight="bold")
for i, t in enumerate(["1361年 ハルバーシュタットのオルガン: 鍵盤はこぶしで押し下げるほど幅が広く、腕の力いっぱいで押さえた",
                       "1450年ごろ: それまで鍵盤1つで多くの高さの管が同時に鳴った(ブロックヴェルク)。管の列を選んで鳴らすしかけ(ストップ)ができる",
                       "19世紀より前: 多くの楽器で白と黒が今と逆(長い鍵が黒檀、短い鍵が白い骨)",
                       "1870年ごろから: ほとんどのピアノが88鍵。今のピアノの1オクターブの幅は約16.4〜16.5cm(過去300年で約12.5〜17cm)"]):
    ax.text(0.2, 2.3 - i * 0.6, "・" + t, fontsize=10.5)
ax.set_xlim(-0.3, 16)
ax.set_ylim(-0.3, 12)
ax.axis("off")
ax.set_title("オルガンとピアノの鍵盤の移り変わり", loc="left", fontsize=14)
fig.tight_layout()
fig.savefig(f"{out}/ex22-鍵盤の並びの移り変わり.png", dpi=120)

# ex23
data = [("1700年ごろ\nピアノの発明", 4), ("モーツァルト\n(18世紀後半)", 5), ("1790年代末\nブロードウッド", 6), ("ベートーヴェン\n最後のピアノ曲", 6.5), ("19世紀\n(88鍵)", 7 + 1 / 3)]
fig, ax = plt.subplots(figsize=(12, 5.5))
for i, (lab, oc) in enumerate(data):
    y = len(data) - 1 - i
    ax.barh(y, oc, color="#1f5fbf", height=0.55)
    ax.text(oc + 0.1, y, f"約{oc:g}オクターブ" if oc != 7 + 1 / 3 else "7と1/3オクターブ", va="center", fontsize=11)
ax.set_yticks(range(len(data)))
ax.set_yticklabels([d[0] for d in reversed(data)], fontsize=10)
ax.set_xlim(0, 9)
ax.set_xlabel("音域(オクターブ)")
ax.spines[["top", "right"]].set_visible(False)
ax.set_title("ピアノの音域の広がり(楽器の音域と、作曲家が書いた曲の音域から)", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex23-ピアノの音域の広がり.png", dpi=120)
print("ok")
