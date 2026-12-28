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
    10: [pic(1, "10-1"), pic(2, "10-2"), pic(4, "10-3"), pic(6, "10-4"), movie(9, "10-5"), pic(11, "10-6")],
}
THUMB = {}
SOUNDS = {no: [(0, "voice/シーン切り替え1.mp3", name)]
          for no, name in ((6, "条件1"), (10, "条件2"), (11, "条件3"), (14, "採用の判断"))}
