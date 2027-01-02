"""python express.py 目を直した体.npz 出力.npz : 顔の点を何mm動かすかから、表情の形を求める。GNM環境で実行する。

出力は、表情ごとの体の点の移動量(m)と、頬の赤みの濃さ。
"""

import json
import sys
from pathlib import Path

import numpy as np

here = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(here / "exp405")]
import body

g, N = body.g, body.NAMES
v = np.load(sys.argv[1])["v"] * 1000
size = 1.5 / np.ptp(np.asarray(g()[:, 1]))  # 体の縮尺。表情の移動量もそろえる
B = np.asarray(g.expression_basis, float)[:, :, [0, 2, 1]] * [1, -1, 1] * size * 1000  # 数値, 点, 3 (mm)
skin = np.flatnonzero(g.vertex_group_mask("skin"))
lips = {k: np.flatnonzero(g.vertex_group_mask(k)) for k in ("upper_lip", "lower_lip")}
at = lambda p, mask=skin: int(mask[np.linalg.norm(v[mask] - p, axis=1).argmin()])
P = {}
for s, w in ((1, "L"), (-1, "R")):
    for name, p in dict(brow_in=(12, -105, 1437), brow_mid=(27, -102, 1443), brow_out=(43, -93, 1438), lid_up=(28, -103, 1423.5), lid_low=(28, -101, 1409), eye_in=(16, -100, 1415), eye_out=(41, -92, 1416), cheek=(38, -95, 1392), corner=(22, -102, 1362), nose=(14, -112, 1390), fold=(30, -100, 1375)).items():
        P[name + w] = at(np.array([p[0] * s, p[1], p[2]]))
P["up"] = at((0, -116, 1368), lips["upper_lip"])
P["low"] = at((0, -114, 1360), lips["lower_lip"])
for s, w in ((1, "L"), (-1, "R")):  # 唇の中央と口角の間
    P["upq" + w] = at((s * 12, -111, 1365.5), lips["upper_lip"])
    P["lowq" + w] = at((s * 12, -110, 1360.5), lips["lower_lip"])
P["jaw"] = at((0, -103, 1340))
P["brow_c"] = at((0, -105, 1436))
P["fore"] = at((0, -98, 1458))
if len(sys.argv) > 3:  # ほかの人物では、さよで決めた点の番号を使う。面の並びが同じなので、同じ部位を指す
    P = {k: int(i) for k, i in json.loads(str(np.load(sys.argv[3])["marks"])).items()}
