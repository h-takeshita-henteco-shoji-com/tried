"""仮の台詞を合成し、話者ごとに発声の強さを記録する。"""

import wave

import numpy as np
import pyopenjtalk

fps = 12
track = np.zeros(8 * 48000)
mouths = np.zeros((96, 2))
for who, start, line, pitch in [
    (0, 12, "おっかさん、柱につかまって。", 1),
    (1, 46, "この柱で、いいかい？", -4),
]:
    signal, rate = pyopenjtalk.tts(line, half_tone=pitch)
    assert rate == 48000
    signal = signal / max(abs(signal)) * 26000
    offset = start * 4000
    print(who, len(signal) / rate)
    assert offset + len(signal) < (46 if not who else 75) * 4000
    track[offset : offset + len(signal)] = signal
    for i in range(0, len(signal), 4000):
        mouths[start + i // 4000, who] = np.clip(
            np.std(signal[i : i + 4000]) / 5500, 0, 1
        )
np.savetxt("materials/mouth.csv", mouths, delimiter=",")
with wave.open("materials/voice.wav", "wb") as out:
    out.setparams((1, 2, 48000, 0, "NONE", "NONE"))
    out.writeframes(track.astype("<i2").tobytes())
