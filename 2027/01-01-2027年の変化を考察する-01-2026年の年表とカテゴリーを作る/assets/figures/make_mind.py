"""3本目の記事(日本人の意識)の図を3枚作る(12の軸、2026年の変化、年代別の変化)。

使い方: uv run -q --with pillow python assets/figures/make_mind.py
"""
from make_changes import shot

# 印：now=この1〜2年で変化 / years=数年かけて変化 / same=ほぼ同じ / unk=新しい値がない、または上下している
AXES = [("自分の生き方", [
            ("幸せと生きがい", "years", "「人生を自由に動かせる」と思う人が増えた(2024年まで)"),
            ("お金と暮らし", "same", "「ゆとりがなくなってきた」と答える人の割合は、ほぼ同じ"),
            ("仕事と休み", "years", "仕事より余暇を重く見る人が、10年で増えた"),
            ("健康、老い、信仰", "unk", "信仰心は2018年まで。健康の満足度は、ほぼ同じ")]),
        ("人との関わり", [
            ("家族、結婚、男女", "years", "結婚や子どもを望まない未婚者が増えた(2025年まで)"),
            ("人とのつながり", "same", "孤独を感じる人の割合は、ほぼ同じ(2025年まで)"),
            ("公平と、個人と全体", "years", "「勤勉に働けば成功する」と思う人が減った(2024年まで)")]),
        ("社会と世界", [
            ("政治と国", "now", "外交が悪い方向に向かっていると見る人が増えた"),
            ("情報と技術", "now", "AIを使う人も、AIに不安がある人も増えた"),
            ("自然、環境、災害", "unk", "危機感は上がり下がりし、向きがはっきりしない"),
            ("日本と外国", "now", "外国人が増えることに反対する人が増えた"),
            ("国の安全", "same", "憲法9条の改正への賛否は、ほぼ同じ")])]
TAG = {"now": "1〜2年で変化", "years": "数年かけて変化", "same": "ほぼ同じ", "unk": "はっきりしない"}

def axes():
    n, h = 0, ""
    for s, items in AXES:
        h += f"<h2>{s}</h2>"
        for name, k, d in items:
            n += 1
            h += f'<div class=r><b>{n}</b><div><p class=t>{name}</p><p class=d>{d}</p></div><span class={k}>{TAG[k]}</span></div>'
    shot("note-mind-axes.png", f"""<style>h2{{font-size:27px;font-weight:600;color:#555;margin:24px 0 4px;border-bottom:3px solid #191919;padding-bottom:8px}}
.r{{display:flex;gap:18px;align-items:center;border-bottom:1px solid #d9d9d9;padding:12px 0}}.r b{{font-size:28px;width:40px;text-align:center;color:#666;flex:none}}
.r div{{flex:1}}.t{{font-size:30px;font-weight:600;line-height:1.35}}.d{{font-size:25px;color:#444;line-height:1.4;margin-top:2px}}
.r span{{font-size:24px;font-weight:600;border-radius:8px;padding:8px 0;width:200px;text-align:center;flex:none;border:2px solid #257de0}}
.now{{background:#257de0;color:#fff}}.years{{background:#fff;color:#1b5fb0}}.r .same,.r .unk{{background:#f1f1f1;border-color:#f1f1f1;color:#555;font-weight:400}}.r .unk{{background:#fff;border:2px dashed #b5b5b5}}</style>
<h1>日本人の意識の12の軸と、分かったこと</h1>{h}<p class=n>軸ごとに、主な質問を1つか2つ選びました。ほかの質問では、違う結果になることもあります。</p>""")

X0, W, RH = 30, 940, 132

