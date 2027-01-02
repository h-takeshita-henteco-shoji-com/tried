"""村の配置と寸法(#282)。ほかのプログラムは、ここから位置と高さを読む。単位はm。右が x、奥が y、上が z。原点は、村の道の手前。

python plan.py : 3人が梨、布、相手を見る角度を表示する。
"""

import numpy as np

ROAD = 1.8  # 村の道の幅。春日井市の郷土誌の「主な道は6尺以上」に合わせた
RIDGE, DROP = 0.45, 0.30  # 畦の上の幅と、田の面までの高さ。資料がなく、推定
TREE = np.array([6.2, 33.0])  # 梨の木の根元
GREEN = (7.6, 31.8, 6.0, 4.6)  # 木の下の草地の中心(x, y)と、左右・前後の半径
TRUNK = 0.76  # 根元の直径。月潟の古木の根元の周囲2.4mに合わせた
TALL = 5.0  # 木の高さ。推定
PEARS = np.array([[9.55, 31.75, 2.30], [9.95, 31.55, 2.36], [10.35, 31.72, 2.28]])  # 3つの実の中心。手を伸ばしても届かない高さにする
CLOTH = (1.2, 0.95)  # 布の幅と、持つ高さ
STEP = 0.55  # 1歩の長さ
PEOPLE = {  # 背の高さ、目の高さ
    "sayo": (1.52, 1.418),
    "kinu": (1.52, 1.418),
    "mosaku": (1.60, 1.489),
}
HOUSES = [(-27, 88, 11, 7, 14), (-13, 101, 13, 8, -6), (11, 95, 10, 6.5, 10), (27, 109, 14, 8, -14), (-43, 104, 10, 6.5, 24), (6, 124, 12, 7.5, 4), (44, 92, 9, 6, -30)]  # x, y, 間口, 奥行き, 向き(度)


def noise(x, y, scale, seed=0):
    """なめらかな乱れ(-1〜1)。格子の乱数を、なめらかにつなぐ"""
    x, y = np.asarray(x, float) / scale, np.asarray(y, float) / scale
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)

    def pick(a, b):
        h = (a * 374761393 + b * 668265263 + seed * 2147483647) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((h ^ (h >> 16)) & 0xFFFF) / 32767.5 - 1

    return (pick(i, j) * (1 - u) + pick(i + 1, j) * u) * (1 - v) + (pick(i, j + 1) * (1 - u) + pick(i + 1, j + 1) * u) * v


def road(y):
    """道の中心の x"""
    y = np.asarray(y, float)
    return 1.6 * np.sin((y + 6) / 26) - 0.045 * np.clip(y - 45, 0, None)


smooth = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
CUT_X = np.array([-70, -55, -41, -29, -17, -6, 5, 16.5, 27, 40, 54, 70.0])  # 田を区切る線。曲げて使う
CUT_Y = np.array([-22, -6, 8, 21, 39, 53, 68, 79.0])


