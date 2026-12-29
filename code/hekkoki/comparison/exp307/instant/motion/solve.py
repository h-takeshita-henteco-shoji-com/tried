from model import *
from functools import lru_cache


def fit(fun, x0, n=22):
    def jac(x):
        r = fun(x)
        return np.stack(
            [(fun(x + h) - r) / 0.001 for h in np.eye(len(x)) * 0.001], axis=1
        )

    return least_squares(fun, x0, jac=jac, max_nfev=n, ftol=1e-5).x


@lru_cache(None)
def aim(i, position, forward, across):
    p = rest.copy()
    sl = slice(33 + 10 * i, 40 + 10 * i)
    s = i * 2 - 1
    ref = np.array([0.0, -0.48, 0.15, 1.2, 0.12, 0, 0])
    target = unit(np.array(forward))
    axis = unit(np.array(across) - np.dot(across, target) * target)

    def cost(a):
        p[sl] = a
        j = points(p)
        w = j[41 + 21 * i]
        f = unit(j[32 + 21 * i] - w)
        up = j[28 + 21 * i] - j[40 + 21 * i]
        up = unit(up - f * (up @ f))
        return np.r_[
            w - position,
            72 * (f - target),
            56 * (up - axis),
            3 * (a - ref),
            15 * min(0, a[3]),
            10 * max(0, a[3] - 2.25),
            0.04 * (j[8 - i, 0] - s * 230),
        ]

    return fit(cost, ref)


def arm(p, i, pos, fwd, axis, t=1):
    sl = slice(33 + 10 * i, 40 + 10 * i)
    p[sl] = (1 - t) * rest[sl] + t * aim(i, tuple(pos), tuple(fwd), tuple(axis))


@lru_cache(None)
def step(i, rise, advance):
    p = rest.copy()
    idx = [51 + i * 9, 52 + i * 9, 53 + i * 9, 55 + i * 9]
    ankle = 14 - i
    toe = 18 - 3 * i
    heel = 20 - 3 * i
    goal = j0[ankle] + [0, rise, advance]

    def cost(a):
        p[idx] = a
        j = points(p)
        return np.r_[
            j[ankle] - goal, (j[toe, 1] - j[heel, 1]) - (j0[toe, 1] - j0[heel, 1])
        ]

    return fit(cost, [0.11, -0.51 - advance / 700, 0.84, -0.36 + advance / 700], 10)


def walk(p, t, arms=True):
    drop = 54 + 13 * np.cos(4 * np.pi * t)
    for i in [0, 1]:
        f = (t + 0.5 * i) % 1
        u = max(0, f * 2 - 1)
        advance = 235 - 940 * f + 940 * u * u * (3 - 2 * u)
        p[np.array([51, 52, 53, 55]) + 9 * i] = step(
            i, drop + 88 * np.sin(np.pi * u) ** 2, advance
        )
        if arms:
            p[35 + i * 10] -= 0.42 * np.cos(f * 2 * np.pi)
    return np.array([0, -drop, 940 * t - 470])
