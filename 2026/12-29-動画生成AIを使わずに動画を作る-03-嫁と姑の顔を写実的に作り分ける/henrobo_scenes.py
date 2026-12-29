"""#277 の動画の場面と、タイトル画面の文言(code/henrobo/build_video.py と thumbnail.py が読む)。

画面は code/hekkoki/comparison/kinu/explain.py で作り、~/henrobo-video/277/slides に置く。
at(何行目の台詞から, 図) で、台詞に合わせて画面を切り替える。voiced(何行目の台詞の後, 録画) は、録画の間、次の台詞を待たせる。
場面の番号は、台本(henrobo-script.md)の見出しの番号。SOUNDS は、問いが変わる所で鳴らす切り替えの効果音(#192 でユーザーが用意したもの)。
"""
import os

GAP_SCALE = 1.5
S = os.path.expanduser("~/henrobo-video/277/slides")


def pic(line, k, no):
    return at(line, still(f"{S}/{no}-{k}.png"))


def pics(no, count, first=1, shift=0):
    """first 行目から count 行目まで、1行に1枚ずつ、no-1 からの画面を出す"""
    return [pic(n, n - first + 1 + shift, no) for n in range(first, count + 1)]


SCENES = {
    1: pics(1, 5) + [voiced(5, f"{S}/1-5.mp4"), pic(6, 6, 1), pic(7, 7, 1)],
    2: [at(1, {"kind": "hero"})] + pics(2, 11, 4),
    3: pics(3, 4),
    4: pics(4, 8),
    5: pics(5, 8),
    6: pics(6, 17),
    7: pics(7, 15),
    8: pics(8, 18),
    9: pics(9, 25),
    10: pics(10, 4) + [pic(5, 4, 10)] + [voiced(5, f"{S}/10-5.mp4")] + [pic(n, n, 10) for n in range(6, 11)],
    11: pics(11, 13),
    12: [pic(1, 1, 12), at(3, {"kind": "hero"})],
}
THUMB = {
    "tag": "【動画生成AIを使わない】",
    "title": ("3Dで嫁と姑の", "顔を作り分けた"),
    "sub": "形・肌・しわを比べた",
    "background": f"{S}/title.png",
    "crop": (0.0, 0.0, 1.0),
    "pasted": ((f"{S}/title-sayo.png", 1100, 30, 385), (f"{S}/title-e.png", 1505, 30, 385)),
}
SOUNDS = {no: [(0, "voice/シーン切り替え1.mp3", name)] for no, name in ((6, "1つ目"), (8, "2つ目"), (9, "3つ目"), (10, "1つ目の続き"))}
