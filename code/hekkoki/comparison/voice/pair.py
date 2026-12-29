"""さよときぬに、別々の種類の要素で特徴を付け、会話で聴き分けやすいかを確かめる(#280)。

使い方は elements.py と同じ環境で: python pair.py cast.py の声の場所 出力先
特定の人の声には似せない。もとの声は、AIで作った架空の人(さよA、きぬC)。
"""

import re
import sys
from pathlib import Path

import numpy as np
import pyworld as world
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import elements  # noqa: E402

TALK = [("kinu", "kinu-C-1", "おや。今のは、どの椀だい"), ("sayo", "sayo-A-2", "……この、一番下の"), ("kinu", "kinu-C-3", "そりゃ新吉のだ。持ち主によく似て、腹が減る"), ("sayo", "sayo-A-4", "実家じゃ、このくらいの柱を一本、折りました")]
HUSKY = {"weak": {"breath": 0.2, "rough": 0.08}, "middle": {"breath": 0.32, "rough": 0.16}, "strong": {"breath": 0.45, "rough": 0.26}}
LIGHT = {"weak": ({"semitone": 1.5, "formant": 1.04}, 1.08), "middle": ({"semitone": 2.5, "formant": 1.08}, 1.15), "strong": ({"semitone": 4, "formant": 1.12}, 1.22)}
SETS = {"0-plain": ("もとの声どうし", {}, ({}, 1)),
        "1-same": ("同じ要素(高さ)だけで分ける", {"semitone": -2.5}, ({"semitone": 2.5}, 1)),
        "2-weak": ("別々の要素で分ける・弱", HUSKY["weak"], LIGHT["weak"]),
        "3-middle": ("別々の要素で分ける・中", HUSKY["middle"], LIGHT["middle"]),
        "4-strong": ("別々の要素で分ける・強", HUSKY["strong"], LIGHT["strong"])}


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    parts = {}
    for _, name, _ in TALK:
        x, rate = sf.read(source / f"{name}.wav")
        parts[name] = elements.analyse((x if x.ndim == 1 else x.mean(1)).astype(float), rate)
    natural = world.synthesize
    for key, (_, husky, (light, slow)) in SETS.items():
        talk = []
        for who, name, _ in TALK:
            pace = slow if who == "sayo" else 1
            # 1コマの長さを延ばして、高さを変えずにゆっくりにする
            elements.world.synthesize = lambda f, s, a, r, p, pace=pace: natural(f, s, a, r, p * pace)
            y = elements.level(elements.render(parts[name], rate, **(husky if who == "kinu" else light)))
            sf.write(out / f"{key}-{name}.wav", y, rate)
            talk += [y, np.zeros(int(0.45 * rate))]
        sf.write(out / f"{key}.wav", np.concatenate(talk), rate)
    elements.world.synthesize = natural


def page():
    import transplant_page as base

    out = Path(sys.argv[2])
    html = '<section><h2>会話で聴く</h2><p>' + "<br>".join(("きぬ" if w == "kinu" else "さよ") + f"「{t}」" for w, _, t in TALK) + '</p><div class="row">' + "".join(f'<button data-src="{base.data(out / (k + ".wav"))}">{v[0]}</button>' for k, v in SETS.items()) + "</div></section>"
    for title, name in (("きぬだけ聴く(息の漏れと、薄いざらつき)", "kinu-C-3"), ("さよだけ聴く(少し高く、のどを短めに、ゆったり)", "sayo-A-4")):
        html += f'<section><h2>{title}</h2><p><button class="all">▶ 順に全部聴く</button></p><div class="row">' + "".join(f'<button data-src="{base.data(out / f"{k}-{name}.wav")}">{t}</button>' for k, t in (("0-plain", "もとの声"), ("2-weak", "弱"), ("3-middle", "中"), ("4-strong", "強"))) + "</div></section>"
    text = re.sub(r"<main>.*?</main>", lambda m: f"<main><h1>別々の要素で、二人を分ける</h1><p>AIで作った架空の声です。特定の人の声には似せていません。</p>{html}</main>", base.page, flags=re.S)
    (out / "index.html").write_text(text.replace(".row button:last-child{border:2px solid #b04a30;background:#fff}", ""))


if __name__ == "__main__":
    main()
    page()