def rows(data, step=RH, head=True, left=0):
    """data: (見出し, 前, 前の時期, 最新, 最新の時期, 表示の前, 表示の最新)。1行に1つの質問を描く。"""
    x0, w, svg = (X0, W, "") if head else (left, 1000 - left - 30, "")
    for i, (q, a, ta, b, tb, fa, fb) in enumerate(data):
        y = i * step; cy = y + 84 if head else y + step / 2
        xa, xb = x0 + w * a / 100, x0 + w * b / 100
        up = a < b
        (l, lf, lc, lw), (r, rf, rc, rw) = [(xa, fa, "#666", 400), (xb, fb, "#191919", 600)][::1 if up else -1]
        svg += (f'<text x=0 y={y+34} font-size=29 font-weight=600 fill=#191919>{q}</text><text x=1005 y={y+34} font-size=23 fill=#666 text-anchor=end>{ta} → {tb}</text>'
                if head else f'<text x=0 y={cy+10} font-size=28 fill=#191919>{q}</text>')
        svg += f"""<line x1={x0} x2={x0+w} y1={cy} y2={cy} stroke=#e3e3e3 stroke-width=2 />
<line x1={xa} x2={xb} y1={cy} y2={cy} stroke=#9dbcf0 stroke-width=5 />
<circle cx={xa} cy={cy} r=10 fill=#fff stroke=#8a8a8a stroke-width=4 /><circle cx={xb} cy={cy} r=12 fill=#257de0 stroke=#fff stroke-width=2 />
<text x={l-20} y={cy+10} font-size=27 fill={lc} font-weight={lw} text-anchor=end stroke=#fff stroke-width=10 paint-order=stroke>{lf}</text>
<text x={r+20} y={cy+10} font-size=27 fill={rc} font-weight={rw} stroke=#fff stroke-width=10 paint-order=stroke>{rf}</text>"""
    return f'<svg width=1008 height={len(data)*step} style="overflow:visible;display:block">{svg}</svg>'

KEY = """<div style="display:flex;gap:34px;align-items:center;font-size:25px;color:#444;margin:12px 0 14px">
<span><svg width=26 height=26 style="vertical-align:-5px"><circle cx=13 cy=13 r=9 fill=#fff stroke=#8a8a8a stroke-width=4 /></svg> 前の調査</span>
<span><svg width=26 height=26 style="vertical-align:-5px"><circle cx=13 cy=13 r=12 fill=#257de0 /></svg> 最新の調査</span><span>線の左端が0%、右端が100%</span></div>"""

def year2026():
    D = [("暮らしにゆとりがなくなってきた", 56.1, "2025年9月", 54.4, "2026年9月", "56.1%", "54.4%"),
         ("定住する外国人が増えることに反対", 35.6, "2024年", 56.3, "2026年1〜3月", "35.6%", "56.3%"),
         ("日中関係を良好だと思わない", 86.4, "2025年秋", 93.0, "2026年秋", "約86%", "93.0%"),
         ("日韓関係を良好だと思う", 49.2, "2025年秋", 58.9, "2026年秋", "約49%", "58.9%"),
         ("外交が悪い方向に向かっている", 19.1, "2025年秋", 33.9, "2026年秋", "19.1%", "33.9%"),
         ("働く人：仕事で生成AIを月1回以上使う", 22, "2025年7月", 36, "2026年8〜10月", "22%", "36%"),
         ("働く人：AIに仕事を奪われる不安がある", 23.1, "2025年6月", 30.9, "2026年6月", "23.1%", "30.9%")]
    shot("note-mind-2026.png", f"""<h1>この1〜2年で、意識はどう変わったか</h1>{KEY}{rows(D)}
<p class=n>質問ごとに、調べた機関、対象、方法が違います。割合の高さどうしは比べられません。<br>「約」は、報道された増減から計算した値です。</p>""")

def age():
    f = lambda d: [(q, a, "", b, "", f"{a:.1f}%", f"{b:.1f}%") for q, a, b in d]
    AI = f([("18〜29歳", 30.9, 32.4), ("30代", 25.3, 29.8), ("40代", 25.9, 33.3), ("50代", 20.9, 30.9), ("60代", 14.4, 27.6), ("70代", 9.0, 28.8)])
    FO = f([("27〜39歳", 39.1, 63.4), ("40〜49歳", 34.3, 53.0), ("50〜60歳", 34.6, 54.0)])
    H = "font-size:30px;font-weight:600;margin:28px 0 2px"
    S = "font-size:25px;color:#666;margin-bottom:6px"
    shot("note-mind-age.png", f"""<h1>年代別に見た、警戒の強まり方</h1>{KEY}
<p style="{H}">AIに仕事を奪われる不安がある(働いている人)</p><p style="{S}">2025年6月 → 2026年6月。電通総研</p>{rows(AI, 66, False, 170)}
<p style="{H}">定住する外国人が増えることに反対</p><p style="{S}">2024年 → 2026年1〜3月。東京大学。年齢は2026年のもの</p>{rows(FO, 66, False, 170)}
<p class=n>2つの調査は、対象と方法が違います。割合の高さどうしは比べられません。<br>東京大学の調査に、26歳以下と61歳以上の人は入っていません。<br>AIの調査の70代は、働いている人だけなので、人数が少ない可能性があります。</p>""")

if __name__ == "__main__":
    axes(); year2026(); age()
