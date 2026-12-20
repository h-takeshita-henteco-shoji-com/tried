"""段階1-2(#197): ハ長調からト長調へ転調する短い和音の曲を、純正律の鍵盤と平均律の鍵盤で鳴らし比べる。

曲は AI(Claude)が作った架空のもの。和音を1つ1.2秒ずつ鳴らす。
  ハ長調: C(ドミソ) F(ファラド) G(ソシレ) C
  転調:   Em(ミソシ) → ト長調: G(ソシレ) C(ドミソ) D(レファ♯ラ) G
純正律の鍵盤は、ハ長調に合わせた12音(5-limit の一般的な割り当て。Claude が選んだ):
  ド 1、ド♯ 16/15、レ 9/8、ミ♭ 6/5、ミ 5/4、ファ 4/3、ファ♯ 45/32、ソ 3/2、ラ♭ 8/5、ラ 5/3、シ♭ 9/5、シ 15/8
ト長調の D(レファ♯ラ)では、レ→ラが 40/27 になり、純正の5度より約21.5セント狭い。
平均律の鍵盤は、半音 n 個上を 2^(n/12) 倍にする。
和音は、根音を1オクターブ下でも鳴らす。

ex15-転調する曲: 純正律の鍵盤 → 1.5秒の無音 → 平均律の鍵盤

使い方: python s1_2_modulation_piece.py <出力フォルダ>
"""
import subprocess
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
JUST = [1, 16 / 15, 9 / 8, 6 / 5, 5 / 4, 4 / 3, 45 / 32, 3 / 2, 8 / 5, 5 / 3, 9 / 5, 15 / 8]
# 和音は (根音の半音番号, 構成音の半音番号の並び)。半音番号は ド4 を 0 とし、12 以上は1オクターブ上
CHORDS = [(0, [0, 4, 7]), (5, [5, 9, 12]), (7, [7, 11, 14]), (0, [0, 4, 7]),
          (4, [4, 7, 11]),
          (7, [7, 11, 14]), (0, [0, 4, 7]), (2, [2, 6, 9]), (7, [7, 11, 14])]


def freq(n, just):
    o, k = divmod(n, 12)
    return C4 * (JUST[k] if just else 2 ** (k / 12)) * 2 ** o


def piece(just):
    notes = []
    for root, tones in CHORDS:
        fs = [freq(root - 12, just)] + [freq(t, just) for t in tones]
        notes.append((fs, 1.2))
    notes[-1] = (notes[-1][0], 2.0)
    return notes


notes = piece(True) + [([], 1.5)] + piece(False) + [([], 0.5)]
wav = write_wav(f"{out}/ex15-転調する曲.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
import math
d, a = freq(2, True), freq(9, True)
print(f"純正律の鍵盤の D の レ→ラ: {1200 * math.log2(a / d):.1f}セント")
