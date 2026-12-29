"""第2回(#280)の解説動画に使う画面を作る。

使い方:
    python3 explainer_slides.py ~/Library/Caches/tried/275-ai-21 <第2回のassets> ~/henrobo-video/280/slides [場面の番号 …]

1500×926 の画像と、音の入った映像を書き出す。どの場面で使うかは、第2回のフォルダの henrobo_scenes.py に書く。
図の部品と色は、第1回の video_slides.py と同じものを使う。口合わせの結果は ~/Library/Caches/tried/280 から読む。Pillow を使う。
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import video_slides as vs  # noqa: E402  引数の C、A、OUT は video_slides と同じ
from note_figures import HIT, INK, LINE, SUB, font, load, text  # noqa: E402
from video_slides import C, H, OUT, W, frame, page, put, rows, save  # noqa: E402

O = Path("~/Library/Caches/tried/280").expanduser()
V = C / "voice"
GRAY = "#6d7f8b"
LOUDER = 4  # 会話の場面と見本の声を、へんロボの声の大きさに近づける(dB)。比べるための声には使わない
QUESTIONS = ["人物に合う声を、AIで作れるか", "口の動きを、声に合わせられるか", "必死なセリフが、必死に見えるか"]
CRY = "「おっかさん、柱につかまって！」"
FACE = (190, 130, 620, 700)
MOUTH = (270, 395, 530, 645)
SIDE = (195, 405, 445, 605)  # talk/faces の斜めの顔の口元
KANA = [("こ", 0.03, 0.18), ("の", 0.18, 0.47), ("い", 0.86, 0.95), ("ち", 0.95, 1.09), ("ば", 1.09, 1.19), ("ん", 1.19, 1.28), ("し", 1.28, 1.38),
        ("た", 1.38, 1.50), ("の", 1.50, 1.67)]


# ---- 部品 ----

def sounded(name, im, sound, src=None, box=None, start=0.0, end=None, tail=0.4, gain=0):
    """説明の画面に、映像 src(なくてもよい)と音 sound を重ねて、音の入った映像にする。gain は音を上げる量(dB)"""
    png = OUT / f"{name}-back.png"
    im.save(png)
    cut = ["-ss", str(start)] + (["-to", str(end)] if end else [])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(sound)],
                               capture_output=True, text=True, check=True).stdout)
    dur = (end or dur) - start + tail
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "24", "-i", str(png)] + cut + ["-i", str(sound)]
    flt = "[0:v]format=yuv420p[o]"
    if src:
        x, y, w, h = box
        cmd += (cut if str(src).endswith(".mp4") else ["-framerate", "24"]) + ["-i", str(src)]
        flt = f"[2:v]scale={w}:{h},tpad=stop_mode=clone:stop_duration={tail + 1}[v];[0:v][v]overlay={x}:{y},format=yuv420p[o]"
    subprocess.run(cmd + ["-filter_complex", flt + f";[1:a]volume={gain}dB,alimiter=limit=0.95:level=false,apad[a]", "-map", "[o]", "-map", "[a]", "-t", f"{dur:.3f}", "-r", "24", "-c:v", "libx264",
                          "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(OUT / f"{name}.mp4")], check=True)
    print(name)


def questions(on=None, answers=None, head="今日の3つの問い"):
    im, d = page(head)
    for i, q in enumerate(QUESTIONS):
        y, hit = 130 + i * 260, on == i
        d.rounded_rectangle((90, y, W - 90, y + 226), 18, fill=HIT if hit else "white", outline=HIT if hit else LINE, width=3)
        a = answers and i <= (on if on is not None else 3) and answers[i]
        yy = y + (74 if a else 112)
        text(d, (130, yy), f"{i + 1}つ目", 44, 700, "white" if hit else SUB, "lm")
        text(d, (310, yy), q, 54, 700 if hit else 500, "white" if hit else INK, "lm")
        if a:
            text(d, (310, y + 158), "→ " + a, 42, 700, "white" if hit else HIT, "lm")
    return im


def result(i, answer, name):
    im, d = page(f"{i + 1}つ目の結果", 2)
    text(d, (W / 2, 330), QUESTIONS[i], 56, 500, SUB)
    text(d, (W / 2, 500), answer, 72, 700, HIT)
    save(im, name)


def lines(head, items, name, tab=None, on=None, size=50, y=210, step=190):
    im, d = page(head, tab)
    rows(d, items, y, step, size, on)
    save(im, name)


def flow(head, items, name, tab=None, hit=None):
    """左から右への手順"""
    im, d = page(head, tab)
    n = len(items)
    w = (W - 120 - (n - 1) * 70) // n
    for i, (t, s) in enumerate(items):
        x = 60 + i * (w + 70)
        d.rounded_rectangle((x, 280, x + w, 640), 20, fill=HIT if i == hit else "white", outline=HIT if i == hit else LINE, width=3)
        c = "white" if i == hit else INK
        text(d, (x + w / 2, 400), t, 48, 700, c)
        text(d, (x + w / 2, 530), s, 34, 400, c if i == hit else SUB)
        if i:
            text(d, (x - 35, 460), "→", 54, 700, SUB)
    save(im, name)


def cells(d, im, items, y=130, h=640, box=FACE):
    """顔や口の絵を横に並べ、下に名前を付ける。(絵のファイル, 名前, 小さな文, 強調)"""
    n = len(items)
    w = min((W - 60 - (n - 1) * 24) // n, round(h * (box[2] - box[0]) / (box[3] - box[1])))
    left = (W - n * w - (n - 1) * 24) // 2
    out = []
    for i, (p, t, s, on) in enumerate(items):
        x = left + i * (w + 24)
        im.paste(load(p, box, (w, h)), (x, y))
        text(d, (x + w / 2, y + h + 42), t, 38, 700, HIT if on else INK)
        text(d, (x + w / 2, y + h + 92), s, 28, 400, SUB)
        out.append((x, y, w, h))
    return out


def face_clip(name, head, label, src, tab=2, note="", color=HIT):
    """顔の映像を左に、方法の名前を右に置く"""
    im, d = page(head, tab)
    text(d, (1190, 420), label, 56, 700, color)
    if note:
        text(d, (1190, 600), note, 34, 400, SUB)
    sounded(name, im, src, src, (60, 104, 806, 806))


def wave_clip(name, head, label, note, sound, tab=2, start=0.0, end=None, gain=0):
    """声だけを流す画面。音の波を描く"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start)] + (["-to", str(end)] if end else []) + ["-i", str(sound), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = memoryview(raw).cast("h")
    im, d = page(head, tab)
    text(d, (W / 2, 220), label, 68, 700, HIT)
    text(d, (W / 2, 330), note, 40, 400, SUB)
    n = 150
    k = len(x) // n
    for i in range(n):
        a = max(abs(v) for v in x[i * k:(i + 1) * k]) / 32768 * 230 + 3
        q = 150 + i * 8
        d.rounded_rectangle((q, 610 - a, q + 5, 610 + a), 2, fill=INK)
    sounded(name, im, sound, start=start, end=end, gain=gain)


