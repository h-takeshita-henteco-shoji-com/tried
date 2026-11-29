"""段階0-1(#190): ゆっくりのうなりと、速いうなり(粗さ)を聴き比べる。

1. ドと、5度を12回積んだド: 1秒に3.6回。音量がゆっくり揺れる
2. 平均律の長3度(ド-ミ): 倍音どうしで1秒に約10回。細かく揺れるが、協和音に分類される
3. 平均律の短2度(ド-ド#): 基音どうしで1秒に約16回、倍音どうしではさらに速い。ざらざらした粗さになり、不協和音に分類される
"""
import sys

from tone import cents_to_ratio, write_wav

out = sys.argv[1] if len(sys.argv) > 1 else "out"
C4 = 261.63
rest = ([], 1.0)
notes = [
    ([C4, C4 * 1.5 ** 12 / 2 ** 7], 3.0), rest,
    ([C4, C4 * cents_to_ratio(400)], 3.0), rest,
    ([C4, C4 * cents_to_ratio(100)], 3.0),
]
print(write_wav(f"{out}/ex18-うなりと粗さ.wav", notes))
