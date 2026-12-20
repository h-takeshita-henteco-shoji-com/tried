"""段階1-2(#197): 純正律(ハ長調)の鍵盤で、別の調の5度を弾くと外れることを聴く。

純正律のハ長調の音階: ド 1、レ 9/8、ミ 5/4、ファ 4/3、ソ 3/2、ラ 5/3、シ 15/8(ド4 ＝ 261.63Hz)。
  ド→ソ ＝ 3/2(純正の5度、702セント)
  レ→ラ ＝ (5/3)/(9/8) ＝ 40/27(約680セント)。純正の5度より約21.5セント狭い(Wikipedia「Five-limit tuning」に 40/27 の記載)
  平均律のレ→ラ ＝ 700セント

ex14-純正律で別の調の5度: 次の3つを、3秒ずつ、間に0.8秒の無音を入れて鳴らす
  1. 純正律の ド＋ソ  2. 純正律の レ＋ラ(40/27)  3. 平均律の レ＋ラ

使い方: python s1_2_modulation.py <出力フォルダ>
"""
import subprocess
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
gap = ([], 0.8)
notes = [([C4, C4 * 3 / 2], 3.0), gap, ([C4 * 9 / 8, C4 * 5 / 3], 3.0), gap,
         ([C4 * 2 ** (2 / 12), C4 * 2 ** (9 / 12)], 3.0), ([], 0.5)]
wav = write_wav(f"{out}/ex14-純正律で別の調の5度.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
print(wav)
