"""python3 cast_wide.py 出力先 anchor|lines : さよときぬの声の候補を、8人ずつ個性を付けて作る(#280)。

最初の候補(cast.py)は、声の説明が似ていて、話し方の指示も同じだったので、差が小さかった。
ここでは、声(高さ・響き・かすれ方)と演技(人柄・速さ・抑揚)を、候補ごとに変える。
1. anchor: 声の説明から、10秒ほどの見本を seed 3つで作る。同じ説明でも、seed が違うと別の声になる
2. lines: pick.json で選んだ見本を参考音声にして、台詞を作る。同じ候補の台詞が、同じ人の声にそろう
録音は使わない。できている wav は飛ばす。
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

# 見本に読ませる文。脚本の台詞をつないだもの。{0}{1} に言い方の指示が入る
ANCHOR = {
    "sayo": "{0}食べると、出るんです。……へ、です。{1}すみません。すぐ、出ていきます。しょうじの紙代、働いてお返しします。",
    "kinu": "{0}ここんとこ、朝のめしを、半分ずつ残すね。{1}そりゃあ、出しておやりよ。めしの通り道がふさがる。なんだい、あたしのほうが。",
}
# 候補に読ませる台詞。番号は計画(PLAN.md)と同じ。5 と 6 は、大きな声の時の個性を聴くために足した
LINES = {
    "sayo": [("2", "……この、一番下の。"), ("4", "実家じゃ、このくらいの柱を一本、折りました。"), ("5", "おっかさん、柱につかまって!")],
    "kinu": [("1", "おや。今のは、どのわんだい?"), ("3", "そりゃ、しんきちのだ。持ち主によく似て、腹が減る。"), ("6", "さよ!待ちな!")],
}
# 番号: 画面に出す名前、人柄、声の説明、話し方の説明、見本の指示2つ、台詞ごとの指示3つ、速さ(小さいほど速い)
CAST = {
    "sayo": {
        1: ("鈴のように高く澄んだ声", "人を疑わない、うぶな娘", "若い女性、高音。細く明るい響き、鈴のように澄んだ、透明な声質。",
            "うぶで素直。小さく弾むように話し、語尾が少し上がる。", "[innocent, shy]", "[flustered, earnest]", ("[shy, innocent]", "[innocent, matter-of-fact]", "[earnest, energetic]"), 0.95),
        2: ("低くかすれた、ぶっきらぼうな声", "口数が少なく、力の強い娘", "20代の女性、低音。暗く落ち着いた胸の響き、はっきりとかすれたハスキーな声質。",
            "ぶっきらぼうで無口。抑揚が少なく、短く言い切る。", "[blunt, low voice]", "[gruff, matter-of-fact]", ("[blunt, quiet]", "[deadpan, gruff]", "[blunt, sharp]"), 0.95),
        3: ("消え入りそうな、息まじりの声", "人の目を気にする、気弱な嫁", "若い女性、中高音。とても細く、空気を多く含んだ、息漏れのはっきりした弱い声質。",
            "気弱でおどおどしている。ささやくように小さく、語尾は消え入る。", "[timid, whispery]", "[trembling, breathy]", ("[timid, whispery]", "[whispery, hesitant]", "[breathy, trembling]"), 1.05),
        4: ("鼻にかかった、のんびりした声", "何が起きても慌てない、おおらかな嫁", "若い女性、中音。鼻にかかった丸い響き、甘く、少しこもった声質。",
            "のんびり、おっとり。言葉を長く伸ばし、眠そうにゆっくり話す。", "[sleepy, drawling]", "[drawling, languid]", ("[sleepy, drawling]", "[dreamy, drawling]", "[languid, cheerful]"), 1.2),
        5: ("太く、よく通る声", "野良仕事で鍛えた、元気な嫁", "20代の女性、中音。太く張りのある胸の響き、よく通る力強い声質。",
            "明るく元気で、隠し事ができない。声が大きく、はきはき話す。", "[energetic, hearty]", "[earnest, energetic]", ("[flustered, energetic]", "[proud, cheerful]", "[shouting, energetic]"), 0.9),
        6: ("上ずって震える、早口の声", "すぐ慌てる、心配性の嫁", "若い女性、高音。薄く張りつめた響き、わずかにかすれ、裏返りやすい声質。",
            "あわてて早口。つっかえながら、声が上ずる。抑揚が大きい。", "[flustered, rushed]", "[panicked, stammering]", ("[flustered, stammering]", "[flustered, rushed]", "[panicked, shouting]"), 0.82),
        7: ("少年のような、まっすぐな声", "負けん気の強い、さっぱりした嫁", "少年のような若い女性の声、中低音。明るく引き締まった響き、少しざらついた声質。",
            "さっぱりして負けん気が強い。歯切れよく、まっすぐ言う。", "[blunt, earnest]", "[earnest, brisk]", ("[blunt, flustered]", "[proud, brisk]", "[sharp, energetic]"), 0.88),
        8: ("深くなめらかな、真顔の声", "真顔でおかしなことを言う嫁", "大人の若い女性、低めの中音。深く暗く温かい響き、なめらかでつやのある声質。",
            "真顔で淡々と話す。落ち着き払い、おかしなことも当たり前のように言う。", "[deadpan, calm]", "[calm, matter-of-fact]", ("[deadpan, calm]", "[deadpan, matter-of-fact]", "[calm, serious]"), 1.05),
    },
    "kinu": {
        1: ("しゃがれた、肝っ玉の声", "声の大きい、肝っ玉母さん", "50代の女性、低音。太い胸の響き、ひどくしゃがれた、ざらざらした声質。",
            "豪快で荒っぽいが、情が深い。大きな声で、勢いよく話す。", "[gruff, boisterous]", "[hearty, raspy]", ("[gruff, teasing]", "[boisterous, amused]", "[shouting, raspy]"), 0.95),
        2: ("甲高い、おしゃべりな声", "近所のうわさ話が好きな姑", "50代の女性、高音。明るく鋭い、頭に抜ける響き、薄く張った甲高い声質。",
            "おしゃべりで、せわしない。早口で、抑揚が大きい。", "[high-pitched, rushed]", "[energetic, amused]", ("[high-pitched, mischievous]", "[amused, rushed]", "[high-pitched, shouting]"), 0.8),
        3: ("低くドスの利いた声", "黙っていても怖い、一家の主", "年配の女性、とても低い音域。重く暗い胸の響き、ざらついた凄みのある声質。",
            "凄みを利かせ、ゆっくり、低く話す。間を長く取る。", "[low voice, stern]", "[deadpan, gravelly]", ("[stern, low voice]", "[deadpan, gravelly]", "[commanding, sharp]"), 1.15),
        4: ("鼻にかかった、いじわるな声", "嫁をからかうのが楽しみな姑", "50代の女性、中音。強く鼻にかかった、細く粘る響き、少しざらついた声質。",
            "いじわるく、ねちねちと。語尾を長く伸ばし、含み笑いをする。", "[sarcastic, nasal]", "[smug, drawling]", ("[sly, nasal, drawling]", "[smug, sarcastic]", "[scolding, nasal]"), 1.1),
        5: ("腹の底から笑う、明るい声", "よく笑う、世話好きの姑", "50代の女性、中低音。丸く豊かで明るい、腹から出る響き、張りのある声質。",
            "陽気でよく笑う。笑いながら、弾むように話す。", "[hearty, laughing]", "[cheerful, amused]", ("[laughing, playful]", "[hearty, laughing]", "[calling out, energetic]"), 0.95),
        6: ("枯れて細い、とぼけた声", "とぼけた、年寄りじみた姑", "高齢の女性、中高音。細く乾いた響き、枯れて震えのある、きしむ声質。",
            "とぼけて、のんびり。よぼよぼと、間を空けて話す。", "[creaky, sleepy]", "[deadpan, creaky]", ("[creaky, curious]", "[wry, creaky]", "[creaky, calling out]"), 1.2),
        7: ("低くつややかな、粋な声", "若いころは町で鳴らした、粋な姑", "大人の女性、低めの音域。深くなめらかで暗い響き、つやがあり、少し息の混じる声質。",
            "粋で色気がある。余裕たっぷりに、ゆったりと流すように話す。", "[languid, wry]", "[teasing, sultry]", ("[teasing, languid]", "[wry, sultry]", "[sharp, commanding]"), 1.08),
        8: ("硬く鋭い、きびきびした声", "しつけに厳しい、働き者の姑", "50代の女性、中音。硬く引き締まった金属的な響き、澄んで鋭い声質。",
            "厳しく、きびきび。歯切れよく、短く言い切る。", "[scolding, brisk]", "[curt, sharp]", ("[sharp, brisk]", "[curt, matter-of-fact]", "[scolding, shouting]"), 0.85),
    },
}
SEEDS = (1, 2, 3)


def main():
    out, stage = Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    rt, begin = runtime(), time.time()
    if stage == "anchor":
        for who, people in CAST.items():
            for n, (name, _, voice, style, first, second, _, pace) in people.items():
                for seed in SEEDS:
                    path = out / f"anchor-{who}-{n}-{seed}.wav"
                    if not path.exists():
                        length = speak(rt, path, text=ANCHOR[who].format(first, second), voice_caption=voice, style_caption=style, seed=seed * 100 + n, duration_scale=pace)
                        print(path.name, f"{length:.1f}秒", name, flush=True)
    else:
        pick = json.loads((out / "pick.json").read_text())  # {"sayo-1": 2, ...} 選んだ見本の seed
        redo = json.loads((out / "seeds.json").read_text()) if (out / "seeds.json").exists() else {}  # 読みが崩れた台詞の seed
        for who, people in CAST.items():
            for n, (name, _, _, style, _, _, tags, pace) in people.items():
                for (number, text), tag in zip(LINES[who], tags):
                    path = out / f"{who}-{n}-{number}.wav"
                    if not path.exists():
                        anchor = out / f"anchor-{who}-{n}-{pick[f'{who}-{n}']}.wav"
                        length = speak(rt, path, text=f"{tag}{text}", ref_wav=str(anchor), style_caption=style, seed=redo.get(path.stem, 7), duration_scale=pace)
                        print(path.name, f"{length:.1f}秒", name, flush=True)
    print(f"合計 {time.time() - begin:.0f}秒")


if __name__ == "__main__":
    main()
