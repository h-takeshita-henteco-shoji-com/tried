"""段階1-2(#197): 長3度と長三和音を、ピタゴラス音律・純正・平均律の3通りで聴き比べる。

下のドは ド4(261.63Hz)。上のミは
  ピタゴラス音律 81/64(407.8セント)  純正 5/4(386.3セント)  平均律 2^(4/12)(400セント)
ソは ピタゴラス音律と純正では 3/2、平均律では 2^(7/12)。
ドの5倍音とミの4倍音のずれが、1秒あたりのうなりの回数になる(tone.py の合成音は6倍音まで含む)。

ex07-長3度の聴き比べ: 次の6つを、3秒ずつ、間に0.8秒の無音を入れて鳴らす
  1〜3. ドとミ(長3度): ピタゴラス音律 → 純正 → 平均律
  4〜6. ドミソ(長三和音): ピタゴラス音律 → 純正 → 平均律

使い方: python s1_2_thirds.py <出力フォルダ>
"""
import subprocess
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
E = {"ピタゴラス音律": C4 * 81 / 64, "純正": C4 * 5 / 4, "平均律": C4 * 2 ** (4 / 12)}
G = {"ピタゴラス音律": C4 * 3 / 2, "純正": C4 * 3 / 2, "平均律": C4 * 2 ** (7 / 12)}
for k, e in E.items():
    print(k, f"ミ {e:.2f}Hz、うなり {abs(5 * C4 - 4 * e):.1f}回/秒")
gap = ([], 0.8)
notes = []
for k in E:
    notes += [([C4, E[k]], 3.0), gap]
for k in E:
    notes += [([C4, E[k], G[k]], 3.0), gap]
wav = write_wav(f"{out}/ex07-長3度の聴き比べ.wav", notes)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "128k", wav[:-4] + ".mp3"], check=True)
