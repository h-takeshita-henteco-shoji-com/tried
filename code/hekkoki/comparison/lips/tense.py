"""python tense.py 動きのフォルダ express.npz 出力先 : さよの台詞5の2つの瞬間に、緊張した顔4種類を当てる(#280)。draw.py で描く8枚分を作る。

瞬間は、口がいちばん開く「ま」と、台詞の間。A は切迫(目を見開き、眉を上げて寄せ、口角を横に引く)、B はこらえる(眉を下げて寄せ、下まぶたに力を入れ、間では唇を結ぶ)。
"""

import json
import sys
from pathlib import Path

import numpy as np

LOOK = {  # 声を出す間の値。間では stretch を弱め、press を足す
    "A-中": dict(wide=0.6, brow_up=0.55, brow_worry=0.8, brow_down=0.35, stretch=0.5, squint=0.15, rest=0.0),
    "A-強": dict(wide=1.1, brow_up=0.75, brow_worry=1.2, brow_down=0.7, stretch=0.9, squint=0.3, rest=0.0),
    "B-中": dict(wide=0.25, brow_up=0.0, brow_worry=0.35, brow_down=0.8, stretch=0.4, squint=0.6, rest=0.7),
    "B-強": dict(wide=0.45, brow_up=0.0, brow_worry=0.5, brow_down=1.4, stretch=0.7, squint=1.0, rest=1.2),
}


def main():
    act, shapes, out = [Path(p) for p in sys.argv[1:4]]
    out.mkdir(parents=True, exist_ok=True)
    c = next(c for c in json.loads((act / "clips.json").read_text()) if c["name"] == "sayo-5")
    moments = [c["first"] + int(np.argmax(c["gap"])), c["first"] + int((0.84 + c["pad"]) * 24)]
    pick = np.repeat(moments, len(LOOK))
    np.save(out / "body.npy", np.load(act / "body.npy", mmap_mode="r")[pick])
    d = dict(np.load(act / "tied.npz"))
    np.savez(out / "tied.npz", **{**d, "x": d["x"][pick]})
    turn = np.load(act / "turn.npz")
    np.savez(out / "turn.npz", **{k: turn[k][pick] for k in turn.files})
    K = {k: v[pick].copy() for k, v in np.load(act / "tracks.npz").items()}
    for k in ("wide", "stretch", "brow_down", "squint"):
        K["face_" + k] = np.zeros(len(pick))
    for i in range(len(pick)):
        talk, v = i < len(LOOK), dict(list(LOOK.values())[i % len(LOOK)])
        rest = v.pop("rest")
        for k, x in v.items():
            K["face_" + k][i] = x * (0.5 if k == "stretch" and not talk else 1)
        if not talk:
            K["face_press"][i] = rest
    K["blink"][:] = 0
    np.savez(out / "tracks.npz", **K)
    (out / "frames.json").write_text(json.dumps({"dress": 0, "lower": 0, "settle": 0, "talk": 0, "total": len(pick)}))
    S = np.load(shapes)
    m = json.loads(str(S["marks"]))
    lift = {k: float(S[k][m["up"]][2] - S[k][m["low"]][2]) * 1000 for k in S.files if k not in ("warm", "marks")}
    print("唇のすき間mm", {n: [round(sum(K["face_" + k][i + j] * x for k, x in lift.items() if "face_" + k in K), 1) for j in (0, len(LOOK))] for i, n in enumerate(LOOK)})
    print("唇を閉じる音で残るすき間mm", {n: round(sum(v.get(k, 0) * x for k, x in lift.items()) + 0.45 * lift["press"], 2) for n, v in LOOK.items()})


if __name__ == "__main__":
    main()
