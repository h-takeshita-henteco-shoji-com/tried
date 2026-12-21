"""段階2-1(#204): 記事の説明に添える、短い見本の音。

ex32-半音と全音の音: ド→ド♯(半音) → ド→レ(全音) → ミ→ファ(白鍵どうしの半音) → シ→ド(白鍵どうしの半音)
ex33-So Whatコードの音: So What コード「ミ ラ レ ソ シ」(完全4度3つ＋長3度)を下から1音ずつ重ねる
  → 和音として鳴らす → 「ミ ラ レ ソ シ」から「レ ソ ド ファ ラ」への2つの和音の答え(原曲 D ドリアの形)を2回
使い方: python s2_1_samples.py <出力フォルダ>
"""
import subprocess
import sys

from tone import write_events

out = sys.argv[1] if len(sys.argv) > 1 else "out"


def f(midi):
    return 440 * 2 ** ((midi - 69) / 12)


def mp3(w):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", w, "-b:a", "128k", w[:-4] + ".mp3"], check=True)


# ex32: 2音ずつ。間に1秒の休み
ev, t = [], 0.0
for a, b in [(60, 61), (60, 62), (64, 65), (71, 72)]:
    ev += [(t, f(a), 0.7, 1.0), (t + 0.8, f(b), 1.0, 1.0)]
    t += 2.8
mp3(write_events(f"{out}/ex32-半音と全音の音.wav", ev))

# ex33
SW1 = [52, 57, 62, 67, 71]   # ミ3 ラ3 レ4 ソ4 シ4
SW2 = [n - 2 for n in SW1]   # レ3 ソ3 ド4 ファ4 ラ4
ev, t = [], 0.0
for i, n in enumerate(SW1):          # 1音ずつ重ねる
    ev.append((t + i * 0.6, f(n), 3.6 - i * 0.6, 0.8))
t += 4.4
ev += [(t, f(n), 1.5, 0.8) for n in SW1]   # 和音として
t += 2.5
for _ in range(2):                    # 2つの和音の答え
    ev += [(t, f(n), 0.35, 0.8) for n in SW1] + [(t + 0.45, f(n), 1.2, 0.8) for n in SW2]
    t += 2.4
mp3(write_events(f"{out}/ex33-So Whatコードの音.wav", ev))
print("ok")
