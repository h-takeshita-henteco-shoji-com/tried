"""#280 の動画の場面と、タイトル画面の文言(code/henrobo/build_video.py と thumbnail.py が読む)。

画面は code/hekkoki/comparison/lips/explainer_slides.py で作り、~/henrobo-video/280/slides に置く。
at(何行目の台詞から, 図や録画) で、台詞に合わせて画面を切り替える。voiced(何行目の台詞の後, 録画, 字幕) は、録画を音ごと流す。
場面の番号は、台本(henrobo-script.md)の見出しの番号。SOUNDS は、問いが変わる所で鳴らす切り替えの効果音(#192 でユーザーが用意したもの)。
"""
import os
import subprocess

GAP_SCALE = 1.5
S = os.path.expanduser("~/henrobo-video/280/slides")
CRY = "さよ「おっかさん、柱につかまって！」"
LOW = "さよ「……この、一番下の」"


def pic(line, name):
    return at(line, still(f"{S}/{name}.png"))


def movie(line, name):
    path = f"{S}/{name}.mp4"
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                   capture_output=True, text=True, check=True).stdout)
    return at(line, clip(path, 0, seconds))


def say(line, name, *captions):
    return voiced(line, f"{S}/{name}.mp4", captions)


def pics(no, *lines):
    """lines の k 番目の行から、no-k の画面を出す"""
    return [pic(n, f"{no}-{k}") for k, n in enumerate(lines, 1)]


TALK = [(0.75, 1.7, "(ぐう、と腹が鳴る)"), (2.0, 4.15, "姑のきぬ「おや。今のは、どの椀だい」"), (5.0, 6.8, LOW),
        (7.0, 12.0, "姑のきぬ「そりゃ新吉のだ。持ち主によく似て、腹が減る」")]
SAYO = (0.0, 4.3, "さよの見本「あの……すみません。えっと……」")
KINU = (0.0, 3.6, "きぬの見本「さっきスーパーに行ったら、お隣の奥さんにばったり会って」")
SCENES = {
    1: [pic(1, "1-1"), say(3, "1-2", *TALK), pic(4, "1-3"), pic(5, "1-4")],
    2: [at(1, {"kind": "hero"}), movie(4, "2-1"), movie(5, "2-3"), pic(6, "2-6"), pic(7, "2-2"), pic(8, "2-4"), pic(9, "2-5"),
        pic(10, "2-7"), pic(11, "2-8"), pic(12, "2-9")],
    3: [pic(1, "3-1"), pic(3, "3-2"), pic(4, "3-3"), pic(5, "3-4"), pic(6, "3-5"), movie(7, "3-6"), pic(9, "3-7")],
    4: pics(4, 1, 3, 5, 7),
    5: pics(5, 1, 3, 5, 6, 7),
    6: [pic(1, "6-1"), pic(2, "6-2"), pic(3, "6-3"), pic(5, "6-4"), pic(6, "6-5"), pic(7, "6-6"), pic(8, "6-7"),
        say(9, "6-8", SAYO), say(10, "6-9", KINU), pic(11, "6-10"), say(12, "6-11", (0.0, 2.6, CRY)), pic(14, "6-12"), pic(16, "6-13"),
        say(16, "6-14", (0.0, 2.2, CRY)), pic(17, "6-17"), pic(18, "6-15"), say(18, "6-16", (0.0, 2.1, CRY)), pic(19, "6-18"), pic(20, "6-19")],
    7: pics(7, 1, 3, 4, 5, 6, 8, 10, 11, 13, 15, 16),
    8: [pic(1, "8-1"), say(1, "8-2", (0.3, 2.2, LOW)), say(2, "8-3", (0.3, 2.2, LOW))]
       + [pic(n, f"8-{k}") for k, n in enumerate((3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20, 21), 4)],
    9: [pic(1, "9-1"), pic(3, "9-2"), pic(4, "9-3"), pic(5, "9-4"), pic(6, "9-5"), pic(7, "9-6"), pic(8, "9-7"),
        say(10, "9-8", (0.3, 2.45, CRY)), say(11, "9-9", (0.3, 2.45, CRY)), pic(12, "9-10"), pic(13, "9-11"), pic(14, "9-12")],
    10: [pic(1, "10-1"), pic(2, "10-2"), say(3, "10-3", (0.3, 2.45, CRY)), say(5, "10-4", (0.3, 2.45, CRY)), pic(7, "10-5"), pic(8, "10-6"),
         pic(9, "10-7"), pic(10, "10-8"), pic(11, "10-9"), pic(12, "10-10"), pic(13, "10-11"), pic(14, "10-12"),
         say(14, "10-13", (0.3, 2.45, CRY)), pic(16, "10-14")],
    11: [pic(1, "11-1"), pic(2, "11-2"), pic(3, "11-3"), pic(4, "11-4"), pic(6, "11-5"), pic(7, "11-6"),
         say(7, "11-7", (0.2, 2.36, TALK[1][2]), (3.2, 5.0, LOW)), pic(8, "11-8"), pic(9, "11-9"), pic(10, "11-10"), pic(11, "11-11"), pic(12, "11-12")],
    12: [pic(1, "12-1"), pic(2, "12-2"), pic(4, "12-3"), pic(6, "12-4"), pic(8, "12-5"), pic(10, "12-6"), pic(12, "12-7"), pic(13, "12-8"), pic(14, "12-9")],
    13: [pic(1, "13-1"), at(3, {"kind": "hero"})],
}
THUMB = {
    "tag": "【動画生成AIを使わない】",
    "title": ("3Dの人物の口を", "声に合わせた"),
    "sub": "日本語の声・口の形・表情",
    "background": f"{S}/title.png",
    "crop": (0.0, 0.0, 1.0),
}
SOUNDS = {no: [(0, "voice/シーン切り替え1.mp3", name)] for no, name in ((6, "1つ目"), (7, "2つ目"), (10, "3つ目"))}
