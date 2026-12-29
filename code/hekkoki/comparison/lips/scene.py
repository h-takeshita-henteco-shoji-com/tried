"""python scene.py 口のフォルダ 高さ.json 出力先 : 会話の場面(脚本2番)の時刻表を、実際の声の長さに合わせて作り直す(#280)。1秒24コマ。

talk/scene.py の演技をもとに、きぬの2つ目の台詞の長さと終わりの余韻に合わせて時刻をずらし、さよの口は mouth.py の結果に差し替える。
出力: tracks.npz(コマごとの体・首・視線・表情)と、lines.json(字幕と、声を置く時刻)。
"""

import json
import sys
from pathlib import Path

import numpy as np

mouth, pitches, out = [Path(p) for p in sys.argv[1:4]]
out.mkdir(parents=True, exist_ok=True)
FPS, LEAD, END = 24, 102, 14.6  # LEAD は着付けと、着物が落ち着くまでのコマ
SAYO = round((5.0 - 0.30) * FPS)  # さよの口の動きを置くコマ。声はその0.30秒あとに始まる
VOICES = [("kinu-1", 1.79), ("sayo-2", SAYO / FPS + 0.30), ("kinu-3", 7.0)]  # 音声の始まり。kinu-1 は頭に0.21秒の無音がある
LINES = [(0.75, 1.7, "", "(ぐう、と腹が鳴る)"), (2.0, 4.15, "きぬ", "おや。今のは、どの椀だい"), (5.0, 6.8, "さよ", "……この、一番下の"), (7.0, 12.0, "きぬ", "そりゃ新吉のだ。持ち主によく似て、腹が減る")]
later = lambda t: np.interp(t, [0, 7.1, 9.4, 12.6], [0, 7.0, 11.65, END])  # 前の場面の時刻を、今の時刻へ
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
n = int(END * FPS)
T = np.arange(n) / FPS


def keys(*pairs, sharp=False):
    """(前の場面の時刻, 値) の並びを、止まっては動く線でつなぐ"""
    t, v = np.array([float(later(p[0])) for p in pairs]), np.array([p[1] for p in pairs], float)
    i = np.clip(np.searchsorted(t, T, side="right") - 1, 0, len(t) - 2)
    u = (T - t[i]) / (t[i + 1] - t[i])
    return v[i] + (v[i + 1] - v[i]) * (np.clip(u, 0, 1) if sharp else smooth(u))


BOWL, KINU, SIDE = np.array([0.24, -0.85, 0.86]), np.array([-0.62, -1.7, 1.40]), np.array([[0.35, -1.2, 1.12]])
quick = lambda *steps: np.interp(T, *zip(*steps))  # 今の時刻で書く。目は速く移る
to_kinu = quick((0, 0), (1.55, 0), (1.70, 1), (3.6, 1), (3.75, 0), (6.40, 0), (6.52, 1), (12.10, 1), (12.22, 0), (END, 0))
away = quick((0, 0), (4.1, 0), (4.22, 1), (4.95, 1), (5.07, 0), (END, 0))
target = BOWL + (KINU - BOWL) * to_kinu[:, None]
target = target + (SIDE - target) * away[:, None]
rng = np.random.default_rng(3)
jump = np.zeros((n, 3))
for t in np.arange(0.3, END, 0.55):
    jump[int(t * FPS) :] = rng.normal(0, [0.016, 0.0, 0.012])
target = target + jump
blink = np.zeros(n)
for t, size in ((0.45, 1), (1.62, 0.9), (2.9, 1), (3.68, 0.9), (4.6, 1), (6.44, 0.9), (8.80, 1), (10.4, 0.9), (12.15, 1), (13.3, 1), (14.3, 1)):
    blink = np.maximum(blink, size * np.interp(T, [t - 0.05, t + 0.04, t + 0.08, t + 0.27], [0, 1, 1, 0]))
