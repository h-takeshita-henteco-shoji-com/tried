"""段階0-1(#190): 黒鍵だけの音と、白鍵だけの音を、同時に鳴らして比べる。

黒鍵5つ(ド♯ レ♯ ファ♯ ソ♯ ラ♯)は5度を5回積んだ並びで、半音を含まない五音音階になる。
白鍵7つは、ミ-ファとシ-ドの半音を含む。全部を同時に鳴らすと、半音のぶつかりの有無で響きが変わる。
"""
import sys

from tone import write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
f = lambda semi: C4 * 2 ** (semi / 12)
black = [f(s) for s in (1, 3, 6, 8, 10)]
white = [f(s) for s in (0, 2, 4, 5, 7, 9, 11)]
melody_black = [(f(s), 0.3) for s in (6, 8, 10, 13, 10, 8, 6, 3, 1, 3, 6)]
notes = [(black, 3.0), ([], 1.0), (white, 3.0), ([], 1.0)] + melody_black
print(write_wav(f"{out}/ex22-黒鍵だけと白鍵だけ.wav", notes))
