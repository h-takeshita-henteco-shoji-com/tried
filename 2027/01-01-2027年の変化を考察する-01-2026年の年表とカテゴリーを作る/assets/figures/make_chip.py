"""世界の半導体市場の棒グラフを作る。数字の出典は assets/research/23-半導体.md

使い方: uv run -q --with pillow python assets/figures/make_chip.py
"""
from make_changes import shot

D = [("2025年(実績)", 7956, "7,956億ドル", "#a3a3a3"), ("2026年(予測)", 18032, "1兆8,032億ドル", "#257de0"), ("2027年(予測)", 25986, "2兆5,986億ドル", "#a9c9f3")]
bars = "".join(f'<div class=r><span>{y}</span><div class=t><i style="width:{v/25986*72:.1f}%;background:{c}"></i><b>{t}</b></div></div>' for y, v, t, c in D)
shot("note-chip.png", f"""<style>.r{{display:flex;align-items:center;margin:22px 0;font-size:28px}}.r>span{{width:200px;flex:none}}.t{{flex:1;display:flex;align-items:center;border-left:2px solid #8a8a8a}}
.t i{{height:58px;border-radius:0 4px 4px 0;flex:none}}.t b{{font-weight:600;margin-left:14px;white-space:nowrap}}</style>
<h1>世界の半導体市場</h1><div style="margin-top:28px">{bars}</div><p class=n>世界半導体市場統計(WSTS)の2026年12月の発表から作成。2026年の年間の実績は、まだ発表されていません。</p>""")
