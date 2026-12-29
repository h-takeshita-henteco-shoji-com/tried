"""声の要素を Praat で測り、measure.json に書く(#280)。

使い方: uv run --no-project --python 3.12 --with praat-parselmouth --with numpy python measure.py wav のフォルダ
f0 高さ(Hz)、hnr 濁りの少なさ(dB)、h1h2 1番目と2番目の倍音の差(dB)、tilt 倍音が1オクターブ上がるごとの弱まり(dB)、vtl 響きから見積もったのどの長さ(cm。目安)
"""

import json
import sys
from pathlib import Path

import numpy as np
import parselmouth


def measure(source, rate=None):
    """wav の場所か、音の並びと1秒あたりの数を渡す"""
    s = parselmouth.Sound(str(source)) if rate is None else parselmouth.Sound(source, rate)
    s = s.convert_to_mono().resample(16000)
    f = s.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=800).selected_array["frequency"]
    f = f[f > 0]
    low, high = max(50, 0.7 * np.percentile(f, 25)), min(900, 1.6 * np.percentile(f, 75))
    p = s.to_pitch_ac(time_step=0.01, pitch_floor=low, pitch_ceiling=high)
    f, t = p.selected_array["frequency"], p.xs()
    t, f = t[f > 0], f[f > 0]
    h = s.to_harmonicity_cc(time_step=0.01, minimum_pitch=low)
    h = np.array([h.get_value(x) or np.nan for x in t], float)
    fm = s.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5000)
    gap = [(fm.get_value_at_time(4, x) - fm.get_value_at_time(1, x)) / 3 for x in t]
    x, first, slope = s.values[0], [], []
    for time, pitch in zip(t[::2], f[::2]):
        i = int(time * 16000)
        w = x[max(0, i - 512) : i + 512]
        if len(w) < 1024:
            continue
        spec, axis = 20 * np.log10(np.abs(np.fft.rfft(w * np.hanning(1024), 8192)) + 1e-9), np.fft.rfftfreq(8192, 1 / 16000)
        n = np.arange(1, int(3500 / pitch) + 1)
        amp = [spec[(axis > pitch * (k - 0.1)) & (axis < pitch * (k + 0.1))].max() for k in n]
        first.append(amp[0] - amp[1])
        slope.append(np.polyfit(np.log2(n), amp, 1)[0])
    return {"f0": float(np.median(f)), "hnr": float(np.nanmean(h[h > -100])), "h1h2": float(np.median(first)), "tilt": float(np.median(slope)), "vtl": float(35000 / 2 / np.nanmedian(gap))}


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    out = {p.stem: measure(p) for p in sorted(folder.glob("*.wav"))}
    (folder / "measure.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print(f"{k:<16}", " ".join(f"{a} {b:6.1f}" for a, b in v.items()))
