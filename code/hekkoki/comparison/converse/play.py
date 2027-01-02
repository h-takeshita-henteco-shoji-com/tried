"""会話の時刻表を作る(#281)。視線、うなずき、まばたき、表情、口の動きを、人物ごとにコマの値にする。GNM環境で実行する。

python play.py 会話のフォルダ 出力先 視線の版 うなずきの版 [場面の名前]
- 会話のフォルダ: align/pitch.json、align/phones.json、mouth-人物/、nods.json(nod.py の出力)があるフォルダ
- 視線の版: fixed(ずっと相手を見る)、timing(研究で測った時刻の規則)、script(規則に、脚本の指示を重ねる)。場面に SCRIPT_名前 があれば、名前(小文字)でも選べる
- うなずきの版: none、maai(予測どおり)、few(要所だけ)
環境変数 C(第1回のキャッシュ)。出力は、人物ごとの tracks.npz、frames.json。続けて kimono/bow.py で首を、emotion/build.py join で呼吸と傾きを作る。

世界の座標(m)は、右が x、奥が y、上が z。人物は place(位置)と yaw(度。正で画面の右を向く)、scale(大きさの倍率)で置く。
"""

import importlib
import json
import os
import sys
from pathlib import Path

import numpy as np

FPS = 24
EYE = np.array([0.0, -0.088, 1.418])  # 両目の真ん中(人物の座標)
HELD = (0.0, 0.0)  # 着物を固定したコマの、腰の曲げと背の丸め。main で読む。体だけ丸めると着物を突き抜けるので、変えない
LIMIT = 32, 8, 32  # 目が頭に対して回る角度の上限(度。左右、上、下)。斜めに見るときは、楕円の内側に収める。上は、黒目が上まぶたに隠れない角度にする。場面に LIMIT があれば、それを使う
REST = 26  # 見続けるときの、目の左右の角度の上限(度)。これを超える分は頭を向ける
ease = lambda u: np.clip(u, 0, 1) ** 3 * (10 - 15 * np.clip(u, 0, 1) + 6 * np.clip(u, 0, 1) ** 2)  # 止まって、動いて、止まる


def spin(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def to_world(who, p, cast):
    c = cast[who]
    return spin(c["yaw"]) @ np.asarray(p, float) * c.get("scale", 1) + [*c["place"], 0]


def to_self(who, p, cast):
    c = cast[who]
    return (np.asarray(p, float) - [*c["place"], 0]) @ spin(c["yaw"]) / c.get("scale", 1)


def steps(T, keys, wait, length):
    """(時刻, 値) の並びを、時刻から wait 秒あとに動き出し、length 秒で移る動きにする。length は、変化の大きさから秒を返す関数でもよい"""
    out = np.repeat(np.atleast_1d(np.asarray(keys[0][1], float))[None], len(T), 0)
    for (_, a), (t, b) in zip(keys, keys[1:]):
        move = np.atleast_1d(np.asarray(b, float)) - np.atleast_1d(np.asarray(a, float))
        out = out + move * ease((T - t - wait) / (length(np.abs(move).max()) if callable(length) else length))[:, None]
    return out


def curve(T, keys):
    """(時刻, 値) の並びを、なめらかにつなぐ"""
    t, v = np.array([k[0] for k in keys], float), np.array([k[1] for k in keys], float)
    if len(t) == 1:
        return np.full(len(T), v[0])
    i = np.clip(np.searchsorted(t, T, side="right") - 1, 0, len(t) - 2)
    u = np.clip((T - t[i]) / (t[i + 1] - t[i]), 0, 1)
    return v[i] + (v[i + 1] - v[i]) * u * u * (3 - 2 * u)


def reach(target, yaw, pitch, limit):
    """見る点を、目が届く範囲に収める。頭が向き終わるまで、目は上限の角度で頭と一緒に動く"""
    y, p = np.radians(yaw), np.radians(pitch)
    eye = np.stack([0.1 * np.sin(y), 0.012 - 0.1 * np.cos(y), np.full(len(y), EYE[2])], 1)  # 頭の向きに合わせた、両目の真ん中
    d = target - eye
    far = np.linalg.norm(d, axis=1)
    side, down = np.arctan2(d[:, 0], -d[:, 1]), np.arctan2(-d[:, 2], np.hypot(d[:, 0], d[:, 1]))
    size = np.hypot((side - y) / np.radians(limit[0]), (down - p) / np.radians(np.where(down < p, limit[1], limit[2])))  # 1で上限
    over = size > 1
    a, b = y + (side - y) / np.maximum(size, 1), p + (down - p) / np.maximum(size, 1)
    near = eye + far[:, None] * np.stack([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), -np.sin(b)], 1)
    return np.where(over[:, None], near, target), over


