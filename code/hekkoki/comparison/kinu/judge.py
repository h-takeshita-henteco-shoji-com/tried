"""python kinu/judge.py 描いた画像のフォルダ(K) 出力先 : 名前を伏せて年齢と人物を答える画面(judge.html)と、答え(answer.json)を作る。Blender環境のPythonで実行する。

年齢は、形・肌・しわ・白髪を1つずつ足した顔で聞く。人物は、髪と着物を隠した顔だけで聞く。並び順は乱数で決める。
"""

import base64
import io
import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

K, out = Path(sys.argv[1]), Path(sys.argv[2])
rng = random.Random(20261229)
AGE = {"さよ": K / "cross/sayo-sayo/F4/front.png", "A 形だけきぬ": K / "cross/kinu-sayo/F4/front.png", "B ＋肌の色": K / "stage/B/F4/front.png", "C ＋しわ": K / "stage/C/F4/front.png", "D ＋白髪": K / "stage/D/F4/front.png"}
WHO = {f"{n} {v}": (K / "judge" / (d + t) / f"{f}.png", at) for n, d, at0, at1 in (("さよ", "sayo", (306, 408, 146), (428, 405, 108)), ("きぬ", "kinu", (312, 418, 146), (450, 415, 108))) for v, t, f, at in (("正面", "", "rest", at0), ("斜め", "-turn", "rest", at1), ("ほほえみ", "", "smile", at0))}


def data(im, w):
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "WEBP", quality=90)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()


def face_only(path, at):
    im = Image.open(path).convert("L").convert("RGB")  # 肌の色だけで分かってしまわないよう、白黒にする
    a, b = at[2], 186
    at = at[:2]
    pad = 160 - a
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse((at[0] - a, at[1] - b, at[0] + a, at[1] + b), fill=255)
    back = Image.new("RGB", (im.width + 200, im.height), "#8b8b88")
    done = Image.composite(im, Image.new("RGB", im.size, "#8b8b88"), mask.filter(ImageFilter.GaussianBlur(4)))
    back.paste(done, (0, 0))
    return back.crop((at[0] - a - pad, at[1] - b - 14, at[0] + a + pad, at[1] + b + 14))


def cut(path):
    im = Image.open(path).convert("RGB")
    k = im.height / 896
    return im.crop((round(40 * k), 20, im.width - round(40 * k), round(690 * k)))


ages, who = list(AGE), list(WHO)
rng.shuffle(ages)
rng.random()
rng.shuffle(who)
one = "".join(f'<figure><img src="{data(cut(AGE[n]), 420)}" alt="顔{i}"><figcaption>顔{i}<label>何歳に見えますか <input type="number" min="10" max="99" data-q="顔{i}"> 歳</label></figcaption></figure>' for i, n in enumerate(ages, 1))
two = "".join(f'<figure><img src="{data(face_only(*WHO[n]), 320)}" alt="顔だけ{i}"><figcaption>顔だけ{i}<span>' + "".join(f'<label><input type="radio" name="w{i}" value="{k}" data-q="顔だけ{i}"> {k}</label>' for k in ("さよ", "きぬ", "分からない")) + "</span></figcaption></figure>" for i, n in enumerate(who, 1))
out.mkdir(parents=True, exist_ok=True)
(out / "answer.json").write_text(json.dumps({"年齢": {f"顔{i}": n for i, n in enumerate(ages, 1)}, "人物": {f"顔だけ{i}": n for i, n in enumerate(who, 1)}}, ensure_ascii=False, indent=1))
(out / "judge.html").write_text(f"""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>きぬの顔を判定する(#277)</title>
<style>
body{{margin:0 auto;max-width:1280px;padding:24px;background:#f6f5f2;color:#222;font:16px/1.7 system-ui,"Hiragino Sans",sans-serif}}
h1{{font-size:1.4rem;margin:0}}h2{{font-size:1.15rem;margin:32px 0 6px}}
.g{{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}}.five{{grid-template-columns:repeat(5,1fr)}}.six{{grid-template-columns:repeat(6,1fr)}}@media(max-width:900px){{.five,.six{{grid-template-columns:repeat(2,1fr)}}}}
figure{{margin:0;background:#fff;border:1px solid #ddd9d0;border-radius:10px;overflow:hidden}}img{{width:100%;display:block}}figcaption{{padding:8px 10px;font-weight:600}}label{{display:block;font-weight:400;font-size:.92rem}}input[type=number]{{width:4em;font:inherit}}
textarea{{width:100%;height:9em;font:inherit;box-sizing:border-box}}button{{font:inherit;padding:8px 20px;border-radius:99px;border:0;background:#1f6f5c;color:#fff;cursor:pointer}}
</style>
<h1>きぬの顔を判定する</h1><p>第一印象で答えてください。名前は伏せてあり、並び順は乱数で決めました。この画面の答えは、どこにも送信されません。</p>
<h2>1. それぞれ、何歳に見えますか</h2><div class="g five">{one}</div>
<h2>2. 髪と着物を隠した顔は、さよときぬのどちらですか</h2><p>肌の色で分かってしまわないよう、白黒にしました。</p><div class="g six">{two}</div>
<h2>3. 答えをコピーして、チャットに貼る</h2><textarea id="t" readonly></textarea><p><button id="b">コピーする</button></p>
<script>
const t=document.getElementById("t");
const show=()=>{{const r={{}};document.querySelectorAll("[data-q]").forEach(e=>{{const q=e.dataset.q;if(e.type==="radio"){{if(e.checked)r[q]=e.value;else r[q]??="—"}}else r[q]=e.value||"—"}});t.value=Object.entries(r).map(([k,v])=>k+": "+v).join("\\n")}};
document.addEventListener("input",show);show();
document.getElementById("b").onclick=()=>{{t.select();navigator.clipboard?.writeText(t.value).catch(()=>document.execCommand("copy"))}};
</script></html>""")
print("作成", (out / "judge.html").stat().st_size // 1000, "KB")
