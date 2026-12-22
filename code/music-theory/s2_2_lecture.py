"""段階2-2(#205)の座学: ラーガの音階。鍵盤の図と、サ(主音)を鳴らし続ける音で見せる。

サ(Sa)をドに置く。バイラヴは サ レ♭ ガ マ パ ダ♭ ニ(ド レ♭ ミ ファ ソ ラ♭ シ)。
ex01-サルガムと鍵盤: インドの音名(サ レ ガ マ パ ダ ニ)と、ドレミの対応。サをドに置いたとき
ex02-バイラヴの音階: 鍵盤で、バイラヴの7つの音と、隣どうしの間(半音いくつ分か)
ex03-バイラヴの音階の音: サとパを低く鳴らし続け(タンプーラの代わり)、上がって下がる
ex04-ビームパラーシーの上がりと下がり: 上がるときは レ と ダ を飛ばし、下がるときは7つとも使う
ex05-ビームパラーシーの音: ex04 を音で
ex06-揺らす音と揺らさない音: レ♭ をまっすぐ伸ばす → ゆっくり揺らす(アンドラン)。ラ♭ も同じ
ex07-バイラヴのパカド: ガ マ ダ♭ ダ♭ パ、ガ マ レ♭ レ♭ サ。ダ♭ と レ♭ を揺らす

使い方: python s2_2_lecture.py <出力フォルダ>
"""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.patches import Rectangle

from tone import RATE, _save

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

C4 = 261.63
WHITE = [0, 2, 4, 5, 7, 9, 11]
WN = ["ド", "レ", "ミ", "ファ", "ソ", "ラ", "シ"]
BLACK = {1: "ド♯/レ♭", 3: "レ♯/ミ♭", 6: "ファ♯/ソ♭", 8: "ソ♯/ラ♭", 10: "ラ♯/シ♭"}
ORANGE, BLUE, RED = "#ffb347", "#1f5fbf", "#d00000"


def key_x(semi):
    """半音の番号(ド=0)から、鍵盤の左端の x と、黒鍵かどうか。白鍵の幅は1。"""
    o, s = divmod(semi, 12)
    if s in WHITE:
        return o * 7 + WHITE.index(s), False
    return o * 7 + WHITE.index(s - 1) + 0.7, True