def nodding(T, t, size, speed, times, up):
    """うなずき1回分の、頭の上下(度。下が正)。size は下げる角度(ラジアン)、speed は平均の速さ(ラジアン/秒)"""
    one = np.clip(2 * size / max(speed, 0.05), 0.35, 1.1)  # 1往復にかかる秒
    y = np.zeros(len(T))
    if up:  # 先に少し上げる
        y -= 0.30 * size * np.sin(np.pi * np.clip((T - t) / (one * 0.45), 0, 1)) ** 2
        t = t + one * 0.35
    for k in range(times):
        u = np.clip((T - t - k * one * 0.9) / one, 0, 1)
        y += size * 0.72**k * np.sin(np.pi * u**0.8) ** 2  # 下げるほうを、戻すほうより速くする
    return np.degrees(y)


def rule(S, who, cast):
    """研究で測った時刻の規則(Ho ほか 2015)。話し始めは目をそらし、0.7秒たってから相手を見る。話し終わりは相手を見ている"""
    keys = [(-1, S.partner(who, 0), 1.0)]
    for line in S.LINES:
        a, b = S.span[line["name"]]
        if line["who"] != who:
            keys.append((a - 0.05, ("eyes", line["who"]), 1.0))  # 聞き手は、話す人を見る
        elif b - a > 1.2:  # 一言だけの返事では、そらさない
            keys += [(a - 0.25, "aside", 0.6), (a + 0.70, ("eyes", S.partner(who, a)[1]), 1.0)]
            rest = S.rests[line["name"]]
            if b - a > 3 and rest and rest[0] - a > 1.3:  # 長い台詞では、切れ目で一度そらす
                keys += [(rest[0], "aside", 0.5), (rest[1] + 0.35, ("eyes", S.partner(who, b)[1]), 1.0)]
    return sorted(keys, key=lambda k: k[0])


