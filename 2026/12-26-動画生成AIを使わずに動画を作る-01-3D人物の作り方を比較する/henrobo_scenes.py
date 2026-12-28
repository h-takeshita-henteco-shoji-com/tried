"""#276 の動画の場面と、タイトル画面の文言(code/henrobo/build_video.py と thumbnail.py が読む)。

画面は code/hekkoki/comparison/video_slides.py で作り、~/henrobo-video/276/slides に置く。
at(何行目の台詞から, 図や録画) で、台詞に合わせて画面を切り替える。場面の番号は、台本(henrobo-script.md)の見出しの番号。
SOUNDS は、条件が変わる所で鳴らす切り替えの効果音(#192 でユーザーが用意したもの)。
"""
import os
import subprocess

GAP_SCALE = 1.5
S = os.path.expanduser("~/henrobo-video/276/slides")


def pic(line, name):
    return at(line, still(f"{S}/{name}.png"))


def movie(line, name, whole=False):
    """whole は、録画を等速で最後まで流し、その間は次の台詞を待たせる"""
    path = f"{S}/{name}.mp4"
    if whole:
        return at(line, play(path))
    seconds = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                   capture_output=True, text=True, check=True).stdout)
    return at(line, clip(path, 0, seconds))


SCENES = {
    1: [movie(1, "1-1", True), movie(5, "1-2")],
    2: [at(1, {"kind": "hero"}), movie(4, "2-1"), pic(5, "2-2"), movie(7, "2-3"), pic(8, "2-4"), pic(10, "2-5")],
    3: [pic(1, "3-1"), pic(3, "3-2"), pic(4, "3-3")],
    4: [pic(1, "4-1"), pic(3, "4-2"), pic(4, "4-3"), pic(5, "4-4"), pic(6, "4-5"), pic(9, "4-6"), pic(10, "4-7"), pic(11, "4-8"),
        pic(12, "4-9"), pic(13, "4-10"), pic(14, "4-11"), pic(15, "4-12"), pic(16, "4-13"), pic(17, "4-14")],
    5: [pic(1, "5-1"), pic(4, "5-7"), pic(7, "5-2"), pic(8, "5-3"), pic(10, "5-4"), pic(11, "5-5"), pic(13, "5-6")],
    6: [pic(1, "6-1"), pic(2, "6-2"), pic(4, "6-3"), pic(5, "6-4"), pic(7, "6-5"), pic(8, "6-6"), pic(11, "6-7"), pic(12, "6-8"),
        pic(13, "6-9"), pic(16, "6-10"), pic(17, "6-11"), pic(19, "6-12")],
    7: [pic(1, "7-1"), pic(3, "7-2"), pic(6, "7-3"), pic(7, "7-2"), pic(8, "7-4"), pic(11, "7-5"), pic(12, "7-6"), pic(14, "7-7")],
    8: [pic(1, "8-1"), pic(3, "8-2"), pic(6, "8-3"), pic(9, "8-4")],
    9: [pic(1, "9-1"), pic(3, "9-2"), pic(4, "9-3"), pic(7, "9-4"), pic(9, "9-5"), pic(10, "9-6")],
    10: [pic(1, "10-1"), pic(2, "10-2"), pic(4, "10-3"), pic(6, "10-4"), movie(9, "10-5"), pic(12, "10-6")],
    11: [pic(1, "11-1"), pic(2, "11-2"), pic(3, "11-3"), movie(4, "11-4"), movie(7, "11-5")],
    12: [movie(1, "12-1"), movie(3, "12-2"), movie(6, "12-3"), pic(9, "12-4"), pic(12, "12-5")],
    13: [pic(1, "13-1"), pic(3, "13-2"), movie(5, "13-3"), pic(7, "13-4"), pic(9, "13-5"), pic(11, "13-6"), pic(13, "13-7"),
         pic(14, "13-8"), pic(15, "13-9")],
    14: [pic(1, "14-1"), pic(3, "14-2"), pic(5, "14-3"), pic(6, "14-4"), pic(7, "14-5"), pic(9, "14-6"), pic(11, "14-7")],
    15: [pic(1, "15-1"), pic(3, "15-2"), pic(5, "15-3"), pic(7, "15-4"), pic(9, "15-5")],
    16: [pic(1, "16-1"), pic(2, "16-2"), pic(4, "16-3"), pic(6, "16-4"), pic(9, "16-5"), pic(13, "16-6")],
    17: [movie(1, "17-1"), pic(3, "17-2")],
}
THUMB = {
    "tag": "【動画生成AIを使わない】",
    "title": ("3D人物の", "作り方を比べた"),
    "sub": "7つの方法・10の検証",
    "background": f"{S}/title.png",
    "crop": (0.0, 0.0, 1.0),
}
SOUNDS = {no: [(0, "voice/シーン切り替え1.mp3", name)]
          for no, name in ((6, "条件1"), (10, "条件2"), (11, "条件3"), (14, "採用の判断"))}
