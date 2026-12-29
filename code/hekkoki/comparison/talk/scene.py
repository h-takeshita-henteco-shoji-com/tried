"""python scene.py 出力先 : 脚本2番の、さよの演技の時刻表を作る。1秒24コマ。

出力: tracks.npz(コマごとの体・首・視線・表情)と、lines.json(字幕)。時刻は、場面の始まりを0秒とする。
"""

import json
import sys
from pathlib import Path

import numpy as np

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
FPS, LEAD = 24, 102  # LEAD は着付けと、着物が落ち着くまでのコマ
LINES = [(0.75, 1.7, "", "(ぐう、と腹が鳴る)"), (2.0, 4.0, "きぬ", "おや。今のは、どの椀だい"), (5.0, 7.1, "さよ", "……この、一番下の"), (7.5, 10.2, "きぬ", "そりゃ新吉のだ。持ち主によく似て、腹が減る")]
END = 12.6
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
n = int(END * FPS)
T = np.arange(n) / FPS


def keys(*pairs, sharp=False):
    """(時刻, 値) の並びを、止まっては動く線でつなぐ"""
    t, v = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs], float)
    i = np.clip(np.searchsorted(t, T, side="right") - 1, 0, len(t) - 2)
    u = (T - t[i]) / (t[i + 1] - t[i])
    return v[i] + (v[i + 1] - v[i]) * (np.clip(u, 0, 1) if sharp else smooth(u))


BOWL, KINU = np.array([0.24, -0.85, 0.86]), np.array([-0.62, -1.7, 1.40])
to_kinu = keys((0, 0), (1.55, 0), (1.70, 1), (3.6, 1), (3.75, 0.0), (6.25, 0.0), (6.40, 1), (9.7, 1), (9.85, 0), (END, 0), sharp=True)
side = np.array([[0.35, -1.2, 1.12]])  # 答える前に、横の下へ目をそらす
away = keys((0, 0), (4.1, 0), (4.22, 1), (4.95, 1), (5.07, 0), (END, 0), sharp=True)
target = BOWL + (KINU - BOWL) * to_kinu[:, None]
target = target + (side - target) * away[:, None]
rng = np.random.default_rng(3)  # 見つめている間の、目のわずかな揺れ
jump = np.zeros((n, 3))
for t in np.arange(0.3, END, 0.55):
    jump[int(t * FPS) :] = rng.normal(0, [0.016, 0.0, 0.012])
target = target + jump
blink = np.zeros(n)
for t, size in ((0.45, 1), (1.62, 0.9), (2.9, 1), (3.68, 0.9), (4.6, 1), (6.32, 0.9), (8.1, 1), (9.78, 1), (10.9, 1), (12.1, 1)):
    blink = np.maximum(blink, size * np.interp(T, [t - 0.05, t + 0.04, t + 0.08, t + 0.27], [0, 1, 1, 0]))
F = {
    "brow_up": keys((0, 0), (0.80, 0), (0.98, 0.85), (1.5, 0.6), (1.95, 0.15), (3.0, 0.1), (6.3, 0), (6.6, 0.3), (7.3, 0.1), (8.9, 0.1), (9.3, 0.35), (9.9, 0), (END, 0)),
    "brow_worry": keys((0, 0), (1.2, 0.1), (1.9, 0.65), (3.6, 0.8), (5.0, 0.9), (6.4, 0.7), (7.4, 0.65), (8.6, 0.35), (9.3, 0.1), (10.2, 0.45), (END, 0.35)),
    "smile": keys((0, 0), (3.8, 0), (4.4, 0.12), (7.1, 0.15), (8.7, 0.15), (9.45, 0.95), (9.95, 0.8), (10.5, 0.45), (END, 0.5)),
    "squint": keys((0, 0), (8.7, 0), (9.45, 0.85), (10.4, 0.4), (END, 0.35)),
    "press": keys((0, 0), (0.85, 0), (1.05, 0.7), (1.9, 0.3), (3.4, 0.4), (4.4, 0.9), (4.9, 0.2), (7.1, 0.0), (7.5, 0.4), (8.6, 0.2), (9.4, 0), (9.95, 0.9), (11.6, 0.9), (END, 0.6)),
    "blush": keys((0, 0.4), (1.2, 0.4), (3.2, 0.62), (5.5, 0.72), (9.5, 0.68), (END, 0.66)),
}
# 口の形: 「こ・の・い・ち・ば・ん・し・た・の」。声がないので、1音を約0.15秒とした
SOUND = [(5.05, "O", 0.55), (5.22, "O", 0.60), (5.42, "", 0), (5.72, "I", 0.7), (5.86, "I", 0.55), (6.00, "press", 0.9), (6.07, "A", 0.75), (6.24, "press", 0.35), (6.40, "I", 0.45), (6.54, "A", 0.60), (6.70, "O", 0.55), (6.92, "", 0)]
for v in ("A", "I", "U", "E", "O"):
    F[v] = np.zeros(n)
