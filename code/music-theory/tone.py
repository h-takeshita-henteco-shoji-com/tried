"""周波数を直接指定して WAV を作る道具(#189)。

MIDI と MuseScore は平均律が前提なので、ピタゴラス音律、シュルティ、ガムランなど
平均律から外れた音の高さは、ここで正弦波を合成して聴き比べる。

使い方:
    from tone import write_wav, cents_to_ratio
    write_wav("assets/pyth.wav", [(261.63, 0.5), (261.63 * 9 / 8, 0.5)])
    write_wav("assets/chord.wav", [([261.63, 261.63 * 3 / 2], 2.0)])  # 同時に鳴らす
"""
from __future__ import annotations

import wave

import numpy as np

RATE = 44100
HARMONICS = (1, 2, 3, 4, 5, 6)


def cents_to_ratio(cents: float) -> float:
    """セント(半音=100)を周波数の比に直す。"""
    return 2 ** (cents / 1200)


def _note(freqs, sec: float) -> np.ndarray:
    t = np.arange(int(RATE * sec)) / RATE
    freqs = freqs if isinstance(freqs, (list, tuple)) else [freqs]
    # 倍音を足して、純正と平均律のうなりを聴き取りやすくする。
    # 長3度のうなりは、下の音の5倍音と上の音の4倍音のずれで起きるので、6倍音まで足す(#190)
    y = sum(sum(np.sin(2 * np.pi * f * k * t) / k ** 1.5 for k in HARMONICS) for f in freqs)
    env = np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.05)  # 立ち上がりと終わりのクリック音を消す
    return y * env / max(len(freqs), 1)


def write_wav(path: str, notes, gain: float = 0.3) -> str:
    """notes は (周波数 または 周波数のリスト, 秒) の並び。休符は周波数に [] を渡す。"""
    return _save(path, np.concatenate([_note(f, sec) for f, sec in notes]), gain)


def write_events(path: str, events, gain: float = 0.3) -> str:
    """events は (始まりの秒, 周波数, 長さの秒, 音量) の並び。右手と左手のように、重なる声部を鳴らすとき使う(#191)。"""
    end = max(s + d for s, _, d, _ in events) + 0.5
    y = np.zeros(int(end * RATE))
    for start, f, sec, vol in events:
        x = _note(f, sec) * vol
        i = int(start * RATE)
        y[i:i + len(x)] += x
    return _save(path, y, gain)


def _save(path: str, y: np.ndarray, gain: float) -> str:
    y = y / (np.abs(y).max() or 1) * gain
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes((y * 32767).astype(np.int16).tobytes())
    return path
