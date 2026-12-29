"""口の動き(mouth.py の出力)に、眉・視線・まばたき・頭の動きを重ねる(#280)。GNM環境で実行する。

python gesture.py plan 口のフォルダ 時刻.json 高さ.json 場面 出力先 [顔] : 顔は tense.py の名前(A-強 など)。台詞5に当てる。 時刻表 tracks.npz を作る。続けて kimono/bow.py で首の動きを作る
python gesture.py join 口のフォルダ bow.pyの出力先 出力先 [コマ番号]  : 首の動きと、固定した着物を合わせる

声から決めるもの: 頭の上下(声が高いほど顎が上がる)、眉の上げ下げ(声が高く大きいほど上がる)。
台詞ごとに手で決めるもの: 感情(眉、赤み)、顔の向き、視線、まばたき。口の形には触らない。
"""

import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

from tense import LOOK

FPS = 24
smooth = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
YOU, DOWN, POST = (-0.25, -2.3, 1.41), (0.10, -0.75, 0.95), (0.42, -0.95, 1.12)  # 相手の目、手元、柱(人物の座標。m)
# 台詞の始まりを0秒とする。gaze は(時刻, 見る点)、ほかは(時刻, 値)。yaw は右(画面の右)が正、pitch は下が正(度)
ACT = {
    "sayo-2": dict(  # 腹の音をごまかせず、目をそらして答え、終わりに相手をうかがう
        gaze=[(-1, YOU), (-0.10, DOWN), (1.42, YOU)], blinks=[(-0.10, 1), (0.62, 1), (1.40, 0.9)],
        yaw=[(-1, -5), (0.05, -5), (0.5, 0), (1.45, 0), (1.95, -4)], pitch=[(-1, 3), (0.0, 3), (0.5, 10), (1.45, 9), (1.95, 6)], roll=[(-1, 1), (0.8, -2), (1.9, -3)],
        brow_worry=[(-1, 0.45), (0.1, 0.8), (1.6, 0.8), (2.0, 0.9)], brow_up=[(-1, 0.1), (1.4, 0.05), (1.8, 0.30)], blush=[(-1, 0.5), (1.0, 0.72)], move=(0.5, 0.10)),
    "sayo-4": dict(  # 柱を見て打ち明け、「折りました」で一度だけ相手を見て、すぐ目を伏せる
        gaze=[(-1, DOWN), (1.35, POST), (3.30, DOWN), (3.98, YOU), (4.72, DOWN)], blinks=[(-0.12, 0.9), (1.33, 1), (2.45, 0.8), (3.30, 1), (3.97, 0.8), (4.72, 1)],
        yaw=[(-1, 0), (1.45, 0), (1.95, 6), (3.40, 6), (3.80, 2), (4.10, 2), (4.45, -2), (4.80, -2), (5.15, 1)], pitch=[(-1, 11), (1.45, 11), (1.95, 7), (3.40, 8), (3.80, 11), (4.10, 10), (4.45, 7), (4.80, 8), (5.15, 13)], roll=[(-1, -1), (1.9, 2), (3.9, -2), (4.6, -3)],
        brow_worry=[(-1, 0.75), (1.4, 0.65), (3.9, 0.85), (4.6, 0.95)], brow_up=[(-1, 0), (4.0, 0.05), (4.4, 0.25), (4.9, 0.0)], blush=[(-1, 0.6), (4.0, 0.72), (4.8, 0.85)], move=(0.5, 0.08)),
    "sayo-5": dict(  # 相手から目を離さず、必死に頼む。頭は、強く言う音(お・は・ま・て)に合わせて素早く動かす
        gaze=[(-1, YOU)], blinks=[],
        yaw=[(-1, -5), (0.50, -5), (0.62, -8), (0.86, -8), (1.00, -4), (1.45, -5), (1.58, -7), (2.4, -6)],
        pitch=[(-1, 5), (-0.12, 7), (0.06, -1), (0.45, 1), (0.60, 6), (0.86, 7), (1.02, -1), (1.40, 3), (1.50, 4), (1.62, -2), (1.70, 1), (1.80, -4), (2.10, -3), (2.4, -2)],
        roll=[(-1, 1), (0.55, 1), (0.95, 3), (1.75, -2), (2.4, -2)],
        brow_worry=[(-1, 0.6), (0.1, 0.9), (2.4, 0.9)], brow_up=[(-1, 0.3), (0.10, 0.85), (0.60, 0.6), (0.95, 0.95), (2.0, 1.0), (2.4, 0.7)], blush=[(-1, 0.55)], move=(1.1, 0.12)),
}