# ---- 場面 ----

def talk(name, first=0, last=350):
    """会話の場面。字幕は build_video.py が入れるので、ここでは入れない"""
    back = Image.new("RGB", (W, H), INK)
    cut = OUT / f"{name}-src.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "24", "-start_number", str(first), "-i", str(O / "scene/png/bust%03d.png"),
                    "-frames:v", str(last - first), "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", str(cut)], check=True)
    snd = OUT / f"{name}-src.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(first / 24), "-t", str((last - first) / 24), "-i", str(O / "scene/page/talk-room.mp4"),
                    "-vn", str(snd)], check=True)
    sounded(name, back, snd, OUT / f"{name}-src.mp4", (0, 41, W, 844), tail=0.0, gain=LOUDER)


def bust(i):
    im = Image.new("RGB", (W, H), INK)
    im.paste(load(O / f"scene/png/bust{i:03d}.png").resize((W, 844), Image.LANCZOS), (0, 41))
    return im


def scene1():
    save(bust(0), "1-1")
    talk("1-2")
    save(bust(349), "1-3")
    lines("今日の映像の作り方", ["声　AIで作った(実在の人の声ではない)", "映像　Blenderで描いた(動画生成AIは使わない)"], "1-4", size=48, y=290)


def scene2():
    old = vs.page
    vs.page = lambda head="", tab=None: old(head.replace("前回", "以前"), tab)
    vs.scene2()  # 2-1、2-2、2-3、2-4、2-5
    vs.page = old
    lines("以前　動画生成AIで作った歴史ドラマ", ["動画を作り直す", "口を声に合わせる、別のAIで直す"], "2-6", y=290, size=56)
    for name, on in (("2-7", None), ("2-8", 1)):
        im, d = page("3Dの人物は、口の開き方を数値で持っている")
        b = cells(d, im, [(O / "v2/m18/png/face171.png", "0mm", "唇のすき間", False), (O / "v1/phone/png/face218.png", "10.7mm", "唇のすき間", on == 1),
                          (O / "v2/m18/png/face218.png", "18mm", "唇のすき間", on == 1)], 160, 560, (190, 170, 630, 700))
        if on:
            text(d, ((b[1][0] + b[2][0] + b[2][2]) / 2, 122), "数値を変えると、口だけが変わる", 36, 700, HIT)
        save(im, name)
    lines("口を直すとき", ["手元のパソコンで計算し、描き直す", "fal.aiの利用料は増えない"], "2-9", y=290, on=1)


def series(on):
    im = vs.series(False)
    if on:
        d = ImageDraw.Draw(im)
        x, y = 755, 104 + 106 + 60  # 「演技をさせる」の2行目(5番)
        d.rounded_rectangle((x + 16, y - 28, x + 694, y + 28), 10, fill=HIT)
        text(d, (x + 58, y), "5", 30, 700, "white")
        text(d, (x + 100, y), "日本語の声に口を合わせる", 31, 700, "white", "lm")
        text(d, (x + 676, y), "今日", 28, 700, "white", "rm")
    return im


