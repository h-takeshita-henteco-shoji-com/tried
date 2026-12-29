"""つまみを動かして声の要素を調整し、狙う声を決める画面(#280)。このMacの中だけで動く。

使い方: uv run --managed-python --no-project --python 3.12 --with pyworld --with soundfile --with scipy --with praat-parselmouth --with 'setuptools<81' \\
        python elements_studio.py 声のフォルダ(cast, timbre, zunda がある所) 保存先のファイル [ポート]
http://127.0.0.1:8931/ を開く。「候補に残す」を押すと、値が保存先(JSON)に書かれる。加工の計算は elements.py と同じ。
"""

import io
import json
import sys
import threading
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from elements import analyse, level, render  # noqa: E402
from measure import measure  # noqa: E402

SOURCE, SAVE = Path(sys.argv[1]), Path(sys.argv[2])
PORT = int(sys.argv[3]) if len(sys.argv) > 3 else 8931
LINES = {
    "sayo": [("cast/sayo-A-4.wav", "実家じゃ、このくらいの柱を一本、折りました"), ("cast/sayo-A-2.wav", "……この、一番下の")],
    "kinu": [("cast/kinu-C-3.wav", "そりゃ新吉のだ。持ち主によく似て、腹が減る"), ("cast/kinu-C-1.wav", "おや。今のは、どの椀だい")],
}
# 値の名前: (画面の名前, 左端の意味, 右端の意味, 最小, 最大, 刻み, 変えない値, 骨格か)
KNOBS = {
    "semitone": ("高さ", "低い", "高い", -10, 10, 0.5, 0, 1),
    "formant": ("のどの長さ", "長い(太い)", "短い(細い)", 0.8, 1.25, 0.01, 1, 1),
    "nasal": ("鼻への抜け", "なし", "強い", 0, 1, 0.05, 0, 1),
    "rough": ("震えの乱れ(ガラガラ)", "なし", "強い", 0, 0.8, 0.02, 0, 0),
    "bright": ("響きの明るさ", "こもる", "明るい", -0.6, 0.6, 0.05, 0, 0),
    "tense": ("声帯の張り", "なし", "強い", 0, 1, 0.02, 0, 0),
    "breath": ("息の漏れ", "なし", "強い", 0, 0.6, 0.05, 0, 0),
    "tremor": ("声の震え", "なし", "強い", 0, 0.6, 0.05, 0, 0),
}
# 出発点。脚本の人柄から決めた案で、耳では確かめていない
START = {
    "sayo": [("小柄で細い声", {"semitone": 2, "formant": 1.1, "nasal": 0.15}), ("低めで太い声", {"semitone": -3, "formant": 0.92, "rough": 0.06}), ("のんびりした鼻声", {"semitone": -0.5, "formant": 1.0, "nasal": 0.65}), ("ずんだもんに近づけた値", {"semitone": 9.5, "formant": 1.18, "bright": -0.15, "tense": 1.0, "breath": 0.25})],
    "kinu": [("どっしりした声", {"semitone": -3, "formant": 0.88, "nasal": 0.15, "rough": 0.1}), ("口うるさい声", {"semitone": 2, "formant": 1.06, "nasal": 0.55, "bright": 0.15, "tense": 0.08}), ("枯れた声", {"semitone": -1, "formant": 1.03, "rough": 0.14, "breath": 0.15, "tremor": 0.15})],
}
# 目標の声。AIで作った架空の人と、使う条件が公開されているずんだもんだけを置く(同意のない実在の人の声は置かない)
GOALS = [("ガラガラ声の人(架空)", "timbre/anchor-kinu-11-3.wav"), ("少年のような声の人(架空)", "timbre/sayo-15-4.wav"), ("鈴のような声の人(架空)", "timbre/sayo-11-4.wav"), ("太く低い声の人(架空)", "timbre/sayo-17-4.wav"), ("VOICEVOX:ずんだもん", "zunda/zunda-4.wav")]
lock = threading.Lock()


@lru_cache(None)
def parts(name):
    x, rate = sf.read(SOURCE / name)
    x = (x if x.ndim == 1 else x.mean(1)).astype(np.float64)
    return analyse(x, rate), rate


@lru_cache(400)
def voice(who, line, values):
    name = LINES[who][line][0]
    with lock:
        p, rate = parts(name)
        y = level(render(p, rate, **dict(values)))
    f = io.BytesIO()
    sf.write(f, y, rate, format="WAV", subtype="PCM_16")
    return f.getvalue()


@lru_cache(400)
def numbers(who, line, values):
    y, rate = sf.read(io.BytesIO(voice(who, line, values)))
    return measure(y, rate)


@lru_cache(None)
def goal(i):
    x, rate = sf.read(SOURCE / GOALS[i][1])
    y = level((x if x.ndim == 1 else x.mean(1)).astype(np.float64))
    f = io.BytesIO()
    sf.write(f, y, rate, format="WAV", subtype="PCM_16")
    return f.getvalue(), measure(y, rate)


def clean(query):
    """画面から来た値を、決めた範囲に収める"""
    out = {}
    for k, (_, _, _, low, high, _, neutral, _) in KNOBS.items():
        v = min(high, max(low, float(query.get(k, neutral))))
        if v != neutral:
            out[k] = v
    return out


PAGE = (Path(__file__).resolve().parent / "elements_studio.html").read_text()


class Handler(BaseHTTPRequestHandler):
    def reply(self, body, kind, code=200):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        q = dict(parse_qsl(url.query))
        if url.path == "/":
            data = {"knobs": KNOBS, "start": START, "goals": [g[0] for g in GOALS], "lines": {w: [t for _, t in v] for w, v in LINES.items()}, "kept": json.loads(SAVE.read_text()) if SAVE.exists() else []}
            return self.reply(PAGE.replace("__DATA__", json.dumps(data, ensure_ascii=False)).encode(), "text/html; charset=utf-8")
        if url.path == "/voice.wav" and q.get("who") in LINES and q.get("line") in ("0", "1"):
            return self.reply(voice(q["who"], int(q["line"]), tuple(sorted(clean(q).items()))), "audio/wav")
        if url.path == "/numbers" and q.get("who") in LINES and q.get("line") in ("0", "1"):
            want = goal(int(q["goal"]) % len(GOALS))[1]
            have = numbers(q["who"], int(q["line"]), tuple(sorted(clean(q).items())))
            return self.reply(json.dumps({"have": have, "want": want}).encode(), "application/json")
        if url.path == "/goal.wav":
            return self.reply(goal(int(q["i"]) % len(GOALS))[0], "audio/wav")
        self.reply(b"", "text/plain", 404)

    def do_POST(self):
        # ほかのサイトの画面から書き込まれないよう、この画面からの送信だけを受ける
        if self.path != "/keep" or self.headers.get("Origin") != f"http://127.0.0.1:{PORT}":
            return self.reply(b"", "text/plain", 403)
        rows = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 100000)))
        kept = [{"who": r["who"], "name": str(r["name"])[:60], "values": clean(r["values"])} for r in rows if r.get("who") in LINES][:40]
        SAVE.write_text(json.dumps(kept, ensure_ascii=False, indent=1))
        self.reply(b"ok", "text/plain")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"http://127.0.0.1:{PORT}/", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
