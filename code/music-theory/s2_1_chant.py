"""段階2-1(#204): グレゴリオ聖歌の説明の図。

ex20-ミサで歌う聖歌: 固有文(日ごとに歌詞が変わる)と通常文(どのミサでも同じ歌詞)(Wikipedia「Gregorian chant」英語版)
ex21-音と音節の付け方: 1音節に1音(シラビック)、1音節に数音(ネウマティック)、1つの母音に長い旋律(メリスマティック)
  音の高さは説明用の例で、実際の聖歌の旋律ではない

使い方: python s2_1_chant.py <出力フォルダ>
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

PROPER = ["入祭唱(イントロイトゥス)", "昇階唱(グラドゥアーレ)", "アレルヤ唱", "詠唱(トラクトゥス)", "続唱(セクエンツィア)", "奉納唱(オッフェルトリウム)", "聖体拝領唱(コンムニオ)"]
ORD = ["キリエ(あわれみの賛歌)", "グロリア(栄光の賛歌)", "クレド(信仰宣言)", "サンクトゥス(感謝の賛歌)", "ベネディクトゥス", "アニュス・デイ(平和の賛歌)"]
fig, ax = plt.subplots(figsize=(13, 6.5))
for c, (title, items, col) in enumerate([("固有文: 日や祝日ごとに歌詞が変わる", PROPER, "#1f5fbf"), ("通常文: どのミサでも歌詞が同じ", ORD, "#2a8a3a")]):
    x = c * 6.5
    ax.text(x, 8.4, title, fontsize=13, color=col, weight="bold")
    for i, it in enumerate(items):
        y = 7.3 - i * 1.0
        ax.add_patch(Rectangle((x, y - 0.35), 5.8, 0.7, facecolor="white", edgecolor=col))
        ax.text(x + 0.2, y, it, va="center", fontsize=12)
ax.text(0, -0.3, "このほか、修道院では1日の決まった時刻ごとの祈り(聖務日課)でも聖歌を歌う。\n「ヴィクティメ・パスカリ・ラウデス」は、復活祭のミサで歌う続唱(左の5つ目)", fontsize=11)
ax.set_xlim(-0.2, 12.6)
ax.set_ylim(-0.9, 8.9)
ax.axis("off")
ax.set_title("ミサで歌うグレゴリオ聖歌の種類", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex20-ミサで歌う聖歌.png", dpi=120)

EX = [("シラビック\n1つの音節に1つの音", [("Glo", [3]), ("ri", [4]), ("a", [3])]),
      ("ネウマティック\n1つの音節に2〜4つの音", [("Glo", [3, 4]), ("ri", [5, 4, 3]), ("a", [2, 3])]),
      ("メリスマティック\n1つの母音に長い旋律", [("Al", [3]), ("le", [4]), ("lu", [5]), ("ia", [5, 6, 5, 4, 5, 3, 4, 2, 3, 4, 3, 2, 1, 2])])]
fig, ax = plt.subplots(figsize=(14, 7))
for r, (title, sy) in enumerate(EX):
    y0 = 5.2 - r * 2.5
    ax.text(-0.3, y0 + 0.6, title, ha="right", va="center", fontsize=11)
    x = 0.0
    for syl, notes in sy:
        x_start = x
        for n in notes:
            ax.plot(x + 0.2, y0 + n * 0.18, "s", color="#333", ms=9)
            x += 0.45
        ax.text((x_start + x - 0.45) / 2 + 0.2, y0 - 0.45, syl, ha="center", fontsize=13, color="#b05a00")
        x += 0.4
ax.text(0, -2.6, "四角は音の高さ(説明用の例で、実際の聖歌の旋律ではない)。下の橙色は、その音で歌う音節", fontsize=10)
ax.set_xlim(-3.3, 11.5)
ax.set_ylim(-3.0, 7.0)
ax.axis("off")
ax.set_title("グレゴリオ聖歌の、歌詞の音節と音の付け方の3つの型", loc="left", fontsize=13)
fig.tight_layout()
fig.savefig(f"{out}/ex21-音と音節の付け方.png", dpi=120)
print("ok")