def scene3():
    im, d = page()
    text(d, (W / 2, 330), "昔話「へっこき嫁さ」", 84, 700)
    text(d, (W / 2, 490), "へっこき ＝ おならをすること", 50, 500, SUB)
    save(im, "3-1")
    im, d = page("主人公")
    put(im, load(C / "score/base/stand-angle.png", (170, 0, 805, 1150)), 400, 110, 480, 780)
    text(d, (1030, 400), "さよ", 100, 700, HIT)
    text(d, (1030, 540), "おならの力が\nとても強い嫁", 52, 500)
    save(im, "3-2")
    save(series(False), "3-3")
    save(series(True), "3-4")
    im, d = page("第1回で作ったもの")
    put(im, load(C / "score/base/stand-angle.png", (170, 0, 805, 1150)), 400, 110, 480, 780)
    for i, t in enumerate(("体", "顔", "着物")):
        d.rounded_rectangle((820, 210 + i * 190, 1330, 360 + i * 190), 18, fill="white", outline=LINE, width=3)
        text(d, (1075, 284 + i * 190), t, 60, 700)
    save(im, "3-5")

    def silent():
        for f in vs.talk_frames(96, 260):
            d = ImageDraw.Draw(f)
            d.rounded_rectangle((30, 110, 420, 176), 12, fill=HIT)
            text(d, (225, 142), "第1回　声はない", 36, 700, "white")
            yield f
    vs.frames_movie(silent(), "3-6")
    im = bust(130)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((330, 700, 1170, 820), 20, fill=HIT)
    text(d, (750, 758), "今日は、この場面に声を付ける", 50, 700, "white")
    save(im, "3-7")


def scene4():
    flow("さよが話す場面を作る順番", [("声", "AIで作る"), ("口", "声に合わせる"), ("表情", "眉や目を動かす")], "4-1")
    for i in range(3):
        save(questions(i), f"4-{i + 2}")


SHAPES = [("あ", "a"), ("い", "i"), ("う", "u"), ("え", "e"), ("お", "o"), ("閉じる", "rest")]


