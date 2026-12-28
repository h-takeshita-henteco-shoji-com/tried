"""L1: 描画 → 誤差計測 → 数値の修正 → 再生成 を繰り返す。渡された方向の輪郭だけを使う。"""

import time

import numpy as np
from scipy import ndimage

from body import SETS, iou, sampler, silhouette, vertices

MAX_ROUNDS = 30
SMALL = 1e-3  # 目的関数の減り方がこの割合未満の回が2回続いたら止める
GOAL = 95.0  # 使った方向すべてがこの一致率に達したら止める


def soften(mask):
    """小さなずれにも連続して反応するよう、4画素ごとに平均してぼかす。"""
    m = mask.reshape(200, 4, 135, 4).mean((1, 3))
    return np.concatenate([ndimage.gaussian_filter(m, s).ravel() for s in (1, 4)])


def fit(targets, kind, start, prior, log=None, max_rounds=MAX_ROUNDS):
    spec = SETS[kind]
    keys = list(spec)
    zero = np.array([spec[k][0] for k in keys], float)
    unit = np.array([spec[k][1] for k in keys], float)
    lo = (np.array([spec[k][2] for k in keys]) - zero) / unit
    hi = (np.array([spec[k][3] for k in keys]) - zero) / unit
    # 角度の事前の幅は広く取り、体形は標準偏差1とする。
    pw = np.array([0.3 if not k.startswith(("skel", "body")) else 1.0 for k in keys])
    z = np.array([(start.get(k, spec[k][0]) - spec[k][0]) / spec[k][1] for k in keys])
    want = {v: soften(m) for v, m in targets.items()}
    area = {v: soften(m) @ soften(m) for v, m in targets.items()}
    count = [0]
    S = sampler(vertices({k: zero[i] for i, k in enumerate(keys)}))

    def params(z):
        return {k: float(zero[i] + z[i] * unit[i]) for i, k in enumerate(keys)}

    def look(z):
        count[0] += 1
        v = vertices(params(z))
        masks = {a: silhouette(v, S, a) for a in targets}
        r = [(soften(masks[a]) - want[a]) / np.sqrt(area[a] * len(targets)) for a in targets]
        return np.concatenate(r), masks

    cost = lambda r, z: float(r @ r + prior * ((pw * z) ** 2).sum())
    t0 = time.time()
    r, masks = look(z)
    c = cost(r, z)
    mu = 1e-3
    rows = []

    def record(n):
        scores = {a: round(iou(masks[a], targets[a]), 2) for a in targets}
        rows.append({
            "round": n, "objective": c, "used_iou": scores,
            "generated": count[0], "seconds": round(time.time() - t0, 2),
            "params": params(z),
        })
        if log:
            log(rows[-1])
        return scores

    record(0)
    small = 0
    reason = "max_rounds"
    for n in range(1, max_rounds + 1):
        step = 0.25
        J = np.empty((len(r), len(z)))
        for i in range(len(z)):
            q = z.copy()
            q[i] += step if q[i] + step <= hi[i] else -step
            J[:, i] = (look(q)[0] - r) / (q[i] - z[i])
        A = J.T @ J + prior * np.diag(pw**2)
        b = J.T @ r + prior * pw**2 * z
        old = c
        for _ in range(6):
            d = -np.linalg.solve(A + mu * np.diag(np.diag(A) + 1e-9), b)
            q = np.clip(z + np.clip(d, -2, 2), lo, hi)
            r2, m2 = look(q)
            if cost(r2, q) < c:
                z, r, masks, c = q, r2, m2, cost(r2, q)
                mu = max(mu / 5, 1e-5)
                break
            mu *= 6
        else:
            reason = "no_better_step"
            record(n)
            break
        scores = record(n)
        if min(scores.values()) >= GOAL:
            reason = "goal"
            break
        small = small + 1 if (old - c) / old < SMALL else 0
        if small == 2:
            reason = "small_change"
            break
    return {"stop": reason, "rounds": rows}