HOLD_EYE = ["lid_up", "lid_low", "eye_in", "eye_out"]
HOLD_LOW = ["cheek", "corner", "nose", "fold"]
Z, X, Y = 2, 0, 1
# 表情: {点: {軸: mm}}。左右の点は L、R を付けずに書く。x は外側が正。書かない軸は自由にする
SHAPES = {
    "brow_worry": (dict(brow_in={Z: 5.0, X: -0.8}, brow_mid={Z: 1.6}, brow_out={Z: -1.6}), HOLD_EYE + HOLD_LOW, ["up", "low", "jaw"]),
    "brow_up": (dict(brow_in={Z: 4.5}, brow_mid={Z: 5.5}, brow_out={Z: 4.0}, lid_up={Z: 1.6}), ["lid_low", "eye_in", "eye_out"] + HOLD_LOW, ["up", "low", "jaw"]),
    "brow_down": (dict(brow_in={Z: -3.5, X: -1.8}, brow_mid={Z: -2.2}, brow_out={Z: 0.3}), HOLD_EYE + HOLD_LOW, ["up", "low", "jaw"]),
    "smile": (dict(corner={Z: 4.0, X: 4.4, Y: 1.4}, cheek={Z: 2.4}, fold={Z: 1.4, X: 1.2}, upq={Z: 1.5, X: 1.8, Y: 0.5}, lowq={Z: 1.9, X: 1.8, Y: 0.5}), ["brow_in", "brow_mid", "brow_out", "lid_up", "eye_in", "eye_out", "nose"], ["jaw"]),
    "squint": (dict(lid_low={Z: 2.6}, cheek={Z: 1.8}), ["brow_in", "brow_mid", "brow_out", "corner", "nose", "eye_in"], ["up", "low", "jaw"]),
    "wide": (dict(lid_up={Z: 2.6}, lid_low={Z: -0.5}), ["brow_in", "brow_mid", "brow_out", "eye_in", "eye_out"] + HOLD_LOW, ["up", "low", "jaw"]),  # 目を見開く
    "stretch": (dict(corner={X: 4.2, Z: 0.3, Y: 1.2}, upq={X: 1.6, Z: 0.1}, lowq={X: 1.8, Z: 0.0}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, ["jaw"]),  # 口角を真横に引く。下げると、への字に見える
    "clench": (dict(corner={Z: 0.4, X: 0.6}), ["brow_in", "brow_mid", "brow_out", "nose", "cheek"] + HOLD_EYE, []),  # 口角を下げずに、唇を固く結ぶ
    "sad": (dict(corner={Z: -4.2, X: 0.8, Y: 0.6}, upq={Z: -0.8}, lowq={Z: -0.6}), ["brow_in", "brow_mid", "brow_out", "nose", "cheek"] + HOLD_EYE, []),  # 口角を下げ、あごで下唇を押し上げる(#279)
    "wince": (dict(nose={Z: 2.6}, cheek={Z: 2.2}, fold={Z: 1.6}, lid_low={Z: 1.6}, upq={Z: 1.0}), ["brow_mid", "brow_out", "eye_in", "eye_out"], ["low", "jaw"]),  # 鼻にしわを寄せ、頬を上げる(#279)
    "press": (dict(corner={Z: -0.8, X: 0.8}), ["brow_in", "brow_mid", "brow_out", "nose", "cheek"] + HOLD_EYE, []),
    "A": (dict(corner={X: -0.6, Z: -1.5}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, []),
    "I": (dict(corner={X: 3.0, Z: 0.4}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, []),
    "U": (dict(corner={X: -4.2, Y: -1.6}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, []),
    "E": (dict(corner={X: 1.8, Z: -0.4}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, []),
    "O": (dict(corner={X: -3.4, Y: -1.2, Z: -0.6}), ["brow_in", "brow_mid", "brow_out", "nose"] + HOLD_EYE, []),
}
CENTER = {"brow_worry": {"brow_c": {Z: 3.2}, "fore": {Z: 0.8}}, "brow_up": {"brow_c": {Z: 3.6}, "fore": {Z: 1.5}}, "brow_down": {"brow_c": {Z: -2.6}},
          "smile": {"up": {Z: 0.3}, "low": {Z: 0.7}}, "stretch": {"up": {Z: 0.0}, "low": {Z: 0.0}}, "clench": {"up": {Z: -1.5, Y: 1.0}, "low": {Z: 1.5, Y: 1.0}, "jaw": {Z: 0.6}}, "sad": {"up": {Z: 0.4}, "low": {Z: 1.2, Y: -0.8}, "jaw": {Z: 2.2}}, "press": {"up": {Z: -1.4, Y: 0.8}, "low": {Z: 1.4, Y: 0.8}, "jaw": {Z: 0.6}},
          "A": {"up": {Z: 1.2}, "low": {Z: -11.0}, "jaw": {Z: -11.0}}, "I": {"up": {Z: 1.0}, "low": {Z: -3.6}, "jaw": {Z: -2.4}}, "U": {"up": {Z: 0.2, Y: -3.2}, "low": {Z: -2.6, Y: -3.2}, "jaw": {Z: -2.0}},
          "E": {"up": {Z: 1.2}, "low": {Z: -6.2}, "jaw": {Z: -5.0}}, "O": {"up": {Z: 0.6, Y: -2.4}, "low": {Z: -7.0, Y: -2.2}, "jaw": {Z: -7.0}}}
out, report = {}, {}
for name, (move, hold, still) in SHAPES.items():
    rows, want, marks = [], [], []

    def ask(i, axis, mm, strong=1.0):
        rows.append(B[:, i, axis] * strong)
        want.append(mm * strong)

    for k, d in move.items():
        for s, w in ((1, "L"), (-1, "R")):
            for axis, mm in d.items():
                ask(P[k + w], axis, mm * (s if axis == X else 1), 2)
                marks.append((P[k + w], axis, mm * (s if axis == X else 1)))
    for k, d in CENTER.get(name, {}).items():
        for axis, mm in d.items():
            ask(P[k], axis, mm, 2)
            marks.append((P[k], axis, mm))
    for k in hold:
        for w in "LR":
            for axis in (X, Y, Z):
                ask(P[k + w], axis, 0.0)
    for k in still:
        for axis in (X, Y, Z):
            ask(P[k], axis, 0.0)
    if name in ("U", "O", "A", "I", "E", "press", "stretch", "clench", "sad"):  # 左右の対称を保つ
        for k in ("up", "low", "jaw"):
            ask(P[k], X, 0.0)
    M, y = np.array(rows), np.array(want)
    c = M.T @ np.linalg.solve(M @ M.T + np.eye(len(y)) * 0.25, y)
    d = np.einsum("e,evd->vd", c, B)
    out[name] = (d / 1000).astype("f4")
    miss = max(abs(d[i, a] - mm) for i, a, mm in marks)
    keep = max(np.linalg.norm(d[P[k + w]]) for k in hold for w in "LR")
    report[name] = {"目標とのずれ最大mm": round(float(miss), 2), "動かさない点の動き最大mm": round(float(keep), 2), "数値の最大": round(float(abs(c).max()), 2), "最大の動きmm": round(float(np.linalg.norm(d, axis=1).max()), 1)}
    print(name, report[name])
# 頬と鼻先の赤み
warm = np.zeros(len(v))
for p, r, k in (((44, -88, 1388), 21, 1.0), ((-44, -88, 1388), 21, 1.0), ((0, -121, 1390), 11, 0.9), ((0, -108, 1343), 12, 0.25)):
    warm = np.maximum(warm, k * np.exp(-0.5 * (np.linalg.norm(v - p, axis=1) / r) ** 2 * 1.6))
warm[~g.vertex_group_mask("skin")] = 0
np.savez_compressed(sys.argv[2], warm=warm.astype("f4"), marks=json.dumps(P), **out)
Path(sys.argv[2]).with_suffix(".json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
