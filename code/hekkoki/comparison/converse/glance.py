"""目だけで見る場合と、首も動かす場合を見比べる(#327)。声はなし。play.py が読む。

さよが、手前の点を見た姿勢から、きぬへ目を移して戻す。きぬはさよを見ている。見る向きの差は約30度。
"""

from scene3 import CAST, PLACES, VIEWS, K, S, partner  # noqa: F401

END = 4.5
LIMIT = 50, 30, 38  # 目だけの版で、目をきぬに届かせる
LINES = []
PLACES = {**PLACES, "near": (0.55, -0.52, 1.40)}
turn = lambda share: {"sayo": [(-1, "near", 1.0), (1.0, K, share), (3.0, "near", share)], "kinu": [(-1, S, 1.0)]}
SCRIPT_EYES, SCRIPT_HEAD = turn(0.0), turn(1.0)
SCRIPT = SCRIPT_HEAD
NODS = {"sayo": [], "kinu": []}
for who in CAST:
    CAST[who] = {**CAST[who], "face": {"blush": [(0, 0.35)], "brow_worry": [(0, 0.15)]}, "roll": [(0, 0)], "lean": [(0, 1)], "sigh": [(0, 0)]}