F = {
    "brow_up": keys((0, 0), (0.80, 0), (0.98, 0.85), (1.5, 0.6), (1.95, 0.15), (3.0, 0.1), (6.3, 0), (6.6, 0.3), (7.3, 0.1), (8.9, 0.1), (9.3, 0.35), (9.9, 0), (12.6, 0)),
    "brow_worry": keys((0, 0), (1.2, 0.1), (1.9, 0.65), (3.6, 0.8), (5.0, 0.9), (6.4, 0.8), (7.4, 0.65), (8.6, 0.35), (9.3, 0.1), (10.2, 0.45), (12.6, 0.35)),
    "smile": keys((0, 0), (3.8, 0), (4.4, 0.12), (4.9, 0.05), (6.8, 0.05), (7.1, 0.15), (8.9, 0.15), (9.45, 0.95), (9.95, 0.8), (10.5, 0.45), (12.6, 0.5)),
    "squint": keys((0, 0), (8.9, 0), (9.45, 0.85), (10.4, 0.4), (12.6, 0.35)),
    "press": keys((0, 0), (0.85, 0), (1.05, 0.7), (1.9, 0.3), (3.4, 0.4), (4.4, 0.8), (4.72, 0), (7.0, 0), (7.5, 0.35), (8.6, 0.2), (9.3, 0), (9.95, 0.9), (11.6, 0.9), (12.6, 0.6)),
    "blush": keys((0, 0.4), (1.2, 0.4), (3.2, 0.62), (5.5, 0.72), (9.5, 0.68), (12.6, 0.66)),
}
M, clip = np.load(mouth / "tracks.npz"), next(c for c in json.loads((mouth / "clips.json").read_text()) if c["name"] == "sayo-2")
said = slice(clip["first"], clip["first"] + clip["frames"])
for v in ("A", "I", "U", "E", "O"):
    F[v] = np.zeros(n)
    F[v][SAYO : SAYO + clip["frames"]] = M["face_" + v][said]
F["press"][SAYO : SAYO + clip["frames"]] = np.maximum(F["press"][SAYO : SAYO + clip["frames"]], M["face_press"][said])

breath = 0.5 - 0.5 * np.cos(2 * np.pi * T / 3.4)
bend = keys((0, 0.03), (0.8, 0.03), (1.0, 0.07), (1.8, 0.03), (4.9, 0.05), (9.5, 0.02), (10.3, 0.13), (12.6, 0.12))
curl = keys((0, 0.1), (0.8, 0.1), (1.0, 0.45), (1.9, 0.15), (4.6, 0.3), (7.2, 0.2), (9.4, 0.0), (10.3, 1.0), (12.6, 0.9)) - 0.06 * breath
yaw = keys((0, 8), (1.62, 8), (2.15, -13), (3.7, -13), (4.4, 7), (6.45, 6), (6.95, -9), (9.75, -12), (10.4, 5), (12.6, 6))
pitch = keys((0, 14), (0.85, 14), (1.05, 9), (1.62, 11), (2.15, 1), (3.7, 2), (4.4, 12), (6.45, 11), (6.95, 5), (8.9, 3), (9.4, -2), (10.4, 15), (12.6, 13))
roll = keys((0, 0), (1.7, 0), (2.3, 4), (3.7, 4), (4.5, -3), (6.4, -2), (7.0, 3), (9.4, 3), (10.4, -4), (12.6, -4))
nod = lambda t, a, w=0.11: a * np.exp(-0.5 * ((T - t) / w) ** 2)
pitch = pitch + nod(6.80, 3.0) + nod(9.05, 2.0, 0.16) + nod(11.75, -2.0) + nod(11.95, 2.0)  # 言い終わり、きぬの言葉の切れ目での相づち、笑いで揺れる頭
p = np.array(json.loads(pitches.read_text())["sayo-2"])  # 声が高いほど顎を上げる(gesture.py と同じ考え)
p[:, 0] += VOICES[1][1]
near = np.abs(T[:, None] - p[:, 0][None]).min(1)
tone = np.interp(T, p[:, 0], np.clip(p[:, 1], -7, 7)) * np.exp(-((near / 0.12) ** 2))
pitch = pitch - 0.5 * np.convolve(tone, [0.1, 0.2, 0.4, 0.2, 0.1], "same")
drift = lambda size: size * sum(np.sin(2 * np.pi * (T * f + q)) for f, q in zip((0.31, 0.53, 0.83), rng.random(3))) / 2
yaw, pitch, roll = yaw + drift(0.6), pitch + drift(0.4), roll + drift(0.4)


def lead(x):  # 着付けの間は、場面の最初の値へ少しずつ近づける
    x = np.asarray(x, float)
    ramp = smooth((np.arange(LEAD) - 40) / 45).reshape(-1, *[1] * (x.ndim - 1))
    return np.concatenate([x[:1] * ramp, x])


spread = np.r_[np.ones(30), 1 - smooth(np.arange(48) / 47), np.zeros(LEAD - 78 + n)]
np.savez(out / "tracks.npz", spread=spread, bend=lead(bend), curl=lead(curl), yaw=lead(yaw), pitch=lead(pitch), roll=lead(roll), target=np.concatenate([np.repeat(target[:1], LEAD, 0), target]), blink=np.r_[np.zeros(LEAD), blink], **{"face_" + k: lead(v) for k, v in F.items()})
(out / "lines.json").write_text(json.dumps({"fps": FPS, "lead": LEAD, "frames": n, "lines": LINES, "voices": VOICES}, ensure_ascii=False, indent=1))
print("場面", n, "コマ", END, "秒。全体", LEAD + n, "声", VOICES)
