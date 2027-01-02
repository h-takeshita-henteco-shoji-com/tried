"""軍需企業の売上の伸びと、国内の情報漏えいの件数の棒グラフを作る。数字の出典は assets/research/24-サイバー攻撃と防衛産業.md

使い方: uv run -q --with pillow python assets/figures/make_security.py
"""
from make_changes import shot

CSS = """<style>.r{display:flex;align-items:center;margin:18px 0;font-size:28px}.r>span{width:400px;flex:none;line-height:1.35}.t{flex:1;display:flex;align-items:center;border-left:2px solid #8a8a8a}
.t i{height:46px;border-radius:0 4px 4px 0;flex:none}.t b{font-weight:600;margin-left:14px;white-space:nowrap}</style>"""

def bars(rows, top):
    return "".join(f'<div class=r><span>{n}</span><div class=t><i style="width:{v/top*68:.1f}%;background:{c}"></i><b>{t}</b></div></div>' for n, v, t, c in rows)

B, G = "#257de0", "#a3a3a3"
ARMS = [("日本(6社)", 23, "23%", B), ("ロシア(2社)", 21, "21%", G), ("韓国(4社)", 18, "18%", G), ("ヨーロッパ(27社)", 13, "13%", G),
        ("中東(9社)", 12, "12%", G), ("米国(38社)", 3.6, "3.6%", G), ("中国(8社)", 3.2, "3.2%", G)]
shot("note-arms.png", f"""{CSS}<h1>軍需企業の売上は、2025年にどれだけ増えたか</h1><div style="margin-top:28px">{bars(ARMS, 23)}</div>
<p class=n>世界の上位100社のうち、主な国と地域の企業の合計。兵器と軍事サービスの売上の、前年からの増加率(物価の影響を除く)。ヨーロッパはロシアを除きます。<br>ストックホルム国際平和研究所(SIPRI)の2026年12月の発表から作成。</p>""")

LEAK = [("2025年(1年間)", 4953, "約4,953万件", G), ("2026年(1〜11月)", 66596, "約6億6,600万件", B), ("うち10月だけ", 31880, "約3億1,900万件", "#a9c9f3")]
shot("note-leak.png", f"""{CSS}<h1>サイバー攻撃で国内の組織から漏れた情報の件数</h1><div style="margin-top:28px">{bars([(n, v, t, c) for n, v, t, c in LEAK], 66596 * 68 / 58)}</div>
<p class=n>漏れた可能性のある情報も含みます。メールの誤送信や紛失などは含みません。<br>MM総研の2026年12月の発表から作成。</p>""")