def line(t, keys, gentle=True):
    a, v = np.array([k[0] for k in keys], float), np.array([k[1] for k in keys], float)
    if len(a) == 1:
        return np.full((len(t),) + v.shape[1:], v[0])
    i = np.clip(np.searchsorted(a, t, side="right") - 1, 0, len(a) - 2)
    u = (t - a[i]) / (a[i + 1] - a[i])
    u = smooth(u) if gentle else np.clip(u, 0, 1)
    return v[i] + (v[i + 1] - v[i]) * u.reshape(-1, *[1] * (v.ndim - 1))


def tense(K, s, t, look, voice, rest):
    """台詞5の眉・目・口角を、緊張した顔にする。声より約0.1秒先に顔が変わり、言い終えても保つ"""
    a, b = voice[0][1], voice[-1][2]
    full = line(t, [(-1, 0.55), (a - 0.28, 0.55), (a - 0.10, 1.0), (0.55, 1.0), (0.70, 0.85), (0.82, 1.05), (1.45, 1.0), (1.62, 1.1), (b, 1.1), (b + 0.35, 0.95)])
    round_ = np.clip(K["face_O"][s] + K["face_U"][s], 0, 0.8)  # 口をすぼめる音では、口角を引かない
    for k in ("wide", "brow_up", "brow_worry", "brow_down", "stretch", "squint"):
        K.setdefault("face_" + k, np.zeros(len(K["blink"])))
        K["face_" + k][s] = look[k] * full * ((1 - round_) * (0.45 + 0.55 * np.clip(K["face_A"][s] + K["face_E"][s] + K["face_I"][s], 0, 1)) if k == "stretch" else 1)
    if rest:  # 息を吸ったあとと、言い終えたあとに、唇を固く結ぶ
        hold = line(t, [(-1, 0.5), (a - 0.20, 0.5), (a - 0.10, 0), (0.75, 0), (0.80, 1), (0.84, 1), (0.88, 0), (b + 0.02, 0), (b + 0.12, 1), (b + 0.4, 1)])
        shut = 1 - np.clip(sum(K["face_" + k][s] for k in "AIUEO") / 0.15, 0, 1)
        K["face_clench"] = np.zeros(len(K["blink"]))
        K["face_clench"][s] = rest * hold * shut * (1 - np.clip(K["face_press"][s] / 0.45, 0, 1))