def keyboard(ax, n_oct, y0=0.0, h=3.0, hi=None, names=True):
    """hi は {半音の番号: (色, 上に書く文字)}。"""
    hi = hi or {}
    for i in range(7 * n_oct + 1):
        semi = (i // 7) * 12 + WHITE[i % 7]
        col, lab = hi.get(semi, ("white", None))
        ax.add_patch(Rectangle((i, y0), 1, h, facecolor=col, edgecolor="#333", zorder=1))
        if names:
            ax.text(i + 0.5, y0 + 0.25, WN[i % 7], ha="center", fontsize=11, zorder=3, clip_on=True)
        if lab:
            ax.text(i + 0.5, y0 + 0.75, lab, ha="center", fontsize=13, color="#000", zorder=3, weight="bold")
    for i in range(7 * n_oct):
        if i % 7 in (0, 1, 3, 4, 5):
            semi = (i // 7) * 12 + WHITE[i % 7] + 1
            col, lab = hi.get(semi, ("#222", None))
            ax.add_patch(Rectangle((i + 0.7, y0 + h * 0.4), 0.6, h * 0.6, facecolor=col, edgecolor="#333", zorder=2))
            if lab:
                ax.text(i + 1.0, y0 + h * 0.48, lab, ha="center", fontsize=11, color="#000", zorder=4, weight="bold")


def center(semi):
    x, black = key_x(semi)
    return x + (0.3 if black else 0.5)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(f"{out}/{name}.png", dpi=120)
    plt.close(fig)


# ex01: サルガム
SARGAM = ["サ", "レ", "ガ", "マ", "パ", "ダ", "ニ"]
fig, ax = plt.subplots(figsize=(12, 5))
keyboard(ax, 1, hi={s: ("#fff3c4", SARGAM[i]) for i, s in enumerate(WHITE)} | {12: ("#fff3c4", "サ")})
ax.text(4.0, 3.5, "インドの音名(サルガム) サ・レ・ガ・マ・パ・ダ・ニ は、ドレミと同じく「主音から何番目の音か」を表す",
        ha="center", fontsize=11)
ax.text(4.0, -0.6, "サ(主音)の高さは決まっていない。歌い手が自分の声に合わせて選ぶ。ここでは、サをドに置いた",
        ha="center", fontsize=11)
ax.set_xlim(-0.3, 8.3)
ax.set_ylim(-1.1, 4.0)
ax.axis("off")
ax.set_title("サをドに置くと、白鍵の7つの音が サ レ ガ マ パ ダ ニ に当たる", loc="left", fontsize=12)
save(fig, "ex01-サルガムと鍵盤")

# ex02: バイラヴの音階
BHAIRAV = [0, 1, 4, 5, 7, 8, 11, 12]
BH_NAME = ["サ", "レ\n(下げ)", "ガ", "マ", "パ", "ダ\n(下げ)", "ニ", "サ"]
fig, ax = plt.subplots(figsize=(13, 6))
keyboard(ax, 1, hi={s: (ORANGE if s in (1, 8) else "#fff3c4", n) for s, n in zip(BHAIRAV, BH_NAME)})
for a, b in zip(BHAIRAV, BHAIRAV[1:]):
    d = b - a
    col = RED if d == 1 else (BLUE if d == 2 else "#7a3db8")
    xa, xb = center(a), center(b)
    ax.annotate("", xy=(xb, 3.5), xytext=(xa, 3.5), arrowprops=dict(arrowstyle="->", color=col, lw=2))
    ax.text((xa + xb) / 2, 3.7, f"半音{d}つ", ha="center", fontsize=10, color=col)
ax.text(1.0, 1.0, "レ♭", ha="center", fontsize=11, zorder=4)
ax.text(5.0, 1.0, "ラ♭", ha="center", fontsize=11, zorder=4)
ax.text(4.0, -0.6, "太字はインドの名前、細字はドレミの名前。橙色のレ♭とラ♭(インドの名前でレとダを半音下げた音)が、長音階から半音下がった音。間が半音3つの所が2か所ある",
        ha="center", fontsize=11)
ax.set_xlim(-0.3, 8.3)
ax.set_ylim(-1.1, 4.3)
ax.axis("off")
ax.set_title("バイラヴの7つの音(サをドに置いたとき): ド レ♭ ミ ファ ソ ラ♭ シ ド", loc="left", fontsize=12)
save(fig, "ex02-バイラヴの音階")


# 音の道具: 周波数の動き(揺れ)を持てるように、位相を積み上げて作る
def voice(freq_curve, amp=1.0):
    phase = 2 * np.pi * np.cumsum(freq_curve) / RATE
    y = sum(a * np.sin(k * phase) for k, a in [(1, 1.0), (2, 0.5), (3, 0.3), (4, 0.15)])
    n = len(freq_curve)
    t = np.arange(n) / RATE
    return amp * y * np.minimum(1, t / 0.03) * np.minimum(1, (n / RATE - t) / 0.08)


def note(semi, sec, andolan=False):
    f0 = C4 * 2 ** (semi / 12)
    t = np.arange(int(RATE * sec)) / RATE
    if andolan:  # アンドラン: 音の高さを、少し下とのあいだで、ゆっくり揺らす(約1.2回/秒、深さ 半音の約0.3)
        cents = -15 - 15 * np.cos(2 * np.pi * 1.2 * t)
        f = f0 * 2 ** (cents / 1200)
    else:
        f = np.full_like(t, f0)
    return voice(f)


def drone(sec):
    """タンプーラの代わりに、低いサとパを鳴らし続ける。"""
    t = np.arange(int(RATE * sec)) / RATE
    y = voice(np.full_like(t, C4 / 2), 0.35) + voice(np.full_like(t, C4 / 2 * 2 ** (7 / 12)), 0.25)
    return y


def melody(seq):
    """seq は (半音の番号, 秒, 揺らすか) の並び。"""
    return np.concatenate([note(s, d, a) for s, d, a in seq])


def with_drone(mel, lead=1.5):
    total = len(mel) + int(RATE * (lead + 1.0))
    y = drone(total / RATE)
    i = int(RATE * lead)
    y[i:i + len(mel)] += mel
    return y


def write(name, y):
    w = f"{out}/{name}.wav"
    _save(w, y, 0.3)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


# ex03: バイラヴを上がって下がる
up = [(s, 0.55, False) for s in BHAIRAV]
write("ex03-バイラヴの音階の音", with_drone(melody(up[:-1] + [(12, 1.0, False)] + [(s, 0.55, False) for s in BHAIRAV[-2:0:-1]] + [(0, 1.5, False)])))

# ex04: ビームパラーシー(サをドに置く): 上がり ニ(低) サ ガ♭ マ パ ニ サ / 下がり サ ニ ダ パ マ ガ♭ レ サ
BP_UP = [-2, 0, 3, 5, 7, 10, 12]
BP_UP_N = ["ニ", "サ", "ガ", "マ", "パ", "ニ", "サ"]
BP_DOWN = [12, 10, 9, 7, 5, 3, 2, 0]
BP_DOWN_N = ["サ", "ニ", "ダ", "パ", "マ", "ガ", "レ", "サ"]
fig, axes = plt.subplots(2, 1, figsize=(13, 9))
for ax, seq, names, title, col in [
    (axes[0], BP_UP, BP_UP_N, "上がるとき(アーロハ): レ と ダ を飛ばす(サからサまで5つの音)\n通る順: ニ(低い) → サ → ガ → マ → パ → ニ → サ", BLUE),
    (axes[1], BP_DOWN, BP_DOWN_N, "下がるとき(アヴァローハ): 7つの音をすべて通る\n通る順: サ → ニ → ダ → パ → マ → ガ → レ → サ", RED),
]:
    # 低いニ(シ♭)を見せるため、1つ下のオクターブの ラ から描く: 半音の番号に +12 して2オクターブの鍵盤に載せる
    hi = {s + 12: ("#fff3c4", n) for s, n in zip(seq, names)}
    keyboard(ax, 2, hi=hi)
    for k, (a, b) in enumerate(zip(seq, seq[1:])):
        xa, xb = center(a + 12), center(b + 12)
        y = 3.4 + 0.35 * (k % 2)
        ax.annotate("", xy=(xb, y), xytext=(xa, y), arrowprops=dict(arrowstyle="->", color=col, lw=2))
    ax.set_xlim(4.7, 15.3)
    ax.set_ylim(-0.3, 4.3)
    ax.axis("off")
    ax.set_title(title, loc="left", fontsize=12)
fig.suptitle("ビームパラーシー(午後のラーガ)を、サをドに置いて弾く: 上がりと下がりで通る音が違う\nガ と ニ は、半音下げた音(ミ♭ と シ♭)。左端のニは、サより低いニ", x=0.02, ha="left", fontsize=13)
save(fig, "ex04-ビームパラーシーの上がりと下がり")

write("ex05-ビームパラーシーの音", with_drone(melody(
    [(s, 0.6, False) for s in BP_UP[:-1]] + [(12, 1.0, False)] + [(s, 0.6, False) for s in BP_DOWN[1:-1]] + [(0, 1.5, False)])))

# ex06: 揺らさない レ♭ → 揺らす レ♭ / 揺らさない ラ♭ → 揺らす ラ♭(レ♭ はサ(ド)から入ってドに戻る。ラ♭ はパ(ソ)から入ってソに戻る)
gap = np.zeros(int(RATE * 0.8))
parts = []
for s in (1, 8):
    for a in (False, True):
        parts += [melody([(0 if s == 1 else 7, 0.6, False), (s, 2.6, a), (0 if s == 1 else 7, 0.9, False)]), gap]
write("ex06-揺らす音と揺らさない音", with_drone(np.concatenate(parts)))

# ex07: パカド ガ マ ダ♭ ダ♭ パ 、 ガ マ レ♭ レ♭ サ
pakad = [(4, 0.5, False), (5, 0.5, False), (8, 0.5, False), (8, 1.4, True), (7, 1.2, False), (None, 0.5, False),
         (4, 0.5, False), (5, 0.5, False), (1, 0.5, False), (1, 1.4, True), (0, 1.8, False)]
mel = np.concatenate([np.zeros(int(RATE * d)) if s is None else note(s, d, a) for s, d, a in pakad])
write("ex07-バイラヴのパカド", with_drone(np.concatenate([mel, np.zeros(RATE), mel])))
print("ok")
