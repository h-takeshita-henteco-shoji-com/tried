"""python page.py assetsのフォルダ 作業用キャッシュ(275-...) : 顔の比較を1枚のHTMLにまとめる。"""

import base64
import csv
import io
import json
import sys
from pathlib import Path

from PIL import Image

A, C = Path(sys.argv[1]), Path(sys.argv[2])
F, N = C / "face", C / "nov-check/398"


def img(p, box):
    b = io.BytesIO()
    Image.open(p).convert("RGB").crop(box).resize((360, 420)).save(b, "WEBP", quality=86)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


s1 = {r["name"]: r for r in csv.DictReader((A / "face/scores.csv").open())}
s2 = {r["name"]: r for r in csv.DictReader((A / "face/likeness.csv").open())}
B = (250, 130, 850, 830)
one = []
for name, used, key, folder in [
    ("見本", "架空の顔(体と同じ見本)", None, F / "ref/hair"),
    ("標準の顔", "画像を使わない", "standard", F / "drawn/standard"),
    ("自動推定", "正面1枚", "auto-front", F / "drawn/auto-front"),
    ("付属の仕上げ処理", "正面", "official-front", F / "drawn/official-front"),
    ("付属の仕上げ処理", "正面と横", "official-front_side", F / "drawn/official-front_side"),
    ("反復修正", "正面", "fix-front-from-standard", F / "drawn/fix-front-from-standard"),
    ("反復修正(最良)", "正面と横", "fix-front_side-from-standard", F / "drawn/fix-front_side-from-standard"),
    ("自動推定から反復修正", "正面と横", "fix-front_side-from-auto", F / "drawn/fix-front_side-from-auto"),
]:
    r = s1.get(key)
    one.append(dict(name=name, used=used, images=[img(folder / (v + ".png"), B) for v in ("front", "oblique", "side")],
                    values=[r["surface_mean_mm"] + "mm", r["oblique_mark_px"] + "画素", r["reverse_mark_px"] + "画素"] if r else None))
two = [dict(name="見本", used="承認済みの嫁の顔(#403)。斜めと横は推定した絵", values=None, images=[img(F / f"yome/hair/{v}.png", (0, 0, 606, 707)) for v in ("front", "oblique", "side")])]
for name, used, key, pre in [
    ("標準の顔", "画像を使わない", "GNM標準", str(N / "F-")),
    ("反復修正", "正面", "GNM正面", str(N / "F2front-")),
    ("反復修正(最良)", "正面と横", "GNM正面と横", str(N / "F2front_side-")),
    ("LLMが名前付き項目を修正", "正面と横。5回目", "MPFB5回目", str(F / "named5") + "/"),
]:
    r = s2[key]
    box = lambda a: (222 - (90 if a == 90 else 0), 150, 802 - (90 if a == 90 else 0), 827)
    two.append(dict(name=name, used=used, images=[img(f"{pre}face-{a}.png", box(a)) for a in (0, 45, 90)],
                    values=[r[k] + "mm" for k in ("front_mm", "oblique_mm", "side_mm", "front_mouth_mm")]))
three = [dict(name=n, used=u, values=None, images=[img(N / f"{c}/F2-{k}.png" if c else N / f"F2-{k}.png", (190, 150, 830, 897)) for k in ks]) for n, u, c, ks in [
    ("差し替え前", "8体目の以前の顔", "F2-oldface", ("face-0", "face-45", "face-90")),
    ("差し替え後", "反復修正(正面と横)の顔", "", ("face-0", "face-45", "face-90")),
    ("差し替え後・目を閉じる", "まばたきを1.08倍に強めた", "", ("blink-0", "blink-45", "blink-90")),
    ("差し替え後・口を開く", "元の動きをそのまま使用", "", ("mouth-0", "mouth-45", "mouth-90")),
]]
sp = {r["name"]: r for r in csv.DictReader((A / "face/parts.csv").open())}
t = sp["見本"]
eyes = {r["name"]: r["oblique"] for r in csv.DictReader((A / "face/eyes.csv").open())}
eye = {"今回": eyes["両方"], "GNM正面と横": eyes["前回の反復修正（眉などを直す前）"]}
four = [dict(two[0], values=["—", "—", "—", "—", "—", t["brow_tilt"] + "度", t["iris_width"], t["lip_height"]])]
for name, used, key, pre in [
    ("部位を直した顔(最良)", "正面と横。眉・唇・目元・生え際は正面から", "今回", str(F / "parts") + "/"),
    ("前回の反復修正", "正面と横。眉・瞳・髪は仮の部品", "GNM正面と横", str(N / "F2front_side-")),
    ("LLMが名前付き項目を修正", "正面と横。眉・瞳・髪は仮の部品", "MPFB5回目", str(F / "named5") + "/"),
]:
    r = sp[key]
    lip = key != "MPFB5回目"  # 唇を肌と同じ色で描いたので、範囲を読み取れない
    four.append(dict(name=name, used=used, images=[img(f"{pre}face-{a}.png", (222 - (90 if a == 90 else 0), 170, 802 - (90 if a == 90 else 0), 847)) for a in (0, 45, 90)],
                     values=[eye.get(key, "—"), r["brow_iou_front"] + "%", r["brow_iou_oblique"] + "%", r["lip_iou_front"] + "%" if lip else "—", r["lip_iou_oblique"] + "%" if lip else "—", r["brow_tilt"] + "度", r["iris_width"], r["lip_height"] if lip else "—"]))
