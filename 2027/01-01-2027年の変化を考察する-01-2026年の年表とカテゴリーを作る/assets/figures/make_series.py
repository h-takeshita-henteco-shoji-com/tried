"""連載の全体図を作る。読んでいる記事だけを青で示す。

使い方: uv run -q --with pillow python assets/figures/make_series.py
"""
from make_changes import shot

A = [("2026年を振り返る", [("2026年に何が起きて、何が変わったか", "出来事、世の中の変化、日本人の意識をまとめる"),
                    ("2026年の予想は、当たったか", "1年前の予想を、実際の出来事と比べる"),
                    ("2026年は、過去のどの年に似ているか", "似た出来事の翌年に、何が起きたかを見る")]),
     ("2027年の予定を確かめる", [("2027年に、何が決まっているか", "選挙、新しい制度、人口などを整理する")]),
     ("2027年を考える", [("2027年は、どう変わるか", "ここまでの材料をもとに考える")])]

def series(name, stages, now):
    n, h = 0, ""
    for s, items in stages:
        h += f"<h2>{s}</h2>"
        for t, d in items:
            n += 1
            on = n == now
            h += f'<div class="r{" on" if on else ""}"><b>{n}</b><div><p class=t>{t}</p><p class=d>{d}</p></div>{"<span>この記事</span>" if on else ""}</div>'
    shot(name, f"""<style>h2{{font-size:27px;font-weight:600;color:#555;margin:26px 0 10px}}
.r{{display:flex;gap:22px;align-items:center;border:2px solid #d0d0d0;border-radius:10px;padding:15px 20px;margin-bottom:10px}}
.r b{{font-size:34px;width:34px;text-align:center;color:#666;flex:none}}.r div{{flex:1}}.t{{font-size:31px;font-weight:600;line-height:1.35}}.d{{font-size:26px;color:#555;line-height:1.4;margin-top:2px}}
.on{{background:#257de0;border-color:#257de0;color:#fff}}.on b,.on .d{{color:#fff}}.r span{{font-size:25px;font-weight:600;background:#fff;color:#1b5fb0;border-radius:8px;padding:7px 14px;white-space:nowrap}}</style>
<h1>連載「2027年の変化を考える」の全体</h1>{h}""")

if __name__ == "__main__":
    series("note-series.png", A, 1)