def main():
    home, out, gaze, nods = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    global HELD
    held = np.load(Path(os.environ["C"]) / "talk/scene/tracks.npz")
    HELD = float(held["bend"][150]), float(held["curl"][150])
    S = importlib.import_module(sys.argv[5] if len(sys.argv) > 5 else "scene3")
    phones, high = json.loads((home / "align/phones.json").read_text()), json.loads((home / "align/pitch.json").read_text())
    S.span = {x["name"]: (x["at"] + phones[x["name"]][0][1], x["at"] + phones[x["name"]][-1][2]) for x in S.LINES}
    S.rests = {}
    for x in S.LINES:
        gaps = [(x["at"] + a[2], x["at"] + b[1]) for a, b in zip(phones[x["name"]], phones[x["name"]][1:]) if b[1] - a[2] > 0.3]
        S.rests[x["name"]] = max(gaps, key=lambda g: g[1] - g[0]) if gaps else None
    n = int(S.END * FPS)
    T = (np.arange(n) + 0.5) / FPS
    guess = json.loads((home / "nods.json").read_text()) if (home / "nods.json").exists() else {}
    report = {}
    for i, (who, c) in enumerate(S.CAST.items()):
        rng = np.random.default_rng(281 + i)
        if gaze == "fixed":
            keys = [(-1, S.partner(who, 0), 1.0)]
        elif gaze == "timing":
            keys = rule(S, who, S.CAST)
        else:
            keys = getattr(S, "SCRIPT_" + gaze.upper(), S.SCRIPT)[who]
        keys = [k for j, k in enumerate(keys) if j + 1 == len(keys) or keys[j + 1][0] > k[0]]

        def point(name):
            if isinstance(name, tuple):
                return to_self(who, to_world(name[1], EYE, S.CAST), S.CAST)
            return to_self(who, S.PLACES[name], S.CAST) if name in S.PLACES else np.asarray(c["own"][name], float)

        aim = [(t, point(p)) for t, p, _ in keys]
        target = steps(T, aim, 0.0, 0.10)
        # 頭: 見る向きのうち、10度までは目だけで見る。上下は半分だけ頭で見る。目より0.12秒遅れ、0.6秒かけて動く
        turn, last = [], np.zeros(2)
        for (t, p), (_, _, share) in zip(aim, keys):
            d = p - EYE
            side, down = np.degrees(np.arctan2(d[0], -d[1])), np.degrees(np.arctan2(-d[2], np.hypot(d[0], d[1])))
            want = np.array([np.sign(side) * max(abs(side) - 10, 0) * 0.9, down * 0.5])
            last = last + (want - last) * share if len(turn) else want
            if share > 0:
                last[0] = np.clip(last[0], side - REST, side + REST)
                last[1] = min(last[1], down + 7)  # 上を見るときは、目が上限に達しないように頭を上げる
            turn.append((t, last.copy()))
        head = steps(T, turn, 0.12, lambda size: max(0.6, size / 130))  # 78度より大きく向くときは、時間をかける
        yaw, pitch = head[:, 0], head[:, 1]
        roll = curve(T, c["roll"])
        blink = np.zeros(n)
        moves = [t for (t, a), (_, b) in zip(turn[1:], turn) if abs(a[0] - b[0]) > 12]  # 大きく向きを変えるときに、まばたきを重ねる
        every = np.cumsum(rng.uniform(2.2, 4.4, 20))
        for t in sorted([*moves, *[x for x in every if all(abs(x - m) > 0.9 for m in moves)]]):
            blink = np.maximum(blink, np.interp(T, [t - 0.05, t + 0.04, t + 0.08, t + 0.27], [0, 1, 1, 0]))
        F = {k: curve(T, v) for k, v in c["face"].items()}
        # 声: 口の形、声の高さに合わせた頭と眉
        clips = {q["name"]: q for q in json.loads((home / f"mouth-{who}/clips.json").read_text())}
        mouth = np.load(home / f"mouth-{who}/tracks.npz")
        for k in "AIUEO":
            F[k] = np.zeros(n)
        talking, lift = np.zeros(n), np.zeros(n)
        for x in S.LINES:
            if x["who"] != who:
                continue
            q = clips[x["name"]]
            first = int(round((x["at"] - q["pad"]) * FPS))
            a, b = max(first, 0), min(first + q["frames"], n)
            for k in (*"AIUEO", "press"):
                part = mouth["face_" + k][q["first"] + a - first : q["first"] + b - first]
                F[k][a:b] = np.maximum(F[k][a:b], part) if k != "press" else part
            p = np.array(high[x["name"]])
            near = np.abs(T[:, None] - p[:, 0][None] - x["at"]).min(1)
            tone = np.interp(T, p[:, 0] + x["at"], np.clip(p[:, 1], -7, 7)) * np.exp(-((near / 0.12) ** 2))
            lift += np.convolve(tone, [0.1, 0.2, 0.4, 0.2, 0.1], "same")
            s0, s1 = S.span[x["name"]]
            talking = np.maximum(talking, ((T > s0 - 0.2) & (T < s1 + 0.1)).astype(float))
        pitch = pitch - 0.55 * lift
        F["brow_up"] = np.clip(F.get("brow_up", 0) + 0.03 * lift, 0, 1.2)
        # うなずき
        listed = {"none": [], "maai": guess.get(who, []), "few": S.NODS[who]}[nods]
        for q in listed:
            pitch = pitch + nodding(T, q["t"], q["range"], q["speed"], q["times"], q["up"])
        drift = lambda size: size * sum(np.sin(2 * np.pi * (T * f + o)) for f, o in zip((0.31, 0.53, 0.83), rng.random(3))) / 2
        yaw, pitch, roll = yaw + drift(0.6), pitch + drift(0.4), roll + drift(0.4)
        small = np.zeros((n, 3))  # 見つめている間の、目のわずかな揺れ
        for t in np.arange(0.2, S.END, 0.55):
            small[T >= t] = rng.normal(0, [0.008, 0.004, 0.006])
        target = target + small * (np.linalg.norm(target - EYE, axis=1, keepdims=True) / 0.8)
        target, over = reach(target, yaw, pitch, getattr(S, "LIMIT", LIMIT))
        breath = 0.5 - 0.5 * np.cos(2 * np.pi * (T / c.get("breath", 3.6) + 0.37 * i))
        to = out / who
        to.mkdir(parents=True, exist_ok=True)
        np.savez(to / "tracks.npz", spread=np.zeros(n), bend=np.full(n, HELD[0]), curl=np.full(n, HELD[1]), yaw=yaw, pitch=pitch, roll=roll, target=target, blink=blink, lung=breath + curve(T, c.get("sigh", [(0, 0)])), shrug=np.zeros(n), lean=curve(T, c["lean"]), talking=talking, slim=c.get("slim", 1.0), **{"face_" + k: v for k, v in F.items()})
        (to / "frames.json").write_text(json.dumps({"dress": 0, "lower": 0, "settle": 0, "talk": 0, "total": n}))
        report[who] = {"頭の左右": [round(float(yaw.min()), 1), round(float(yaw.max()), 1)], "頭の上下": [round(float(pitch.min()), 1), round(float(pitch.max()), 1)], "うなずき": [q["t"] for q in listed], "目が上限に達したコマ": int(over.sum()), "視線": [(round(float(t), 2), p if isinstance(p, str) else p[1]) for t, p, _ in keys]}
    (out / "scene.json").write_text(json.dumps({"fps": FPS, "frames": n, "lines": S.LINES, "span": S.span, "report": report}, ensure_ascii=False, indent=1))
    print(json.dumps(report, ensure_ascii=False), "コマ", n)


if __name__ == "__main__":
    main()