def plan():
    mouth, times, pitches, scene, out = [Path(p) for p in sys.argv[2:7]]
    face = LOOK[sys.argv[7]] if len(sys.argv) > 7 else None
    out.mkdir(parents=True, exist_ok=True)
    clips, high, held = json.loads((mouth / "clips.json").read_text()), json.loads(pitches.read_text()), np.load(scene / "tracks.npz")
    K, phones = {k: v for k, v in np.load(mouth / "tracks.npz").items()}, json.loads(times.read_text())
    n = len(K["blink"])
    H, E = {k: np.zeros(n) for k in ("yaw", "pitch", "roll")}, {k: np.zeros(n) for k in ("brow_worry", "brow_up", "blush")}
    target, blink = np.zeros((n, 3)), np.zeros(n)
    rng = np.random.default_rng(280)
    for c in clips:
        A, s = ACT[c["name"]], slice(c["first"], c["first"] + c["frames"])
        t = (np.arange(c["frames"]) + 0.5) / FPS - c["pad"]
        # 声の高さ: 声のない所は、前後をつないで中央値へ寄せる。0.12秒ほどの幅でならす
        p = np.array(high[c["name"]])
        fine = np.arange(-1, t[-1] + 1, 0.01)
        near = np.abs(fine[:, None] - p[:, 0][None]).min(1)
        tone = np.interp(fine, p[:, 0], np.clip(p[:, 1], -7, 7)) * np.exp(-((near / 0.12) ** 2))
        w = np.exp(-0.5 * (np.arange(-40, 41) * 0.01 / 0.12) ** 2)
        tone = np.convolve(tone, w / w.sum(), "same")
        head, brow = A["move"]  # 1半音あたりの、頭の角度(度)と、7半音あたりの眉の値
        lift = np.interp(t, fine, tone)
        voiced = np.interp(t, fine, np.convolve(np.exp(-((near / 0.12) ** 2)), w / w.sum(), "same"))
        drift = lambda size: size * sum(np.sin(2 * np.pi * (t * f + q)) for f, q in zip((0.31, 0.53, 0.83), rng.random(3))) / 2  # 止まらない、ゆっくりした揺れ
        H["pitch"][s] = line(t, A["pitch"]) - head * lift + drift(0.5)
        H["yaw"][s] = line(t, A["yaw"]) + drift(0.7) + 0.25 * head * lift
        H["roll"][s] = line(t, A["roll"]) + drift(0.5)
        E["brow_worry"][s] = line(t, A["brow_worry"])
        E["brow_up"][s] = np.clip(line(t, A["brow_up"]) + brow * np.clip(lift, -3, 7) / 3.5 * voiced, 0, 1.2)
        E["blush"][s] = line(t, A["blush"])
        look = np.zeros((len(t), 3))
        for (a, v), after in zip(A["gaze"], [*A["gaze"][1:], (99, None)]):  # 目は約0.08秒で移る。頭はそのあとから動く
            look[(t >= a) & (t < after[0])] = v
        for (a, v), (b, z) in zip(A["gaze"], A["gaze"][1:]):
            m = (t >= b) & (t < b + 0.08)
            look[m] = np.array(v) + (np.array(z) - v) * ((t[m] - b) / 0.08)[:, None]
        jump = np.zeros((len(t), 3))
        for q in np.arange(0.2, t[-1], 0.6):
            jump[t >= q] = rng.normal(0, [0.014, 0, 0.010])
        target[s] = look + jump * np.linalg.norm(look - [0, -0.1, 1.42], axis=1)[:, None] / 2.2
        for b, size in A["blinks"]:
            blink[s] = np.maximum(blink[s], size * np.interp(t, [b - 0.05, b + 0.04, b + 0.08, b + 0.27], [0, 1, 1, 0]))
        voice = phones[c["name"]]
        print(c["name"], "頭の上下", np.round([H["pitch"][s].min(), H["pitch"][s].max()], 1), "声による分", np.round([-head * lift.max(), -head * lift.min()], 1), "度。眉の上げ", np.round([E["brow_up"][s].min(), E["brow_up"][s].max()], 2), "声の終わり", voice[-1][2])
    for k in H:  # 台詞のつなぎ目の飛びは、見せる映像では切れるので、そのままにする
        K[k] = H[k]
    K |= {"spread": np.zeros(n), "bend": np.full(n, held["bend"][HELD]), "curl": np.full(n, held["curl"][HELD]), "blink": blink, "target": target}
    K |= {"face_" + k: v for k, v in E.items()}
    if face:
        c = next(c for c in clips if c["name"] == "sayo-5")
        tense(K, slice(c["first"], c["first"] + c["frames"]), (np.arange(c["frames"]) + 0.5) / FPS - c["pad"], face, phones["sayo-5"], face["rest"])
    np.savez(out / "tracks.npz", **K)


def join():
    mouth, neck, out = [Path(p) for p in sys.argv[2:5]]
    old, new = np.load(mouth / "body.npy", mmap_mode="r"), np.load(neck / "body.npy", mmap_mode="r")
    low = old[0][:, 2] < 1.20
    print("首から下の、固定した体との差 最大mm", round(float(np.linalg.norm(new[::40][:, low] - old[0][low], axis=2).max()) * 1000, 2))
    turn = dict(np.load(mouth / "turn.npz"))
    turn["head"] = np.load(neck / "turn.npz")["head"]
    np.savez(out / "turn.npz", **turn)
    shutil.copy(neck / "body.npy", out / "body.npy") if neck != out else None
    for f in ("frames.json", "clips.json"):
        shutil.copy(mouth / f, out / f)
    (out / "tied.npz").unlink(missing_ok=True)
    os.link(mouth / "tied.npz", out / "tied.npz")


HELD = 150
{"plan": plan, "join": join}[sys.argv[1]]()