def shapes(head, tab=None, on=()):
    im, d = page(head, tab)
    for i, (t, f) in enumerate(SHAPES):
        x, y = 110 + (i % 3) * 440, 110 + (i // 3) * 405
        im.paste(load(C / f"talk/faces/{f}.png", SIDE, (400, 320)), (x, y))
        text(d, (x + 200, y + 356), t, 42, 700, HIT if t in on else INK)
        if t in on:
            frame(d, (x, y, 400, 320))
    return im


STEPS = [("1", "声を作る", "声と話し方を文章で指定した"), ("2", "口の動かし方を比べる", "「ば」で唇が閉じるのは、発音の方法"), ("3", "叫ぶ口の大きさを決める", "唇のすき間を、最大18mmまで広げた"),
         ("4", "表情を付ける", "眉、目元、口元に力を入れた"), ("5", "会話の場面に入れる", "口と声のずれは、最大0.05秒")]


def steps(results):
    im, d = page("5つの検証" + ("と、その結果" if results else ""))
    for i, (n, t, r) in enumerate(STEPS):
        y = 110 + i * 158
        d.rounded_rectangle((60, y, W - 60, y + 138), 14, fill="white", outline=LINE, width=2)
        text(d, (120, y + 68), n, 50, 700, HIT)
        text(d, (180, y + 68), t, 42, 700, anchor="lm")
        if results:
            text(d, (690, y + 68), r, 38, 400, INK, "lm")
    return im


def scene5():
    save(shapes("結論　口の形を、音ごとに切り替える", on=("閉じる",)), "5-1")
    im, d = page("結論　必死なセリフでは、表情にも力を入れる")
    cells(d, im, [(O / "v2/m18/png/face218.png", "口が声に合うだけ", "表情は動かしていない", False), (O / "v5/B/png/face244.png", "表情にも力を入れた", "眉、目元、口元", True)], 130, 660)
    save(im, "5-2")
    save(steps(False), "5-3")
    lines("分担", ["時刻や寸法の測定とプログラム　Claude Code", "声と見た目の判断　私"], "5-4", y=290, size=48)
    lines("分担", ["時刻や寸法の測定とプログラム　Claude Code", "声と見た目の判断　私"], "5-5", y=290, size=48, on=1)


VOICES = ["さよ　20代半ば。やわらかく細い声", "姑のきぬ　70代。かすれた声"]


def scene6():
    save(questions(0), "6-1")
    lines("検証1　声を作る", ["さよの声", "姑のきぬの声"], "6-2", 0, y=290, size=60)
    flow("検証1　声を作る", [("文章", "声の特徴を書く"), ("Qwen3-TTS", "音声合成AI"), ("声", "その特徴の声")], "6-3", 1, 2)
    lines("検証1　声を作る", VOICES, "6-4", 1, 0, y=290)
    lines("検証1　声を作る", VOICES, "6-5", 1, 1, y=290)
    lines("検証1　声を作る", ["さよ　4本作って、1本を選んだ", "きぬ　36本作って、1本を選んだ"], "6-6", 1, y=290)
    im, d = page("検証1　声を作る", 2)
    text(d, (W / 2, 400), "選んだ2人の声", 80, 700, HIT)
    text(d, (W / 2, 530), "昔話とは別の文を読んだ、見本の声", 42, 500, SUB)
    save(im, "6-7")
    wave_clip("6-8", "検証1　声を作る", "さよの声", "20代半ば。やわらかく細い声", V / "adopted/sayo.wav", end=CUT["sayo"], gain=LOUDER)
    wave_clip("6-9", "検証1　声を作る", "きぬの声", "70代。かすれた声", V / "adopted/kinu.wav", end=CUT["kinu"], gain=LOUDER)
    im, d = page("検証1　声を作る", 1)
    text(d, (W / 2, 390), CRY, 66, 700)
    text(d, (W / 2, 530), "おならで飛ばされないように、必死に頼む", 44, 500, SUB)
    save(im, "6-10")
    wave_clip("6-11", "検証1　声を作る", "最初に作った声", "Qwen3-TTS", V / "adopted-lines/sayo-5.wav")
    flow("検証1　声を作る", [("声の見本\n＋話し方の指示", "\n選んだ、さよの声"), ("Irodori-TTS", "別の音声合成AI"), ("セリフ", "指示した話し方")], "6-12", 1, 2)
    lines("検証1　声を作る", ["話し方の指示1　「叫ぶ」", "話し方の指示2　「必死に頼む」"], "6-13", 1, 0, y=290, size=56)
    wave_clip("6-14", "検証1　声を作る", "「叫ぶ」と指示した声", "Irodori-TTS", V / "shout/sayo-B-1.wav")
    lines("検証1　声を作る", ["話し方の指示1　「叫ぶ」", "話し方の指示2　「必死に頼む」"], "6-15", 1, 1, y=290, size=56)
    wave_clip("6-16", "検証1　声を作る", "「必死に頼む」と指示した声", "Irodori-TTS", V / "adopted-takes/sayo-5.wav")
    for name, k in (("6-17", 1), ("6-18", 2)):
        im, d = page("検証1　声を作る", 2)
        text(d, (W / 2, 140), "声の高さ", 44, 700, SUB)
        for i, (t, hz, s) in enumerate((("選んだ声", 253, "見本"), ("「叫ぶ」", 495, "さよに聞こえない"), ("「必死に頼む」", 377, "さよの声のまま"))):
            if i > k:
                continue
            x, h, c = 230 + i * 400, hz, HIT if i == k else GRAY
            d.rectangle((x, 740 - h, x + 240, 740), fill=c)
            text(d, (x + 120, 740 - h - 38), f"{hz}Hz", 44, 700, c)
            text(d, (x + 120, 786), t, 40, 700)
            text(d, (x + 120, 842), s, 32, 400, SUB)
        d.line((150, 740, W - 150, 740), fill=INK, width=3)
        save(im, name)
    result(0, "人物に合う声を作れた", "6-19")


LINES3 = ["「この、一番下の」", "「実家じゃ、このくらいの柱を一本、折りました」", CRY]
HEAD2 = "検証2　口の動かし方を比べる"


def methods(on):
    im, d = page(HEAD2, 1)
    for i, (t, s, c) in enumerate((("音量に合わせる方法", "声が大きいほど\n口を大きく開ける", GRAY), ("発音に合わせる方法", "音ごとに\n口の形を切り替える", HIT))):
        x, hit = 60 + i * 700, on == i
        d.rounded_rectangle((x, 120, x + 680, 880), 20, fill="white", outline=c if hit or on is None else LINE, width=8 if hit else 3)
        dim = on is not None and not hit
        text(d, (x + 340, 190), t, 50, 700, "#b9bfbe" if dim else c)
        text(d, (x + 340, 806), s, 40, 500, "#b9bfbe" if dim else INK)
        if dim:
            continue
        if i == 0:
            for j, (f, h) in enumerate((("rest", 40), ("b35", 110), ("a", 200))):
                pic = O / "v1/volume/png" / f"face{(0, 66 + 14, 64 + 20)[j]:03d}.png"
                im.paste(load(pic, MOUTH, (200, 190)), (x + 24 + j * 216, 270))
                d.rounded_rectangle((x + 100 + j * 216, 700 - h, x + 148 + j * 216, 700), 6, fill=GRAY)
            text(d, (x + 340, 722), "音量  小 → 大", 28, 400, SUB)
        else:
            for j, (k, f) in enumerate(SHAPES):
                a, b = x + 24 + (j % 3) * 216, 262 + (j // 3) * 236
                im.paste(load(C / f"talk/faces/{f}.png", SIDE, (200, 176)), (a, b))
                text(d, (a + 100, b + 202), k, 32, 700)
    return im


def timeline(head, tab, name, close=False):
    """「この、一番下の」の音の波と、音ごとの区切り"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(V / "adopted-takes/sayo-2.wav"), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = memoryview(raw).cast("h")
    top = max(abs(v) for v in x)
    im, d = page(head, tab)
    X = lambda t: 80 + t / 1.75 * (W - 160)
    text(d, (W / 2, 150), "「この、一番下の」", 48, 700)
    for i, (k, a, b) in enumerate(KANA):
        hot = close and k == "ば"
        d.rectangle((X(a), 330, X(b), 680), fill="#f3d9d2" if hot else ("#ecebe5" if i % 2 else "#e1e0d8"))
        text(d, ((X(a) + X(b)) / 2, 285), k, 50, 700, HIT)
    for i in range(400):
        t = i / 400 * 1.75
        s = x[int(t * 8000):int((t + 1.75 / 400) * 8000)]
        a = max((abs(v) for v in s), default=0) / top * 160 + 1
        d.line((X(t), 505 - a, X(t), 505 + a), fill=INK, width=2)
    for t in (0, 0.5, 1.0, 1.5):
        d.line((X(t), 680, X(t), 700), fill=SUB, width=3)
        text(d, (X(t), 728), f"{t}秒", 30, 400, SUB)
    text(d, (W / 2, 826), "MFAで求めた、音ごとの始まりと終わり", 42, 700, HIT)
    save(im, name)


def scene7():
    save(questions(1), "7-1")
    im, d = page(HEAD2, 0)
    text(d, (W / 2, 370), "声の大きさに合わせるだけで足りるか", 64, 700, HIT)
    text(d, (W / 2, 520), "それとも、音ごとに口の形を変える必要があるか", 46, 500, SUB)
    save(im, "7-2")
    lines(HEAD2, LINES3, "7-3", 1, size=46)
    for i, on in enumerate((None, 0, 1)):
        save(methods(on), f"7-{4 + i}")
    timeline(HEAD2, 1, "7-7")
    flow(HEAD2, [("文章＋音声", "セリフと、その声"), ("MFA", "無料のソフト"), ("時刻", "音ごとの\n始まりと終わり")], "7-8", 1, 2)
    for name, on in (("7-9", None), ("7-10", 0), ("7-11", 1)):
        im, d = page(HEAD2, 1)
        text(d, (W / 2, 160), "JALI　アニメーションの口の動きの研究", 48, 700)
        rows(d, ["口は、音より少し先に動き始める", "「ま」「ば」「ぱ」などでは、唇を必ず閉じる"], 270, 170, 48, on)
        if on == 1:
            im.paste(load(C / "talk/faces/rest.png", SIDE, (360, 288)), (570, 616))
        elif on == 0:
            d.rounded_rectangle((330, 680, 1100, 730), 8, fill=HIT)
            d.rounded_rectangle((450, 770, 1000, 820), 8, fill=GRAY)
            text(d, (300, 704), "口", 40, 700, HIT, "rm")
            text(d, (300, 794), "音", 40, 700, GRAY, "rm")
        save(im, name)


CRITERIA = [("「ば」や「ま」で、唇が閉じる", "4か所中 0か所", "4か所中 4か所"), ("口と声のずれが、0.1秒以内", "最大 0.09秒", "最大 0.101秒"), ("声も息の音もない間、口が閉じている", "閉じている", "閉じている")]


def criteria(on, shown, half=False):
    """3つの基準と結果。shown 行目まで結果を出す。half なら、最後の行は音量だけ"""
    im, d = page(HEAD2, 2)
    text(d, (890, 150), "音量に\n合わせる", 36, 700, GRAY)
    text(d, (1240, 150), "発音に\n合わせる", 36, 700, HIT)
    for i, (t, a, b) in enumerate(CRITERIA):
        y, hit = 220 + i * 220, on == i
        d.rounded_rectangle((50, y, W - 50, y + 196), 16, fill="white", outline=HIT if hit else LINE, width=8 if hit else 2)
        t = t.replace("、", "、\n", 1)
        d.multiline_text((90, y + 96), t, font=font(40, 700 if hit else 500), fill=INK, anchor="lm", spacing=12)
        if i < shown:
            text(d, (890, y + 96), a, 40, 700, GRAY)
            if not (half and i == shown - 1):
                text(d, (1240, y + 96), b, 40, 700, HIT)
    return im


def lips(row):
    """「ち・ば・ん」の瞬間の口。真ん中の列か、その中の1つを囲む"""
    im, d = page(HEAD2, 2)
    for j, t in enumerate(("「ち」", "「ば」の始まり", "「ん」")):
        text(d, (470 + j * 400, 118), t, 38, 700, HIT if j == 1 else INK)
    for i, (m, t, c) in enumerate((("volume", "音量に\n合わせる", GRAY), ("phone", "発音に\n合わせる", HIT))):
        y = 152 + i * 384
        text(d, (140, y + 180), t, 42, 700, c)
        for j, f in enumerate((31, 33, 36)):
            im.paste(load(O / f"v1/{m}/png/face{f:03d}.png", MOUTH, (380, 366)), (280 + j * 400, y))
    frame(d, (680, 152, 380, 750) if row is None else (680, 152 + row * 384, 380, 366), width=10)
    return im


def gap(on):
    """唇のすき間のグラフ。on は濃くする線(None は両方)、2 は「ば」の始まりを囲む"""
    im, d = page(HEAD2, 2)
    left, right, top, bottom, a, b = 140, 1450, 210, 760, -0.2, 2.0
    X = lambda t: left + (t - a) / (b - a) * (right - left)
    Y = lambda g: bottom - g / 8.5 * (bottom - top)
    text(d, (30, 130), "唇のすき間", 34, 700, SUB, "lm")
    for i, (k, s, e) in enumerate(KANA):
        hot = k == "ば"
        d.rectangle((X(s), top, X(e), bottom), fill="#f3d9d2" if hot else ("#ecebe5" if i % 2 else "#e4e3dc"))
        text(d, ((X(s) + X(e)) / 2, top - 32), k, 42, 700, HIT if hot else INK)
    for g in (0, 4, 8):
        d.line((left, Y(g), right, Y(g)), fill="#b9bfbe", width=2)
        text(d, (left - 14, Y(g)), f"{g}mm", 30, 400, SUB, "rm")
    for m, c in (("volume", GRAY), ("phone", HIT)):
        q = json.loads((O / f"v1/{m}/clips.json").read_text())[0]
        d.line([(X((i + 0.5) / 24 - q["pad"]), Y(max(g, 0))) for i, g in enumerate(q["gap"]) if a <= (i + 0.5) / 24 - q["pad"] <= b], fill=c, width=9, joint="curve")
    if on == 2:
        d.ellipse((X(1.09) - 34, Y(0) - 34, X(1.09) + 34, Y(0) + 34), outline=HIT, width=7)
    for x, c, t in ((330, GRAY, "音量に合わせる"), (820, HIT, "発音に合わせる")):
        d.line((x, 850, x + 80, 850), fill=c, width=10)
        text(d, (x + 100, 850), t, 38, 700, anchor="lm")
    return im


def scene8():
    im, d = page(HEAD2, 2)
    rows(d, ["音量に合わせる方法", "発音に合わせる方法"], 290, 190, 60, 0)
    save(im, "8-1")
    face_clip("8-2", HEAD2, "音量に\n合わせる方法", O / "v1/page/sayo-2-P.mp4", color=GRAY)
    face_clip("8-3", HEAD2, "発音に\n合わせる方法", O / "v1/page/sayo-2-Q.mp4")
    save(criteria(None, 0), "8-4")
    save(criteria(0, 0), "8-5")
    for i, r in enumerate((None, 0, 1)):
        save(lips(r), f"8-{6 + i}")
    save(gap(None), "8-9")
    save(gap(2), "8-10")
    for name, k in (("8-11", False), ("8-12", True)):
        im, d = page(HEAD2, 2)
        for x, t, c in ((900, "音量", GRAY), (1240, "発音", HIT)):
            if k:
                text(d, (x, 140), t, 44, 700, c)
        for i, t in enumerate(("一番の「ば」", "一本の「ぽ」", "折りましたの「ま」", "つかまっての「ま」")):
            y = 190 + i * 176
            d.rounded_rectangle((60, y, W - 60, y + 154), 14, fill="white", outline=LINE, width=2)
            text(d, (110, y + 76), t, 48, 700, anchor="lm")
            if k:
                text(d, (900, y + 76), "閉じない", 42, 500, GRAY)
                text(d, (1240, y + 76), "閉じた", 42, 700, HIT)
        save(im, name)
    save(criteria(1, 1), "8-13")
    save(criteria(1, 2, True), "8-14")
    save(criteria(1, 2), "8-15")
    save(criteria(2, 2), "8-16")
    save(criteria(2, 3), "8-17")
    lines(HEAD2, ["見比べても、大きな差は感じない(私一人の感想)", "はっきり違ったのは、唇を閉じる音だけ"], "8-18", 2, 0, y=290, size=46)
    lines(HEAD2, ["見比べても、大きな差は感じない(私一人の感想)", "はっきり違ったのは、唇を閉じる音だけ"], "8-19", 2, 1, y=290, size=46)
    im, d = page(HEAD2, 2)
    text(d, (W / 2, 400), "発音に合わせる方法を選んだ", 76, 700, HIT)
    text(d, (W / 2, 540), "唇を閉じる音で、唇が閉じるため", 46, 500, SUB)
    save(im, "8-20")


HEAD3 = "検証3　叫ぶ口の大きさを決める"


def mark_gap(d, box, y0, y1, label):
    """口のすき間を示す縦の線"""
    x = box[0] + box[2] + 26
    for y in (y0, y1):
        d.line((box[0] + box[2] * 0.36, y, x + 16, y), fill="white", width=4)
    d.line((x - 60, y0, x - 60, y1), fill="white", width=6)


def scene9():
    wide = (190, 170, 630, 612)
    im, d = page(HEAD3, 0)
    im.paste(load(O / "v1/phone/png/face218.png", wide, (700, 700)), (60, 130))
    text(d, (1130, 380), "最初の映像", 48, 500, SUB)
    text(d, (1130, 480), "口が小さく見えた", 60, 700, HIT)
    save(im, "9-1")
    for name, n in (("9-2", 1), ("9-3", 2)):
        im, d = page(HEAD3, 0)
        items = [(O / "v1/phone/png/face218.png", "最大 10.7mm", "柱につかまって！", True), (O / "v1/phone/png/face084.png", "最大 10.2mm", "柱を一本、折りました", True)][:n]
        cells(d, im, items, 150, 600, wide)
        save(im, name)
    pair = [("13mm", "大きな声で話す口の\n実測から計算"), ("18mm", "アニメーションの規則\n(JALI)から計算")]
    for name, on in (("9-4", None), ("9-5", 0), ("9-6", 1)):
        im, d = page(HEAD3, 1)
        for i, (t, s) in enumerate(pair):
            x, hit = 100 + i * 670, on == i
            d.rounded_rectangle((x, 220, x + 630, 720), 20, fill=HIT if hit else "white", outline=HIT if hit else LINE, width=3)
            text(d, (x + 315, 380), t, 110, 700, "white" if hit else INK)
            if on is not None and i <= on:
                text(d, (x + 315, 580), s, 44, 500, "white" if hit else SUB)
        save(im, name)
    lines(HEAD3, ["人が叫ぶ口の実測は、見つからなかった", "映像を見比べて決める"], "9-7", 1, y=290, size=52)
    face_clip("9-8", HEAD3, "13mm", O / "v2/page/sayo-5-Q.mp4")
    face_clip("9-9", HEAD3, "18mm", O / "v2/page/sayo-5-R.mp4")
    im, d = page(HEAD3, 2)
    cells(d, im, [(O / "v1/phone/png/face218.png", "直す前", "最大10.7mm", False), (O / "v2/m13/png/face218.png", "13mm", "実測から計算", False),
                  (O / "v2/m18/png/face218.png", "18mm", "選んだ大きさ", True)], 180, 460, wide)
    save(im, "9-10")
    result(1, "口の動きを、声に合わせられた", "9-11")
    lines("2つ目の結果", ["口の形は、音ごとに変える", "必死なセリフでは、口を大きく開ける"], "9-12", 2, y=290, size=56)


HEAD4 = "検証4　表情を付ける"
MOVES = ["眉を寄せる動き", "口角を横に引く動き"]


def arrow(d, a, b, c=HIT, w=9):
    """a から b への矢印"""
    import math
    d.line((*a, *b), fill="white", width=w + 6)
    d.line((*a, *b), fill=c, width=w)
    t = math.atan2(b[1] - a[1], b[0] - a[0])
    p = [(b[0] + 12 * math.cos(t), b[1] + 12 * math.sin(t))] + [(b[0] - 26 * math.cos(t + s), b[1] - 26 * math.sin(t + s)) for s in (0.55, -0.55)]
    d.polygon(p, fill=c, outline="white")


def pointed(name, png, title, marks, box=(190, 130, 620, 700)):
    """顔の絵に、力を入れる所を矢印で示す。marks は元の絵の座標"""
    im, d = page(HEAD4, 1)
    k = 780 / (box[3] - box[1])
    w = round((box[2] - box[0]) * k)
    im.paste(load(png, box, (w, 780)), (110, 116))
    P = lambda q: (110 + (q[0] - box[0]) * k, 116 + (q[1] - box[1]) * k)
    for a, b in marks:
        arrow(d, P(a), P(b))
    text(d, (1100, 480), title, 54, 700, HIT)
    save(im, name)


def scene10():
    save(questions(2), "10-1")
    im, d = page(HEAD4, 0)
    text(d, (W / 2, 370), "口が声に合えば、必死に見えるか", 66, 700, HIT)
    text(d, (W / 2, 510), CRY, 50, 500, SUB)
    save(im, "10-2")
    face_clip("10-3", HEAD4, "口だけ", O / "v3/page/sayo-5-P.mp4", 1)
    face_clip("10-4", HEAD4, "口＋表情＋頭", O / "v3/page/sayo-5-Q.mp4", 1, "眉を上げている")
    pointed("10-5", O / "v3/act/png/face244.png", "眉を上げただけで\n寄せていない", BROW_UP)
    for name, k in (("10-6", False), ("10-7", True)):
        im, d = page(HEAD4, 1)
        text(d, (W / 2, 170), "恐れの顔と驚きの顔を見分ける研究", 50, 700)
        if k:
            text(d, (W / 2, 290), "研究で使われた、恐れの顔 ＝ 驚きの顔 ＋", 44, 500, SUB)
            rows(d, MOVES, 370, 180, 56)
            text(d, (W / 2, 780), "どちらか、または両方", 40, 500, SUB)
        else:
            text(d, (W / 2, 480), "恐れの顔は、どこが動いているか", 60, 700, HIT)
        save(im, name)
    im, d = page(HEAD4, 1)
    cells(d, im, [(O / "v3/act/png/face244.png", "直す前", "眉を上げた顔", False), (O / "v5/B/png/face244.png", "直した後", "おならをこらえる顔", True)], 130, 660)
    save(im, "10-8")
    pointed("10-9", O / "v5/B/png/face244.png", "眉を下げて寄せる\n\n口角を横に引く", BROW_IN + CORNER)
    pointed("10-10", O / "v5/B/png/face244.png", "下まぶたに力を入れる\n\nまばたきをしない", LID)
    pointed("10-11", O / "v5/B/png/face255.png", "言い終えたあと\n唇を固く結ぶ", LIPS)
    im, d = page(HEAD4, 2)
    text(d, (W / 2, 450), "直した映像", 84, 700, HIT)
    save(im, "10-12")
    face_clip("10-13", HEAD4, "直した表情", O / "v5/page/sayo-5-Q.mp4")
    result(2, "必死に見えた(私の判断)", "10-14")


BROW_UP = [((292, 372), (292, 318)), ((500, 372), (500, 318))]
BROW_IN = [((310, 290), (368, 318)), ((500, 290), (442, 318))]
CORNER = [((345, 520), (300, 520)), ((465, 520), (510, 520))]
LID = [((345, 420), (350, 385)), ((462, 420), (458, 385))]
LIPS = [((405, 440), (405, 468)), ((405, 540), (405, 508))]
HEAD5 = "検証5　会話の場面に入れる"


def scene11():
    im = bust(0)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((330, 700, 1170, 820), 20, fill=HIT)
    text(d, (750, 758), "第1回の会話の場面を作り直す", 50, 700, "white")
    save(im, "11-1")
    im, d = page(HEAD5, 0)
    text(d, (W / 2, 450), "場面に、声と口の動きを入れられるか", 66, 700, HIT)
    save(im, "11-2")
    lines(HEAD5, ["選んだ声", "発音に合わせる方法"], "11-3", 1, y=290, size=60)
    im, d = page(HEAD5, 1)
    for i, (t, s, c) in enumerate((("第1回", 12.6, GRAY), ("今回", 14.6, HIT))):
        y = 290 + i * 230
        text(d, (90, y + 70), t, 48, 700, c, "lm")
        d.rounded_rectangle((260, y, 260 + s * 66, y + 140), 12, fill=c)
        text(d, (260 + s * 33, y + 70), f"{s}秒", 60, 700, "white")
    save(im, "11-4")
    im, d = page(HEAD5, 1)
    im.paste(load(O / "scene/png/bust180.png").resize((1240, 698), Image.LANCZOS), (130, 104))
    text(d, (W / 2, 862), "着物の動きも、延びた場面に合わせて計算し直した", 42, 700)
    save(im, "11-5")
    im, d = page(HEAD5, 2)
    text(d, (W / 2, 450), "きぬが尋ね、さよが答える所", 70, 700, HIT)
    save(im, "11-6")
    talk("11-7", 43, 168)
    for name, k in (("11-8", 1), ("11-9", 2), ("11-10", 3)):
        im, d = page(HEAD5, 2)
        text(d, (150, 330), "さよの声", 44, 700, GRAY, "lm")
        d.rounded_rectangle((420, 285, 1180, 375), 10, fill=GRAY)
        text(d, (150, 500), "さよの口", 44, 700, HIT, "lm")
        d.rounded_rectangle((392, 455, 1250, 545), 10, fill=HIT)
        text(d, (392, 610), "0.02秒 先に開く", 42, 700, anchor="lm")
        if k > 1:
            text(d, (1250, 610), "0.05秒 あとに閉じる", 42, 700, anchor="rm")
        if k > 2:
            text(d, (W / 2, 770), "どちらも、基準の0.1秒以内", 56, 700, HIT)
        save(im, name)
    im, d = page(HEAD5, 2)
    im.paste(load(O / f"scene/png/bust{BA:03d}.png", BA_BOX, (1100, 620)), (200, 120))
    text(d, (W / 2, 830), "「一番」の「ば」の始まり　唇が閉じている", 48, 700, HIT)
    save(im, "11-11")
    save(bust(150), "11-12")


BA, BA_BOX = 146, (545, 320, 835, 484)
ANSWERS = ["声の特徴と話し方を、文章で伝える", "音ごとに、口の形を切り替える", "眉、目元、口元に力を入れる"]


def scene12():
    save(steps(True), "12-1")
    for i in range(3):
        save(questions(i, ANSWERS, "まとめ"), f"12-{i + 2}")
    lines("使ったもの", ["fal.ai　使っていない", "Claude Code　利用料が別にかかる"], "12-5", y=290, size=54)
    todo = ["試したのは、さよの3つのセリフだけ", "早口や長いセリフで口が合うかは、分からない", "きぬの3Dモデルは、まだない", "お腹の音は、字幕だけ"]
    for i in range(4):
        im, d = page("まだできていないこと")
        rows(d, todo[:i + 1], 130, 190, 48)
        save(im, f"12-{6 + i}")


def scene13():
    im, d = page("noteの記事")
    text(d, (W / 2, 360), "3Dの人物に声を付けて、\n口の動きを合わせた", 72, 700)
    text(d, (W / 2, 590), "詳しい方法と記録、使ったソフトと研究のリンク", 42, 500, SUB)
    save(im, "13-1")
    im = bust(300)
    im.save(OUT / "title.png")


CUT = {"sayo": 4.3, "kinu": 3.6}  # 見本の声を切る秒。どちらも無音の所

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[4:] or range(1, 14):
        globals()[f"scene{n}"]()
