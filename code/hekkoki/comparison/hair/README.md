# 髪を作って比べる(#399)

結果は第1回の `assets/hair/README.md`。頭は `../face` で作った嫁の顔(F2parts)を使う。

`gnm` は顔用の環境(`../face/README.md`。PYTHONPATH に `../face`、`../face/family`)、`run` は Blender環境を指す。
C はキャッシュ、R は見本(`C/face/yome`)、S は形の出力先(`C/hair/shape`)。

|順|実行|内容|
|---|---|---|
|1|`gnm design.py R C/face/paint C/hair/design.npz check`|外形、生え際、まげを見本の正面と横から決める。`check` で見本に重ねた画像を出す|
|2|`gnm scalp.py C/hair/design.npz C/face/paint/skin.png C/hair/skin.png`|肌の画像から古い生え際を消す|
|3|`gnm strands.py C/hair/design.npz R S`|塊、板、毛の形を同じ設計から作る。環境変数 `SEED` で毛の配置を変える|
|4|`run draw_hair.py H3 S C/hair/skin.png 出力先 front side oblique 180 mask`|描く。H0〜H4を選べる。H0だけは元の `C/face/paint/skin.png` を渡す|
|5|`gnm score.py R 出力先の親 scores.csv front side oblique`|見本と比べる|
|6|`gnm wind.py C/hair/design.npz S`|ほつれ毛に風を当てる|
|7|`run draw_hair.py H3 S C/hair/skin.png 出力先 move=S/wind-hair.npz`|風の動きを描き、頭や服に入った深さを測る。H2は `wind-cards.npz` を渡す|
|8|`run page.py assetsのフォルダ C`|比較画面を作る|

`design.py` の `OUTLINE`(まげの輪郭)、`GATHER`(毛が集まる点)、`NAPE`(うなじの下の端)は、嫁の見本から読み取った値。別の見本では読み直す。