sf = {r["name"]: r for r in csv.DictReader((A / "face/likeness-family.csv").open())}
spf = {r["name"]: r for r in csv.DictReader((A / "face/parts-family.csv").open())}
ef = {r["name"]: r for r in csv.DictReader((A / "face/eyes-family.csv").open())}
five = [dict(two[0])]
wide = lambda a: (222 - (90 if a == 90 else 0), 170, 802 - (90 if a == 90 else 0), 847)
for name, used, key, pre in [
    ("GNM・形だけ", "数値170個", "GNM", str(N / "F2fam-")),
    ("MakeHuman・形だけ", "変形データ258個", "MakeHuman", str(F / "famv/MakeHuman") + "/"),
    ("MHR・形だけ", "数値20個", "MHR", str(F / "famv/MHR") + "/"),
]:
    r = sf[key]
    five.append(dict(name=name, used=used, images=[img(f"{pre}face-{a}.png", wide(a)) for a in (0, 45, 90)], values=[r[k] + "mm" for k in ("front_mm", "oblique_mm", "side_mm", "front_mouth_mm")] + ["—", "—", "—"]))
for name, key, pre in [("GNM・部位も写した", "GNM", str(F / "parts") + "/"), ("MakeHuman・部位も写した", "MakeHuman", str(F / "parts-mh") + "/")]:
    r, q = ef[key], spf[key]
    five.append(dict(name=name, used="眉・唇・目元・生え際を写した", images=[img(f"{pre}face-{a}.png", wide(a)) for a in (0, 45, 90)], values=[r["front_mm"] + "mm", r["oblique_mm"] + "mm", r["side_mm"] + "mm", r["mouth_mm"] + "mm", q["brow_iou_oblique"] + "%", q["lip_iou_oblique"] + "%", r["eye_oblique"]]))
sv = {r["name"]: r for r in csv.DictReader((A / "face/free/likeness-free.csv").open())}
mm = {}
for r in csv.DictReader((A / "face/free/scores-free.csv").open()):
    mm.setdefault((r["model"], r["condition"], r["face"] == "ref"), []).append(float(r["surface_mm"]))
six = [dict(two[0])]
for name, used, key, m, c in [
    ("GNM・数値だけ", "頂点を動かす前", "GNM-P", "gnm", "P"),
    ("GNM・頂点も動かす", "点・輪郭・陰影", "GNM-V2m", "gnm", "V2m"),
    ("MakeHuman・数値だけ", "頂点を動かす前", "MakeHuman-P", "mh", "P"),
    ("MakeHuman・頂点も動かす", "点・輪郭", "MakeHuman-V1", "mh", "V1"),
    ("MakeHuman・頂点も動かす", "点・輪郭・陰影", "MakeHuman-V2", "mh", "V2"),
]:
    r = sv[key]
    e = [sum(mm[m, c, x]) / len(mm[m, c, x]) for x in (False, True)]
    six.append(dict(name=name, used=used, images=[img(F / f"free/views/{key}/face-{a}.png", wide(a)) for a in (0, 45, 90)], values=[*[r[k] + "mm" for k in ("front_mm", "oblique_mm", "side_mm")], *[f"{x:.2f}mm" for x in e]]))
data = dict(one=one, two=two, three=three, four=four, five=five, six=six)
html = Path(__file__).with_name("page.html").read_text()
(A / "face/index.html").write_text(html.replace("/*DATA*/", json.dumps(data, ensure_ascii=False)))
