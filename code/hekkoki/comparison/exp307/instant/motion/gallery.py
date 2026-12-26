"""Build standalone offline comparison. Neither model nor external videos needed to play."""

from pathlib import Path
import os, json, base64, subprocess

A, T, B = [Path(os.environ[k]) for k in ("A", "T", "B")]
measure = json.loads((B / "measurements.json").read_text())["trials"]
cross = json.loads((B / "crossings.json").read_text())
titles = "歩行 着座 お辞儀 左を向く 右を向く 見上げる うなずく 握って開く 両手で器を持つ 笑顔 怒り 悲しみ 驚き まばたき 身長 胴幅 顔幅 腕の長さ 脚の長さ 恥ずかしそうに下を向く 口元を手で隠しながら笑う 姑に呼ばれて振り返る 雑巾を絞る 両手でお膳を運ぶ 驚いて尻もちをつく".split()
notes = [
    "2歩で94cm前進。接地中の足の前後のずれは最大3.3mmでした。GNM Bodyでは約1.05mmでした。",
    "座面に腰を合わせました。膝や脚の付け根に表面の重なりがあります。腕の置き方は別々に指定しました。",
    "足を床に置いたまま上体を傾けました。鼻の位置が約27cm下がりました。",
    "両目を結ぶ線で約50度回転しました。人物自身から見た左です。",
    "両目を結ぶ線で約50度回転しました。人物自身から見た右です。",
    "耳と鼻の位置から顔の傾きを測ると、約20度上がりました。",
    "顔を約30度下げて戻しました。",
    "左手の指先が約60〜102mm動きました。握り込むと指同士が重なります。",
    "器を85mm持ち上げました。持ち上げ中の手と器の隙間は約1.1〜1.3mmです。重さは再現していません。",
    "口角付近が約9.7mm上がりました。",
    "眉付近が約5.8mm下がりました。",
    "口角付近が約2.5mm下がりました。",
    "下唇付近が約30mm下がりました。歯や口の内側の色は簡略化しています。",
    "上まぶた付近が約8mm下がりました。ゆっくり再生しています。",
    "全体を1.1倍に拡大し、150cmから165cmに変更しました。",
    "胴幅を291mmから320mmへ10%広げました。腕の付け根を確認してください。",
    "頬幅を123mmから132mmへ8%広げました。身長も約4.4mm増えました。",
    "肩から肘を経て手首までの長さを443mmから478mmへ8%伸ばしました。",
    "脚の長さを697mmから753mmへ8%伸ばしました。身長も約59mm増えました。",
    "顔を伏せて体を丸めます。鼻の高さが最大約9.7cm下がりました。",
    "左手を口元に寄せ、笑顔を重ねます。画面上の手と口の距離を確認しました。",
    "呼び声を想定して首と胴を回します。顔は最大約108度回りました。音声はありません。",
    "手首を逆方向に回し、布の縞を連動させました。握力や水は再現していません。",
    "お膳を水平に保って94cm前進。手と底の隙間は約1.4〜1.5mmです。食器は固定しています。",
    "驚いてのけぞり、腰を床の高さに合わせました。重力による落下は計算していません。",
]
marks = json.loads((T / "marks.json").read_text())
data = []


def movie(path, n):
    if not path.is_file() and path.parent.name in ("five", "acting"):
        import re

        payloads = re.findall(
            r"data:video/mp4;base64,[A-Za-z0-9+/=]+",
            (path.parent / "index.html").read_text(),
        )
        start, end = (0, 19) if path.parent.name == "five" else (19, 25)
        assert len(payloads) == end - start
        return payloads[list(measure)[start:end].index(path.stem)]
    frames = int(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=nb_frames",
                "-of",
                "csv=p=0",
                str(path),
            ]
        )
    )
    assert n == frames, (path, n, frames)
    return "data:video/mp4;base64," + base64.b64encode(path.read_bytes()).decode()


for i, (k, r) in enumerate(measure.items()):
    n = len(r["seq"])
    base = A / "gnm" / ("five" if i < 19 else "acting")
    data.append(
        dict(
            marks=marks.get(k),
            title=titles[i],
            note=notes[i],
            face=r["mhr_face"],
            peak=r["seq"].index(r["peak"]),
            frames=n,
            overlap=any(
                q["added"] for key, q in cross.items() if key.startswith(k + "_")
            ),
            videos=[movie(d / (k + ".mp4"), n) for d in (base, T)],
        )
    )
assert len(data) == 25
(B / "index.html").write_text(
    Path("template.html")
    .read_text()
    .replace("/*CLIPS*/", json.dumps(data, ensure_ascii=False))
)
