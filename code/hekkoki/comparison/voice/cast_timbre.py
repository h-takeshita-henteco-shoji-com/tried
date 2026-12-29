"""python3 cast_timbre.py 出力先 anchor|lines : さよときぬの声の候補を、声質だけを変えて8人ずつ作る(#280)。

cast_wide.py は話し方も変えていた。制作者の希望は「話し方ではなく、声に特徴を付けたい」。
ここでは、言い方の指示と台詞の長さを全候補で同じにし、声の説明だけを変える。
1. anchor: 声の説明を強く効かせ、10秒ほどの見本を seed 6つで作る
2. lines: pick.json で選んだ見本を参考音声にして、台詞を作る
番号は、前の候補(1〜8)と混ざらないよう 11 から始める。録音は使わない。できている wav は飛ばす。
"""

import json
import os
import sys
import time
from pathlib import Path

HOME = Path(os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS")))
if __name__ == "__main__" and Path(sys.prefix).resolve() != (HOME / ".venv").resolve():
    os.execv(HOME / ".venv/bin/python", [str(HOME / ".venv/bin/python"), os.path.abspath(__file__)] + sys.argv[1:])

sys.path[:0] = [str(Path(__file__).resolve().parent), str(HOME)]
from cast import runtime, speak  # noqa: E402

ANCHOR = {
    "sayo": "[calm]食べると、出るんです。すみません。すぐ、出ていきます。しょうじの紙代、働いてお返しします。",
    "kinu": "[calm]ここんとこ、朝のめしを、半分ずつ残すね。そりゃあ、出しておやりよ。めしの通り道がふさがる。",
}
ANCHOR_SECONDS = {"sayo": 9.5, "kinu": 9.5}
# 台詞番号、言い方の指示、台詞、長さ(秒)。全候補で同じ
LINES = {
    "sayo": [("2", "[shy]", "……この、一番下の。", 2.3), ("4", "[matter-of-fact]", "実家じゃ、このくらいの柱を一本、折りました。", 4.2), ("5", "[earnest]", "おっかさん、柱につかまって!", 2.6)],
    "kinu": [("1", "[teasing]", "おや。今のは、どのわんだい?", 2.9), ("3", "[amused]", "そりゃ、しんきちのだ。持ち主によく似て、腹が減る。", 5.2), ("6", "[calling out]", "さよ!待ちな!", 2.0)],
}
# 番号: 画面に出す名前、声の特徴の説明、声の説明(モデルに渡す)
CAST = {
    "sayo": {
        11: ("鈴の声", "とても高く、細く、濁りがない", "A very high-pitched young woman's voice with a thin, bright, bell-like head resonance and a crystal clear texture."),
        12: ("ハスキーな声", "低めで、ずっとかすれている", "A low-pitched young woman's voice with a dark resonance and a very husky, raspy, hoarse texture."),
        13: ("息の声", "声より息の音が目立つ", "A soft young woman's voice, extremely breathy and airy, with weak, thin resonance and a lot of audible air."),
        14: ("鼻声", "鼻にかかって、丸くこもる", "A mid-pitched young woman's voice with a strongly nasal, pinched, stuffy resonance."),
        15: ("少年の声", "女の子とも男の子ともつかない", "A boyish, androgynous young voice like a teenage boy, mid pitch, with a tight, focused resonance and a slightly rough texture."),
        16: ("甘く丸い声", "高めで、ころころと丸い", "A high-pitched, sweet, round and cute feminine voice with a small, childlike resonance and a smooth texture."),
        17: ("太く低い声", "胸に響く、女性としては低い声", "A low-pitched young adult woman's alto voice, clearly feminine, with a thick, full, warm chest resonance and a smooth texture."),
        18: ("ざらついた声", "のどの奥で、きしむような音が混じる", "A young woman's voice with a strong creaky, crackly vocal fry and a rough, gritty, scratchy texture."),
    },
    "kinu": {
        11: ("ガラガラ声", "酒やけしたように、ひどくしゃがれている", "A low-pitched woman in her fifties with an extremely gravelly, raspy, hoarse, rough voice."),
        12: ("金切り声", "高く、鋭く、金属のように響く", "A high-pitched woman in her fifties with a shrill, piercing, metallic, sharp head resonance."),
        13: ("ドスの利いた声", "女性としてはかなり低く、重い", "A low-pitched older woman's voice, a heavy feminine contralto, with a thick, dark, imposing chest resonance."),
        14: ("鼻声", "強く鼻にかかり、細く粘る", "A mid-pitched woman in her fifties with an extremely nasal, pinched, twangy, reedy resonance."),
        15: ("枯れた声", "細く乾いて、年寄りらしく震える", "A very old, elderly woman's voice, thin, dry, withered and shaky, with a cracked, creaky texture."),
        16: ("つやのある声", "低めで深く、なめらか", "A low-pitched mature woman's voice with a deep, velvety, rich, dark resonance and a silky smooth texture."),
        17: ("かすれ切った声", "声がほとんど出ず、息とかすれが目立つ", "A woman in her fifties who has almost lost her voice: very hoarse, breathy, weak and whispery, with little tone."),
        18: ("丸く太い声", "体の大きな人のように、ふくよかに響く", "A large, plump woman in her fifties with a big, round, booming, full-bodied operatic resonance and a warm, clear texture."),
    },
}
SEEDS = (1, 2, 3, 4, 5, 6)


def main():
    out, stage = Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    rt, begin = runtime(), time.time()
    if stage == "anchor":
        for who, people in CAST.items():
            for n, (name, _, voice) in people.items():
                for seed in SEEDS:
                    path = out / f"anchor-{who}-{n}-{seed}.wav"
                    if not path.exists():
                        speak(rt, path, text=ANCHOR[who], voice_caption=voice, seed=seed * 100 + n, seconds=ANCHOR_SECONDS[who], cfg_scale_voice=6.0, cfg_min_t_voice=0.4)
                        print(path.name, name, flush=True)
    else:
        pick = json.loads((out / "pick.json").read_text())  # {"sayo-11": 2, ...} 選んだ見本の seed
        redo = json.loads((out / "seeds.json").read_text()) if (out / "seeds.json").exists() else {}  # 読みが崩れた台詞の seed
        for who, people in CAST.items():
            for n, (name, _, _) in people.items():
                for number, tag, text, seconds in LINES[who]:
                    path = out / f"{who}-{n}-{number}.wav"
                    if not path.exists():
                        anchor = out / f"anchor-{who}-{n}-{pick[f'{who}-{n}']}.wav"
                        speak(rt, path, text=f"{tag}{text}", ref_wav=str(anchor), seed=redo.get(path.stem, 7), seconds=seconds)
                        print(path.name, name, flush=True)
    print(f"合計 {time.time() - begin:.0f}秒")


if __name__ == "__main__":
    main()
