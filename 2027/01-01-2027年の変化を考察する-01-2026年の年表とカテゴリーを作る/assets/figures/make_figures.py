"""まとめ記事の図を作る。HTMLを書き、Chrome のヘッドレスで PNG にする。

使い方: python3 make_figures.py   (出力は assets/note-*.png)
"""
import pathlib, subprocess, tempfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """
*{box-sizing:border-box;margin:0}
body{width:1280px;background:#fff;color:#191919;padding:44px 48px;
 font-family:'Hiragino Kaku Gothic ProN','Hiragino Sans',sans-serif;line-height:1.5;word-break:auto-phrase}
h1{font-size:32px;font-weight:600}
.key{display:flex;align-items:center;gap:10px;color:#666;font-size:20px;margin:10px 0 22px}
.dot{width:14px;height:14px;border-radius:50%;background:#257de0;flex:none}
"""

def shot(name, html, h):
    with tempfile.TemporaryDirectory() as d:
        p = pathlib.Path(d) / "f.html"
        p.write_text(f"<!doctype html><html lang=ja><meta charset=utf-8><style>{CSS}</style>{html}", encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--force-device-scale-factor=1.5", f"--window-size=1280,{h}",
                        f"--screenshot={OUT / name}", p.as_uri()], check=True, capture_output=True)

# (月, 世界の出来事, 日本の出来事)。先頭が * のものは、イランでの戦争、原油、物価、金利に関わる出来事
ROWS = [
 (1, ["米国がベネズエラを攻撃し、大統領を拘束"], ["上野のパンダが中国へ帰る"]),
 (2, ["*米国とイスラエルがイランを攻撃"], ["自民党が衆院選で316議席", "冬季五輪で最多の24個のメダル"]),
 (3, ["*ホルムズ海峡の石油の輸出が10%未満に"], ["*ガソリンが過去最高の190円80銭"]),
 (4, ["中国のDeepSeekが、AI「V4」を公開"], ["武器の輸出を原則として解禁", "*円買いの介入を始める"]),
 (5, ["OpenAIのAIが、数学の予想の誤りを示す"], ["*カルビーが菓子の袋を白黒に変更", "嵐が活動を終える"]),
 (6, ["*ヨーロッパの中央銀行が利上げ", "ベネズエラで大地震"], ["*日銀が利上げ"]),
 (7, ["*米国とイランの停戦の約束が崩れる", "試験中のAIが、別の会社に侵入"], ["皇室典範を改正", "熊本県で震度7の地震"]),
 (8, ["ヨーロッパで記録的な熱波が続く"], ["千葉県で記録的な豪雨"]),
 (9, ["*米国とヨーロッパの中央銀行が利上げ", "OpenAIが、新しいAIの公開を見送る"], ["*日銀が利上げ", "福岡県の人口の減少が確定"]),
 (10, ["Googleが、AI「Gemini 4」を公開"], ["サイバー攻撃の公表が、月233件で最多に"]),
 (11, ["米国の中間選挙で、共和党が両院の多数派を失う", "米中ロの首脳が、初めて3か国で会談"], ["福岡市長選で当選者が出ず、再選挙へ", "防災庁が発足"]),
 (12, ["*米国とヨーロッパの中央銀行が利上げ", "米国がキューバを攻撃"], ["*食料品の消費税を1%に下げる法律が成立", "*日銀が利上げ", "防衛費を5年間で約66兆円に"]),
]
def cell(xs):
    return "".join(f'<p class="{"on" if x[0]=="*" else ""}"><i></i><span>{x.lstrip("*")}</span></p>' for x in xs)
for n, (title, rows, h) in enumerate([("2026年1月〜6月の主な出来事", ROWS[:6], 970), ("2026年7月〜12月の主な出来事", ROWS[6:], 1015)], 1):
    t = "".join(f'<div class=m>{m}月</div><div>{cell(w)}</div><div>{cell(j)}</div>' for m, w, j in rows)
    shot(f"note-timeline-{n}.png", f"""<style>
.g{{display:grid;grid-template-columns:100px 1fr 1fr;border-top:2px solid #191919}}
.g>div{{padding:14px 12px;border-bottom:1px solid #e3e3e3;font-size:28px;line-height:1.4}}
.g .m{{font-weight:600;padding-left:0;white-space:nowrap}} .g .h{{color:#666;font-size:25px}}
.key{{font-size:25px}} h1{{font-size:38px}}
p{{display:flex;gap:12px;align-items:baseline;margin-bottom:6px}} p i{{width:15px;height:15px;border-radius:50%;background:#c4c4c4;flex:none}}
p.on{{font-weight:600}} p.on i{{background:#257de0}}
</style><h1>{title}</h1>
<div class=key><span class=dot></span>イランでの戦争、原油、物価、金利に関わる出来事</div>
<div class=g><div class=h></div><div class=h>世界</div><div class=h>日本</div>{t}</div>""", h)

STEPS = [
 ("2月末", "イランで戦争が始まる", "ホルムズ海峡が事実上封鎖される"),
 ("3月", "石油の輸出が減る", "海峡を通る輸出が、戦争の前の10%未満に"),
 ("3月〜", "原油が高くなる", "2025年の平均は69ドル、2026年は約96ドル"),
 ("春〜秋", "インフレ圧力が強まる", "円安や賃上げも重なる"),
 ("6月〜12月", "中央銀行が利上げする", "9月は、日本、米国、ヨーロッパが同じ月に"),
]
b = '<div class=a>▶</div>'.join(f'<div class=b><span>{d}</span><b>{t}</b><p>{n}</p></div>' for d, t, n in STEPS)
shot("note-flow.png", f"""<style>
.f{{display:flex;align-items:stretch;margin-top:26px}}
.b{{flex:1;border:2px solid #257de0;border-radius:10px;padding:16px 14px;min-height:290px}}
.b span{{color:#666;font-size:22px}} .b b{{display:block;font-size:26px;line-height:1.35;margin:6px 0 10px}}
.b p{{font-size:21px;color:#444}} .a{{align-self:center;color:#257de0;font-size:18px;padding:0 7px}}
.n{{color:#666;font-size:20px;margin-top:18px}}
</style><h1>戦争が、利上げにつながるまで</h1><div class=f>{b}</div>
<div class=n>原油は、1バレル(約159リットル)あたりのブレント原油の価格です。2026年の平均は、米エネルギー情報局の見込みです。</div>""", 500)