for (t0, v, a), (t1, *_) in zip(SOUND, SOUND[1:] + [(7.05, "", 0)]):
    if v:
        F[v] = np.maximum(F[v], a * np.interp(T, [t0 - 0.07, t0 + 0.03, t1 - 0.03, t1 + 0.07], [0, 1, 1, 0]))
quiet = 1 - np.interp(T, [4.95, 5.05, 6.9, 7.05], [0, 1, 1, 0])
said = F["press"] * quiet
for t0, v, a in SOUND:
    if v == "press":
        said = np.maximum(said, a * np.interp(T, [t0 - 0.05, t0, t0 + 0.05, t0 + 0.11], [0, 1, 1, 0]))
F["press"] = said
breath = 0.5 - 0.5 * np.cos(2 * np.pi * T / 3.4)
bend = keys((0, 0.03), (0.8, 0.03), (1.0, 0.07), (1.8, 0.03), (4.9, 0.05), (9.5, 0.02), (10.3, 0.13), (END, 0.12))
curl = keys((0, 0.1), (0.8, 0.1), (1.0, 0.45), (1.9, 0.15), (4.6, 0.3), (7.2, 0.2), (9.4, 0.0), (10.3, 1.0), (END, 0.9)) - 0.06 * breath
yaw = keys((0, 8), (1.62, 8), (2.15, -13), (3.7, -13), (4.4, 7), (6.35, 6), (6.85, -9), (9.75, -12), (10.4, 5), (END, 6))
pitch = keys((0, 14), (0.85, 14), (1.05, 9), (1.62, 11), (2.15, 1), (3.7, 2), (4.4, 12), (6.35, 11), (6.85, 5), (8.9, 3), (9.4, -2), (10.4, 15), (END, 13))
roll = keys((0, 0), (1.7, 0), (2.3, 4), (3.7, 4), (4.5, -3), (6.4, -2), (7.0, 3), (9.4, 3), (10.4, -4), (END, -4))
nod = lambda t, a: a * np.exp(-0.5 * ((T - t) / 0.11) ** 2)
pitch = pitch + nod(6.95, 3.5) + nod(9.62, -2.0) + nod(9.80, 2.0)  # 言い終わりの小さなうなずきと、笑いで揺れる頭


def lead(x):  # 着付けの間は、場面の最初の値へ少しずつ近づける
    x = np.asarray(x, float)
    first = x[:1]
    ramp = smooth((np.arange(LEAD) - 40) / 45).reshape(-1, *[1] * (x.ndim - 1))
    return np.concatenate([first * ramp, x])


spread = np.r_[np.ones(30), 1 - smooth(np.arange(48) / 47), np.zeros(LEAD - 78 + n)]
np.savez(out / "tracks.npz", spread=spread, bend=lead(bend), curl=lead(curl), yaw=lead(yaw), pitch=lead(pitch), roll=lead(roll), target=np.concatenate([np.repeat(target[:1], LEAD, 0), target]), blink=np.r_[np.zeros(LEAD), blink], **{"face_" + k: lead(v) for k, v in F.items()})
(out / "lines.json").write_text(json.dumps({"fps": FPS, "lead": LEAD, "frames": n, "lines": LINES}, ensure_ascii=False, indent=1))
print("場面", n, "コマ", END, "秒。全体", LEAD + n)
