"""段階2-5(#208)の歴史: ブルースの年表。

ex12-ブルースの年表: 奴隷制の時代から1968年まで。青 ＝ 音楽の出来事、灰 ＝ 社会の出来事
使い方: python s2_5_history.py <出力フォルダ>
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT = "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
out = sys.argv[1] if len(sys.argv) > 1 else "out"

# (いつ, 何が, 音楽の出来事か)
EVENTS = [
    ("奴隷制の時代", "畑の叫び歌(フィールド・ハラー)、輪になって歌う叫び", True),
    ("1863年", "奴隷解放宣言", False),
    ("1877年", "連邦軍が南部から引き上げ、再建期が終わる", False),
    ("1890年", "ミシシッピ州の憲法が、黒人の選挙権を事実上奪う", False),
    ("1894年", "シアーズの通信販売のカタログにギター(4.50ドル)", True),
    ("1896年", "最高裁が「分離すれども平等」で人種隔離を認める", False),
    ("1903年", "ハンディが、ナイフで弦を滑らせるギターを聞く", True),
    ("1910〜1940年", "約160万人の黒人が南部を離れる(第1次大移動)", False),
    ("1912年", "「Dallas Blues」とハンディ「Memphis Blues」の楽譜", True),
    ("1920年", "メイミー・スミス「Crazy Blues」が2か月で7万5000枚", True),
    ("1922年", "オーケーが「レイス・レコード」の名を付ける", True),
    ("1936年", "ロバート・ジョンソン「Cross Road Blues」を録音", True),
    ("1962年", "モンク「Five Spot Blues」を録音(ピアノのクラッシュ)", True),
    ("1968年", "クリーム「Crossroads」をライブで録音", True),
]
BLUE, GRAY = "#1f5fbf", "#888888"
fig, ax = plt.subplots(figsize=(8.6, 7.4))
n = len(EVENTS)
ax.plot([2.1, 2.1], [0.3, n - 0.3], color="#bbb", lw=2)
for k, (when, what, music) in enumerate(EVENTS):
    y = n - 1 - k + 0.5
    col = BLUE if music else GRAY
    ax.plot(2.1, y, "o", color=col, ms=8)
    ax.text(1.9, y, when, ha="right", va="center", fontsize=11)
    ax.text(2.3, y, what, ha="left", va="center", fontsize=11, color="#222" if music else "#555")
ax.set_xlim(0, 9.4)
ax.set_ylim(0, n)
ax.axis("off")
ax.set_title("ブルースの年表(青 ＝ 音楽の出来事、灰 ＝ 社会の出来事)", fontsize=12, loc="left")
fig.tight_layout()
fig.savefig(f"{out}/ex12-ブルースの年表.png", dpi=120)
plt.close(fig)
print("ok")
