"""python mouth.py 音声のフォルダ 時刻.json 場面 express.npz 出力先 方法 [コマ番号] [台詞=最大mm ...] : 声から口の動きの時刻表を作り、数値で確かめる。

方法は volume(音量に合わせる)か phone(発音に合わせる)。
台詞=最大mm(例 sayo-5=18)を書くと、唇のすき間の最大がその値になるように、口の動き全体を広げる。
体と着物は、場面(talk/scene)の1コマに固定する。3つの台詞を、間を空けて1本につなぐ。
出力は kimono/draw.py の talk がそのまま読める body.npy、tied.npz、turn.npz、frames.json、tracks.npz と、clips.json、check.json。
"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

voice, times, scene, shapes, out = [Path(p) for p in sys.argv[1:6]]
METHOD, HELD = sys.argv[6], int(sys.argv[7]) if len(sys.argv) > 7 else 150
FPS, FINE, PAD, TAIL = 24, 480, 0.30, 0.45
GAIN = {"sayo-2": 0.80, "sayo-4": 0.95, "sayo-5": 1.20}  # 台詞ごとの口の大きさ。2つの方法で同じ値を使う
WIDEST = {k: float(v) for k, v in (a.split("=") for a in sys.argv[8:])}
KEYS = ("A", "I", "U", "E", "O", "press")

# 音 → (口の形, 重み, 先に動き始める秒)。JALI の規則。重みは、隣の音の形をどれだけ押しのけるか
VOWEL = {
    "a": ({"A": 0.80}, 1.0, 0.12),
    "i": ({"I": 0.70}, 1.0, 0.12),
    "ɯ": ({"U": 0.50}, 1.0, 0.13),  # 日本語の「う」は丸めが弱い
    "ɨ": ({"U": 0.25, "I": 0.25}, 1.0, 0.12),  # す・つ・ず のあとの「う」
    "e": ({"E": 0.75, "A": 0.22}, 1.0, 0.12),  # 顎の開きが実測の比(「う」から「あ」までの約7割。川原ほか 2017)になるよう「あ」を足す
    "o": ({"O": 0.75}, 1.0, 0.14),
}
TEETH = ({"I": 0.30}, 0.9, 0.09)  # 歯を近づける音
ROUND = ({"U": 0.65}, 1.0, 0.14)
LOOSE = ({"U": 0.35}, 0.9, 0.10)  # ふ
THROAT = ({"I": 0.25}, 0.35, 0.08)  # ん: 直後に唇を閉じる音がなければ、軽く狭める
CLOSED = set("mpb")


def kind(p):
    """MFA の日本語の音の記号を分ける。舌だけで作る音は None(唇は前後の音に従う)"""
    q = p.replace("ː", "").replace("̥", "").replace("ʲ", "").replace("̃", "")
    if q[0] in CLOSED:
        return "closed"
    if q in VOWEL:
        return "vowel"
    if q[0] in "sɕzʑ" or q in ("ts", "tɕ", "dz", "dʑ"):
        return "teeth"
    return {"w": "round", "ɸ": "loose", "ɴ": "throat"}.get(q)


ease = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))


def bump(t, a, b, rise, fall):
    """a の rise 秒前から動き始めて a で完成し、b から fall 秒で戻る"""
    return ease((t - a + rise) / rise) * ease((b + fall - t) / fall)


def level(y, sr, t, wide=0.03):
    n = int(wide * sr)
    p = np.sqrt(np.convolve(y * y, np.hanning(n) / np.hanning(n).sum(), "same") + 1e-12)
    return 20 * np.log10(np.interp(t, np.arange(len(y)) / sr, p, left=1e-6, right=1e-6))


def volume(t, db, top):
    """音量に合わせる。いちばん大きい所から30dB下までを、口の開き 0〜1 にする"""
    want = np.clip((db - top + 30) / 30, 0, 1) ** 1.5
    now, y = 0.0, np.empty(len(t))
    for i, w in enumerate(want):  # 開くときは速く、閉じるときは遅く
        now += (w - now) * (1 - np.exp(-1 / FINE / (0.025 if w > now else 0.060)))
        y[i] = now
    return {"A": y * 0.85}


def breaths(t, db, phones):
    """言葉の間の、0.08秒より長い息の音"""
    out = []
    for (_, _, a), (_, b, _) in zip(phones, phones[1:]):
        on = np.flatnonzero((t > a + 0.05) & (t < b - 0.06) & (db > db.max() - 50))
        if b - a > 0.3 and len(on) > 0.08 * FINE:
            out.append((float(t[on[0]]), float(t[on[-1]])))
    return out


def phone(t, db, phones):
    P = [(p, a, b, kind(p)) for p, a, b in phones]
    loud = [db[(t >= a) & (t <= b)].max() for p, a, b, k in P if k == "vowel"]
    mid, top = np.median(loud), {k: np.zeros(len(t)) for k in KEYS}
    total, shut = np.zeros(len(t)), np.zeros(len(t))
    for n, (p, a, b, k) in enumerate(P):
        if k is None:
            continue
        if k == "closed":  # 唇を必ず閉じる。1コマより短い音でも、閉じた形を1コマは見せる
            c, half = (a + b) / 2, max((b - a) / 2, 0.75 / FPS)
            shut = np.maximum(shut, bump(t, c - half, c + half, 0.070, 0.050))
            continue
        shape, w, lead = VOWEL[p.replace("ː", "").replace("̥", "").replace("̃", "")] if k == "vowel" else {"teeth": TEETH, "round": ROUND, "loose": LOOSE, "throat": THROAT}[k]
        size = 1.0
        if k == "vowel":
            size = float(np.clip(1 + 0.035 * (db[(t >= a) & (t <= b)].max() - mid), 0.75, 1.25))
            if "̥" in p:  # 声にならない母音
                size, w = 0.5, 0.5
        g = w * bump(t, a, a + 0.75 * (b - a), lead, 0.12)
        total += g
        for s, v in shape.items():
            top[s] += g * v * size
    for a, b in breaths(t, db, phones):  # 息を吸う音がする間は、口を少し開ける
        g = 0.8 * bump(t, a, b, 0.10, 0.12)
        total += g
        top["A"] += g * 0.16
    F = {s: v / np.maximum(total, 1) for s, v in top.items()}
    F = {s: v * (1 - shut) for s, v in F.items()}
    F["press"] = 0.45 * shut
    return F


T = json.loads(times.read_text())
S = np.load(shapes)
marks = json.loads(str(S["marks"]))
lift = {k: float(S[k][marks["up"]][2] - S[k][marks["low"]][2]) * 1000 for k in KEYS}  # 値1で、唇のすき間が何mm変わるか
tracks, clips, check, sound, at = {k: [] for k in KEYS}, [], {}, [], 0
for name, phones in T.items():
    y, sr = sf.read(voice / f"{name}.wav")
    n = int(np.ceil((PAD + len(y) / sr + TAIL) * FPS))
    t = np.arange(int(n / FPS * FINE)) / FINE - PAD
    db = level(y, sr, t)
    F = volume(t, db, db.max()) if METHOD == "volume" else phone(t, db, phones)
    F = {k: F.get(k, np.zeros(len(t))) * (GAIN.get(name, 0.95) if k != "press" else 1) for k in KEYS}
    f = (np.arange(n) + 0.5) / FPS - PAD  # コマが映っている時間の真ん中
    if name in WIDEST:  # 形ごとの差と、唇を閉じる動きは変えない
        wide = WIDEST[name] / sum(np.interp(f, t, F[k]) * lift[k] for k in KEYS).max()
        F = {k: v * (wide if k != "press" else 1) for k, v in F.items()}
        print(name, "倍率", round(wide, 2), "値の最大", round(float(max(v.max() for v in F.values())), 2), "(原本の上限は1.5)")
    now = {k: np.interp(f, t, F[k]) for k in KEYS}
    for k in KEYS:
        tracks[k].append(now[k])
    gap = sum(now[k] * lift[k] for k in KEYS)  # 唇のすき間(mm)。閉じた顔を0とする
    a, b = phones[0][1], phones[-1][2]
    is_open = f[gap > 0.8]
    shut = {f"{p}@{x:.2f}": round(float(gap[np.abs(f - (x + z) / 2).argsort()[:2]].min()), 2) for p, x, z in phones if kind(p) == "closed"}
    quiet = np.ones(n, bool)  # 声も息もない間(前後0.15秒を除く)
    for x, z in [(x, z) for _, x, z in phones] + breaths(t, db, phones):
        quiet &= (f < x - 0.15) | (f > z + 0.15)
    check[name] = {"息": [[round(x, 2), round(z, 2)] for x, z in breaths(t, db, phones)], "声も息もない間のすき間mm": round(float(gap[quiet].max(initial=0)), 2), "声の始まり": round(a, 3), "口が開く": round(float(is_open[0]), 3), "声の終わり": round(b, 3), "口が閉じる": round(float(is_open[-1]), 3), "唇を閉じる音のすき間mm": shut, "すき間の最大mm": round(float(gap.max()), 1)}
    clips.append({"name": name, "first": at, "frames": n, "pad": PAD, "gap": [round(float(g), 2) for g in gap]})
    at += n
out.mkdir(parents=True, exist_ok=True)
(out / "clips.json").write_text(json.dumps(clips, ensure_ascii=False))
(out / "check.json").write_text(json.dumps(check, indent=1, ensure_ascii=False))
print(METHOD, json.dumps(check, indent=1, ensure_ascii=False))
hold = lambda x: np.repeat(x[HELD : HELD + 1], at, 0)
np.save(out / "body.npy", hold(np.load(scene / "body.npy", mmap_mode="r")))
d = dict(np.load(scene / "tied.npz"))
d["x"] = hold(d["x"])
np.savez(out / "tied.npz", **d)
turn = np.load(scene / "turn.npz")
np.savez(out / "turn.npz", **{k: hold(turn[k]) for k in turn.files})
(out / "frames.json").write_text(json.dumps({"dress": 0, "lower": 0, "settle": 0, "talk": 0, "total": at}))
blink = np.zeros(at)
clock = np.arange(at) / FPS
for c in clips:  # 台詞の前と、終わったあとに、1回ずつまばたきをする。2つの方法で同じ
    for s in (c["first"] / FPS + 0.12, (c["first"] + c["frames"]) / FPS - 0.36):
        blink = np.maximum(blink, np.interp(clock, [s - 0.05, s + 0.04, s + 0.08, s + 0.27], [0, 1, 1, 0]))
face = {"face_" + k: np.concatenate(v) for k, v in tracks.items()}
face |= {"face_blush": np.full(at, 0.45), "face_brow_worry": np.full(at, 0.25)}
np.savez(out / "tracks.npz", blink=blink, target=np.repeat(np.array([[-0.25, -2.3, 1.41]]), at, 0), **face)
print("コマ", at)
