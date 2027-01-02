"""日本の原油の輸入量(2025年と2026年)と、中東への依存度の折れ線グラフを作る。

使い方: uv run -q --with pillow python assets/figures/make_oil.py
数字と出典は assets/research/22-原油の輸入量.md
"""
from make_changes import shot

V25 = [1317, 1070, 1244, 1187, 1184, 947, 1002, 1093, 1124, 1173, 1159, 1473]   # 万キロリットル
V26 = [1213, 1177, 1039, 407, 729, 1003, 1172, 1236, 925, 1224, 1220]
ME26 = [95.1, 94.2, 95.9, 87.6, 73.9, 62.3, 58.9, 60.7, 68.4, 79.1, 76.0]       # %
X0, X1 = 95, 970
x = lambda i: X0 + (X1 - X0) * i / 11

def panel(h, top, ticks, unit, lines, labels, extra=""):
    y = lambda v: h - 50 - (h - 110) * v / top
    s = ""
    for t in ticks:
        s += f'<line x1={X0-20} x2={X1+15} y1={y(t)} y2={y(t)} stroke="{"#8a8a8a" if t == 0 else "#e6e6e6"}" stroke-width=1.5 /><text x={X0-30} y={y(t)+9} text-anchor=end class=a>{t:,}</text>'
    for i in range(12):
        s += f'<text x={x(i)} y={h-12} text-anchor=middle class=a>{i+1}月</text>'
    wx = (x(1) + x(2)) / 2
    s += f'<line x1={wx} x2={wx} y1=34 y2={y(0)} stroke="#777" stroke-width=2 stroke-dasharray="5 6" /><text x={wx+10} y=30 class=n>2月28日 イランで戦争が始まる</text>'
    for vals, col, w in lines:
        pts = " ".join(f"{x(i):.1f},{y(v):.1f}" for i, v in enumerate(vals))
        s += f'<polyline points="{pts}" fill=none stroke="{col}" stroke-width={w} stroke-linejoin=round stroke-linecap=round />'
        s += "".join(f'<circle cx={x(i):.1f} cy={y(v):.1f} r=7 fill="{col}" stroke="#fff" stroke-width=2.5 />' for i, v in enumerate(vals))
    for i, v, dx, dy, anc, cls, t in labels:
        s += f'<text x={x(i)+dx} y={y(v)+dy} text-anchor={anc} class={cls}>{t}</text>'
    return f'<svg width=1008 height={h} viewBox="0 0 1008 {h}">{s}{extra}</svg>'

if __name__ == "__main__":
    B, G = "#257de0", "#a3a3a3"
    p1 = panel(520, 1600, [0, 400, 800, 1200, 1600], "", [(V25, G, 4), (V26, B, 5)],
               [(3, 407, 0, 42, "middle", "v", "4月 407")])
    p2 = panel(400, 100, [0, 50, 100], "", [(ME26, B, 5)],
               [(0, 95.1, 0, 42, "middle", "v", "95.1%"), (6, 58.9, 0, 44, "middle", "v", "58.9%"), (10, 76.0, 0, 44, "middle", "v", "76.0%")])
    shot("note-oil.png", f"""<style>h2{{font-size:30px;font-weight:600;margin:30px 0 8px}}.k{{display:flex;gap:30px;font-size:25px;color:#444;margin-bottom:6px}}.k i{{display:inline-block;width:38px;height:6px;border-radius:3px;margin-right:10px;vertical-align:middle}}
svg{{display:block;font-family:inherit}}.a{{font-size:23px;fill:#666}}.n{{font-size:24px;fill:#444}}.v{{font-size:28px;font-weight:600;fill:#191919}}.g{{font-size:28px;font-weight:600;fill:#666}}.s{{font-size:23px;color:#666;line-height:1.5;margin-top:22px}}</style>
<h1>日本の原油の輸入は、4月に大きく減り、夏に戻った</h1>
<h2>輸入した量(万キロリットル)</h2><div class=k><span><i style="background:{G}"></i>2025年</span><span><i style="background:{B}"></i>2026年</span></div>{p1}
<h2>原油の輸入の中東依存度(2026年、%)</h2>{p2}
<p class=s>経済産業省の統計から作成。量は石油連盟のまとめ、依存度は石油統計速報の報道による。2026年10月と11月の量と、依存度は、速報の値。12月は未発表。</p>""")