def ground(x, y):
    """高さと、区分(0 田、1 畦と草地、2 道、3 屋敷と山すそ)と、田の番号を返す"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    bx = x + 2.6 * noise(x, y, 23, 1) + 0.5 * noise(x, y, 7, 2)
    by = y + 2.2 * noise(x, y, 27, 3) + 0.5 * noise(x, y, 6, 4) + 0.10 * x
    row = np.searchsorted(CUT_Y, by)
    bx = bx + 5.0 * noise(row * 5.7, row * 2.3, 1.0, 12)  # 段ごとに縦の境をずらす。昔の田は、境がそろっていない
    gap = np.minimum(np.abs(bx[..., None] - CUT_X).min(-1), np.abs(by[..., None] - CUT_Y).min(-1))  # 田の境の線までの距離
    cell = np.searchsorted(CUT_X, bx) * 20 + row
    level = 0.10 * noise(cell * 7.3, cell * 3.1, 1.0, 5)  # 田ごとの高さの違い
    off = np.abs(x - road(y))
    green = np.hypot((x - GREEN[0]) / GREEN[2], (y - GREEN[1]) / GREEN[3])
    bank = np.minimum.reduce([gap - RIDGE / 2, off - (ROAD / 2 + 0.55), (green - 1) * 4.5, 80 + 3 * noise(x, y, 18, 6) - y, 72 - np.abs(x)])  # 0より小さい所は、田ではない
    low = smooth(bank, 0.0, 0.35)
    z = (1 - low) * 0.0 + low * (level - DROP)
    z = z + (1 - low) * 0.03 * noise(x, y, 1.3, 7)
    z = z + 0.10 * (1 - smooth(green, 0.55, 1.15))  # 木の下は少し高い
    z = z - 0.05 * (1 - smooth(off, 0.35, ROAD / 2 + 0.1))  # 道は踏まれて少しくぼむ
    z = z + 0.5 * smooth(y, 78, 92)  # 屋敷は一段高い
    far = np.maximum(smooth(y, 150, 420), smooth(np.abs(x), 130, 380) * 0.8)
    hill = 62 + 30 * noise(x, y, 170, 8) + 16 * noise(x, y, 70, 9) + 6 * noise(x, y, 28, 10)
    z = z + far * hill
    kind = np.where(bank > 0.12, 0, 1)
    kind = np.where((off < ROAD / 2 + 0.06 * noise(x, y, 0.9, 11)) & (y < 126), 2, kind)
    kind = np.where((y > 80) | (np.abs(x) > 74), np.where(kind == 2, 2, 3), kind)
    return z, kind, cell


def surface(x, y):
    """地面の高さに、踏まれた道の細かいでこぼこを足したもの。近くの地面と、その上に置く物に使う"""
    off = np.abs(np.asarray(x) - road(y))
    on = 1 - smooth(off, 0.5, 1.2)
    return ground(x, y)[0] + on * (0.018 * noise(x, y, 0.45, 50) + 0.010 * noise(x, y, 0.17, 51)) - 0.02 * on * smooth(0.35 - np.abs(off - 0.1), 0, 0.3)


PEAR = PEARS.mean(0)
# 12番: 布が梨から2歩ずれている。14番: 布が梨の真下にある。きぬが左、茂作が右。さよは左手前に離れる
def stand(shift):
    c = PEAR[:2] + [0, -shift * STEP]
    half = CLOTH[0] / 2 + 0.28  # 布の端から体の中心まで
    return {"kinu": (c[0] - half, c[1]), "mosaku": (c[0] + half, c[1]), "sayo": (c[0] - 2.5, c[1] - 0.9)}


def view(a, b, at):
    """a の目から点 b を見る向き。左右の方位(度。奥が0、右が正)と、上向きの角度(度)"""
    eye = np.array([*at[a], ground(*at[a])[0] + PEOPLE[a][1]])
    d = np.asarray(b, float) - eye
    return np.degrees(np.arctan2(d[0], d[1])), np.degrees(np.arctan2(d[2], np.hypot(d[0], d[1])))


if __name__ == "__main__":
    for name, shift in (("12番(布が2歩ずれている)", 2), ("14番(布が梨の真下)", 0)):
        at = stand(shift)
        print(name, {k: tuple(round(float(q), 2) for q in v) for k, v in at.items()})
        centre = [*(np.add(at["kinu"], at["mosaku"]) / 2), 0]
        centre[2] = float(ground(*centre[:2])[0]) + CLOTH[1]
        for w in PEOPLE:
            out = [f"梨 上{view(w, p, at)[1]:.0f}" for p in PEARS]
            print(" ", w, " ".join(out), f"| 布 上{view(w, centre, at)[1]:.0f}", "| 梨への左右の差(布の向きから)", round(float((view(w, PEAR, at)[0] - view(w, centre, at)[0] + 180) % 360 - 180)))
    for w, (tall, _) in PEOPLE.items():
        print(w, "手を伸ばして届く高さ(身長の1.25倍)", round(tall * 1.25, 2), "一番低い実の下端", round(float(PEARS[:, 2].min() - 0.045 - ground(*PEAR[:2])[0]), 2))
