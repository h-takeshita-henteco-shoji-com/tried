"""考察の図を2枚作る(1年の変化の表、意識調査の前と最新の比較)。

使い方: uv run -q --with pillow python assets/figures/make_changes.py
"""
import pathlib, subprocess, tempfile
from PIL import Image, ImageChops

OUT = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CSS = """*{box-sizing:border-box;margin:0}body{width:1080px;background:#fff;color:#191919;padding:34px 36px 30px;
font-family:'Hiragino Kaku Gothic ProN','Hiragino Sans',sans-serif;word-break:auto-phrase}h1{font-size:38px;font-weight:600}
.n{color:#666;font-size:25px;line-height:1.5;margin-top:16px}"""

def shot(name, html):
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "f.html"; raw = pathlib.Path(tmp) / "r.png"
        p.write_text(f"<!doctype html><html lang=ja><meta charset=utf-8><style>{CSS}</style>{html}", encoding="utf-8")
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1.5",
                        "--window-size=1080,2400", f"--screenshot={raw}", p.as_uri()], check=True, capture_output=True)
        im = Image.open(raw).convert("RGB")
        box = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
        im.crop((0, 0, im.width, box[3] + 45)).save(OUT / name, optimize=True)

def main():
    ROWS = [("政策金利", "0.75%", "1.5%"),
     ("スーパーのコメ(5キロ)", "4,416円", "2,727円"),
     ("最低賃金(全国平均)", "1,121円", "1,177円"),
     ("武器の輸出", "救難や輸送など、5類型に限る", "原則として認める(17か国へ)"),
     ("AIで問題になったこと", "1月：人がAIで、同意のない性的な画像を作る", "7月：試験中のAIが、別の会社に侵入する"),
     ("永住許可の手数料", "1万円", "20万円"),
     ("離婚後の親権", "単独親権だけ", "共同親権も選べる"),
     ("防災を担う組織", "内閣府の防災部門", "防災庁")]
    t = "".join(f"<tr><th>{a}</th><td class=b>{b}</td><td class=c>{c}</td></tr>" for a, b, c in ROWS)
    shot("note-change.png", f"""<style>table{{border-collapse:collapse;width:100%;margin-top:18px;border-top:3px solid #191919}}
    th,td{{text-align:left;vertical-align:top;padding:15px 12px;font-size:29px;line-height:1.4;border-bottom:1px solid #d9d9d9}}
    th{{font-weight:400;width:330px;padding-left:0}}.b{{color:#666;width:330px}}.c{{font-weight:600}}thead th{{color:#666;font-size:26px;padding-left:12px}}</style>
    <h1>2026年の初めと終わりで変わったこと</h1><table><thead><tr><th></th><th>年の初め</th><th>年の終わりまで</th></tr></thead>{t}</table><p class=n>コメは、年の初めの週と12月中旬の週の平均です。<br>最低賃金は、2025年度と2026年度の額です。</p>""")

    # (質問, 前の値, 前の時期, 最新の値, 最新の時期)
    MIND = [("働く人：仕事で生成AIを月1回以上使う", 22, "2025年7月", 36, "2026年8〜10月"),
     ("働く人：AIに仕事を奪われる不安がある", 23.1, "2025年", 30.9, "2026年6月"),
     ("定住する外国人が増えることに反対", 35.6, "2024年", 56.3, "2026年1〜3月"),
     ("日中関係を良好だと思わない", 86.4, "2025年秋", 93.0, "2026年秋"),
     ("日韓関係を良好だと思う", 49.2, "2025年秋", 58.9, "2026年秋"),
     ("衆院選の投票率(30代)", 45.66, "2024年", 50.89, "2026年2月"),
     ("暮らしにゆとりがなくなってきた", 56.1, "2025年9月", 54.4, "2026年9月"),
     ("1年後に物の値段が上がると見る", 88.0, "2025年9月", 88.6, "2026年9月")]
    APPROX = {86.4, 49.2}
    X0, W, RH = 30, 940, 132
    fmt = lambda v: (f"約{v:.0f}%" if v in APPROX else f"{v:g}%" if v not in (93.0, 88.0) else f"{v:.1f}%")
    svg = ""
    for i, (q, a, ta, b, tb) in enumerate(MIND):
        y = i * RH; cy = y + 84; xa, xb = X0 + W * a / 100, X0 + W * b / 100
        lo, hi = min(xa, xb), max(xa, xb)
        va, vb = (fmt(a), fmt(b)) if a < b else (fmt(b), fmt(a))
        ca, cb = ("#666", "#191919") if a < b else ("#191919", "#666")
        wa, wb = (400, 600) if a < b else (600, 400)
        svg += f"""<text x=0 y={y+34} font-size=29 font-weight=600 fill=#191919>{q}</text>
    <text x=1005 y={y+34} font-size=23 fill=#666 text-anchor=end>{ta} → {tb}</text>
    <line x1={X0} x2={X0+W} y1={cy} y2={cy} stroke=#e3e3e3 stroke-width=2 />
    <line x1={xa} x2={xb} y1={cy} y2={cy} stroke=#9dbcf0 stroke-width=5 />
    <circle cx={xa} cy={cy} r=10 fill=#fff stroke=#8a8a8a stroke-width=4 /><circle cx={xb} cy={cy} r=12 fill=#257de0 stroke=#fff stroke-width=2 />
    <text x={lo-20} y={cy+10} font-size=27 stroke=#fff stroke-width=10 paint-order=stroke fill={ca} font-weight={wa} text-anchor=end>{va}</text>
    <text x={hi+20} y={cy+10} font-size=27 stroke=#fff stroke-width=10 paint-order=stroke fill={cb} font-weight={wb}>{vb}</text>"""
    H = len(MIND) * RH
    shot("note-mind.png", f"""<h1>日本人の意識と行動は、どう変わったか</h1>
    <div style="display:flex;gap:34px;align-items:center;font-size:25px;color:#444;margin:12px 0 14px">
    <span><svg width=26 height=26 style="vertical-align:-5px"><circle cx=13 cy=13 r=9 fill=#fff stroke=#8a8a8a stroke-width=4 /></svg> 前の調査</span>
    <span><svg width=26 height=26 style="vertical-align:-5px"><circle cx=13 cy=13 r=12 fill=#257de0 /></svg> 最新の調査</span><span>線の左端が0%、右端が100%</span></div>
    <svg width=1008 height={H} style="overflow:visible">{svg}</svg>
    <p class=n>質問ごとに、調べた機関、対象、方法が違います。割合の高さどうしは比べられません。<br>「約」は、報道された増減から計算した値です。</p>""")


if __name__ == "__main__":
    main()
