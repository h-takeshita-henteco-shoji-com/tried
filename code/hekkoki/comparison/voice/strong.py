"""強い個性の声を、要素を大きく動かして3つ作る(#280)。特定のキャラクターや人の声には似せない。

使い方は elements.py と同じ環境で: python strong.py cast_timbre.py の声の場所 出力先
"""

import base64
import sys
from pathlib import Path

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import analyse, level, render  # noqa: E402

VOICES = [
    ("豆つぶの声", "体がとても小さい。のどを短く、高さも上げ、響きを明るくした", "sayo-16", {"semitone": 2, "formant": 1.22, "bright": 0.25}),
    ("ひょうたんの声", "声は低いのに、のどは短い。自然な組み合わせを外し、鼻に抜いた", "sayo-15", {"semitone": -4, "formant": 1.24, "nasal": 0.7}),
    ("土鍋の声", "声は高いのに、のどは長い。こもらせ、ガラガラを薄く足した", "sayo-14", {"semitone": 4, "formant": 0.82, "bright": -0.35, "rough": 0.12}),
]
LINES = [("4", "実家じゃ、このくらいの柱を一本、折りました"), ("5", "おっかさん、柱につかまって！")]


def main():
    source, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    cards = ""
    for i, (name, note, base, values) in enumerate(VOICES, 1):
        cards += f"<section><h2>{i}. {name}</h2><p>{note}</p>"
        for number, line in LINES:
            x, rate = sf.read(source / f"{base}-{number}.wav")
            path = out / f"strong-{i}-{number}.wav"
            sf.write(path, level(render(analyse(x.astype(float), rate), rate, **values)), rate)
            cards += f'<p>「{line}」</p><audio controls src="data:audio/wav;base64,{base64.b64encode(path.read_bytes()).decode()}"></audio>'
        cards += "</section>"
    style = 'body{font-family:"Noto Sans JP","Hiragino Sans",sans-serif;background:#f6f5ef;color:#22313a;max-width:760px;margin:auto;padding:28px;line-height:1.6}section{background:#fff;border:2px solid #dedcd2;border-radius:10px;padding:16px;margin:16px 0}h1{font-size:26px}h2{font-size:19px;margin:0}p{margin:4px 0;font-size:15px}audio{width:100%;margin-bottom:8px}'
    (out / "index.html").write_text(f'<!doctype html><html lang="ja"><meta charset="utf-8"><title>強い個性の声</title><style>{style}</style><h1>強い個性の声</h1><p>要素を大きく動かした、独自の声です。</p>{cards}</html>')


if __name__ == "__main__":
    main()
