"""#279 の動画の場面と、タイトル画面の文言(code/henrobo/build_video.py と thumbnail.py が読む)。

画面は code/hekkoki/comparison/emotion/explain.py で作り、~/henrobo-video/279/slides に置く。
at(何行目の台詞から, 図) で、台詞に合わせて画面を切り替える。voiced(何行目の台詞の後, 録画) は、録画の間、次の台詞を待たせる。
場面の番号は、台本(henrobo-script.md)の見出しの番号。SOUNDS は、問いが変わる所で鳴らす切り替えの効果音(#192 でユーザーが用意したもの)。
"""
import os

GAP_SCALE = 1.5
S = os.path.expanduser("~/henrobo-video/279/slides")


def pics(no, count, first=1, clips=()):
    """first 行目から count 行目まで、1行に1枚ずつ、画面を出す。clips は、後に映像を流す台詞の行。映像も画面の番号を1つ使う"""
    out, k = [], first
    for n in range(first, count + 1):
        film = f"{S}/{no}-{k}.mp4"  # 映像があれば、次の画面に替わるまで、くり返し流す
        out.append(at(n, loop(film) if os.path.exists(film) else still(f"{S}/{no}-{k}.png")))
        k += 1
        if n in clips:
            out.append(voiced(n, f"{S}/{no}-{k}.mp4"))
            k += 1
    return out


SCENES = {
    1: pics(1, 5, clips=(2,)),
    2: [at(1, {"kind": "hero"})] + pics(2, 14, 4),
    3: pics(3, 4),
    4: pics(4, 7),
    5: pics(5, 13),
    6: pics(6, 19),
    7: pics(7, 14),
    8: pics(8, 19),
    9: pics(9, 18, clips=(4,)),
    10: pics(10, 19, clips=(3, 12)),
    11: pics(11, 15),
    12: [at(1, still(f"{S}/12-1.png")), at(2, loop(f"{S}/12-2.mp4")), at(3, {"kind": "hero"})],
}
THUMB = {
    "tag": "【動画生成AIを使わない】",
    "title": ("おならと笑いを", "3D人物に我慢させた"),
    "sub": "台詞なしで、どこまで伝わるか",
    "background": f"{S}/title.png",
    "crop": (0.0, 0.0, 1.0),
    "pasted": ((f"{S}/title-0.png", 1248, 30, 312), (f"{S}/title-1.png", 1576, 30, 312)),
}
SOUNDS = {no: [(0, "voice/シーン切り替え1.mp3", name)] for no, name in ((6, "1つ目"), (7, "2つ目"), (10, "3つ目"))}
