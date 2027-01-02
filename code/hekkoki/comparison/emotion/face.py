"""python face.py 動作のフォルダ 演技 [顔|体|両方] [出力先] : 全身の演技(acts.py)に、表情・まばたき・視線・顔色の時刻表を付ける(#279)。GNM環境で実行する。

「体」は表情を平静にする。「顔」は体と着物を始めの姿に止め、表情だけを動かす。出力先を書くと、体と着物もそこへ書き出す。
時刻は、体の動き(腹を押さえる、かがむ、口を隠す)に合わせた。描画は draw.py の move で、tracks.npz があれば使う。
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
import states
from states import k

work, act, kind = Path(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "両方"
out = Path(sys.argv[4]) if len(sys.argv) > 4 else work
at = json.loads((work / "frames.json").read_text())
n = at["total"] - at["start"]
states.N, states.LONG = n, n / states.FPS
states.T = (np.arange(n) + 0.5) / states.FPS
YOU, STARE, SIDE = (-0.05, -3.0, 1.38), (-0.05, -1.5, 0.95), (0.9, -2.2, 1.25)
zero = k((0, 0))
CALM = dict(gaze=[(0, YOU)], blinks=[1.1, 3.6, 6.0], yaw=zero, pitch=zero, roll=zero, lung=zero, shrug=zero, lean=zero, brow_worry=k((0, 0.05)), blush=k((0, 0.45)))
FACE = {
    "e_fart": dict(  # 愛想笑いで立つ → 気づく → 1回目の波に耐える → 笑ってごまかす → 2回目の強い波 → 何事もなかった顔
        gaze=[(0, YOU), (1.75, STARE), (3.85, YOU), (4.5, STARE), (5.9, SIDE), (6.3, STARE), (7.85, YOU)], blinks=[0.9, 3.83], shut=k((0, 0), (2.6, 0), (2.85, 1), (3.35, 1), (3.6, 0), (6.7, 0), (7.0, 1), (7.6, 1), (7.9, 0), (9, 0)),
        smile=k((0, 0.55), (1.3, 0.55), (1.6, 0), (3.6, 0), (3.95, 1.25), (4.4, 1.1), (4.7, 0), (7.8, 0), (8.1, 1.35), (9, 1.35)), wide=k((0, 0), (1.45, 0), (1.62, 1.25), (2.4, 0.5), (2.8, 0), (3.7, 0), (4.0, 0.6), (4.5, 0.8), (5.5, 0.5), (6.5, 0), (7.9, 0), (8.1, 0.6), (9, 0.6)),
        brow_up=k((0, 0), (1.45, 0), (1.62, 0.8), (2.3, 0.2), (3.7, 0), (4.0, 0.45), (4.6, 0.1), (7.9, 0), (8.1, 0.6), (9, 0.6)), brow_worry=k((0, 0), (1.6, 0.2), (2.2, 1.1), (3.6, 1.1), (4.0, 0.7), (4.7, 1.2), (6.6, 1.3), (7.8, 1.1), (8.15, 0.6), (9, 0.6)),
        brow_down=k((0, 0), (2.5, 0), (2.85, 0.8), (3.4, 0.8), (3.7, 0), (6.6, 0.2), (7.0, 1.2), (7.6, 1.2), (7.9, 0), (9, 0)), squint=k((0, 0.1), (1.9, 0.1), (2.8, 1.0), (3.4, 1.0), (3.8, 0.3), (4.8, 0.3), (6.5, 0.5), (7.0, 1.3), (7.6, 1.3), (8.0, 0.3), (9, 0.35)),
        wince=k((0, 0), (6.7, 0), (7.05, 1.0), (7.6, 1.0), (7.9, 0), (9, 0)), clench=k((0, 0), (1.6, 0), (1.85, 1.3), (3.6, 1.3), (3.9, 0.2), (4.4, 0.3), (4.7, 1.3), (6.6, 1.4), (7.0, 1.5), (7.7, 1.5), (8.0, 0.2), (9, 0.2)), stretch=k((0, 0), (3.7, 0), (4.0, 0.4), (4.5, 0), (7.9, 0), (8.15, 0.45), (9, 0.45)), A=k((0, 0), (3.75, 0), (3.95, 0.12), (4.4, 0), (7.85, 0), (8.05, 0.16), (9, 0.14)),
        furrow=k((0, 0), (2.5, 0), (2.9, 0.9), (3.4, 0.9), (3.8, 0), (6.6, 0.2), (7.0, 1.3), (7.6, 1.3), (8.0, 0.1), (9, 0)), pale=k((0, 0), (1.8, 0), (4.0, 0.45), (6.0, 0.85), (9, 0.85)), blush=k((0, 0.45), (1.8, 0.45), (4.0, 0.1), (9, 0))),
    "e_laugh": dict(  # 平静 → おかしくなる → 口を隠して笑う → 手を下ろし、唇を結んでこらえる。まだ口元が笑っている
        gaze=[(0, YOU), (1.1, STARE), (3.9, YOU), (5.0, SIDE), (5.7, YOU)], blinks=[1.08, 3.88, 5.68], shut=k((0, 0), (1.3, 0), (1.7, 0.45), (2.2, 0.85), (2.7, 0.8), (3.3, 0.6), (3.7, 0), (8, 0)),
        smile=k((0, 0), (0.25, 0), (0.7, 0.9), (1.2, 1.4), (3.4, 1.4), (4.0, 0.9), (4.7, 1.15), (5.6, 0.8), (7, 0.75), (8, 0.75)), squint=k((0, 0), (0.3, 0), (0.8, 0.8), (1.3, 1.2), (3.3, 1.2), (4.0, 0.7), (4.8, 1.0), (5.8, 0.6), (8, 0.55)), A=k((0, 0), (1.0, 0), (1.3, 0.5), (2.2, 0.8), (2.8, 0.7), (3.4, 0.25), (3.8, 0), (8, 0)),
        clench=k((0, 0), (0.25, 0), (0.55, 1.3), (1.0, 1.3), (1.2, 0), (3.6, 0), (3.95, 1.5), (8, 1.4)), press=k((0, 0), (0.3, 0), (0.6, 0.6), (1.0, 0.6), (1.2, 0), (3.7, 0), (4.0, 0.9), (8, 0.8)), brow_up=k((0, 0), (0.3, 0), (0.7, 0.8), (1.5, 0.5), (3.6, 0.4), (4.1, 0.8), (5.0, 0.5), (5.5, 0.9), (8, 0.6)), brow_worry=k((0, 0), (1.0, 0.3), (8, 0.25)),
        blush=k((0, 0.45), (1.0, 0.5), (3.0, 0.9), (8, 0.8)), flush=k((0, 0), (0.8, 0), (3.0, 0.45), (8, 0.35))),
}
FACE |= {k_: FACE["e_laugh"] for k_ in ("e_hold", "e_hide")}  # 顔は同じ
K = states.tracks(CALM if kind == "体" else {**CALM, **FACE[act]}, seed=3)
lead = lambda x: np.concatenate([np.repeat(x[:1], at["start"], 0), x])
out.mkdir(parents=True, exist_ok=True)
np.savez(out / "tracks.npz", **{a: lead(x) for a, x in K.items() if a in ("blink", "target") or a.startswith("face_")})
if out != work:
    hold = (lambda x: np.repeat(x[at["start"]][None], at["total"], 0)) if kind == "顔" else (lambda x: x)
    np.save(out / "body.npy", hold(np.load(work / "body.npy", mmap_mode="r")))
    d = dict(np.load(work / "tied.npz"))
    np.savez(out / "tied.npz", **{**d, "x": hold(d["x"])})
    np.savez(out / "turn.npz", **{a: hold(x) for a, x in np.load(work / "turn.npz").items()})
    shutil.copy(work / "frames.json", out / "frames.json")
    shutil.copy(work / "part.npy", out / "part.npy")
print(act, kind, n, "コマ")
