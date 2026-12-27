# 肌の色の画像を作って比べる(#399)

結果は第1回の `assets/skin/README.md`。頭は `../face`、髪は `../hair` で作ったものを使う。

`gnm` は顔用の環境(PYTHONPATH に `../face`、`../face/family`、`../hair`、このフォルダ)、`run` は Blender環境を指す。
C はキャッシュ、R は見本(`C/face/yome`)。MakeHumanでは W を `C/face/paint-mh`、K を `C/skin/mh` とし、`gnm design.py` に `mh` を付ける。

|順|実行|内容|
|---|---|---|
|1|`gnm ../hair/design.py R W K/design.npz [mh]`、`gnm ../hair/strands.py K/design.npz R K/shape`|その頭に合わせて髪を作る|
|2|`gnm textures.py mh R W K/design.npz K/tex CC0の肌.png`|肌の画像 S0〜S3 を作る。GNMは最初を `gnm` とし、最後の画像を省く|
|3|`run draw_skin.py K/shape C/hair/skin.png K/tex 出力先 S0,S1 front side oblique left right blink mouth`|肌だけを替えて描く。MakeHumanは環境変数 `BODY=mh`、`MHWORK=W` を付ける|
|4|`gnm score_skin.py R 出力先 K/tex scores.csv front side oblique`|見本と比べる|
|5|`EYES=1 gnm textures.py …`（出力先は別のフォルダ K/tex2）、`gnm lashes.py C/face/paint K/lashes.npz`|目元を直した肌の画像と、まつげの根元を作る。GNM専用|
|6|`run blink.py K/shape C/hair/skin.png K/tex2 S1 出力先 K/lashes.npz`|まばたきの連番画像を描く。`stills` を付けると、目元の拡大だけを描く|
|7|`run page.py assetsのフォルダ C`|比較画面を作る|

`textures.py` の `DELIGHT` は影を割り戻す強さ、`MIDDLE` はしわほどの大きさの明暗を弱める割合。

## 質感を1つずつ足す

結果は第1回の `assets/surface/README.md`。GNM専用。L は `C/surface/maps`。

|順|実行|内容|
|---|---|---|
|1|`gnm surface.py R C/face/paint K/tex2 L`|つやの地図と、毛穴の高さの地図を作る|
|2|`K/tex2/textures.json` の `light.front` の2〜4番目を長さ1にそろえ、`L/light.npy` に保存する|見本の正面の絵から推定した光の向き|
|3|`run draw_surface.py K C/hair/skin.png L 出力先 M0,M1,M2,M3 front side oblique close left right move`|段階ごとに描く。`studio-` を付けると前回の光になる|
|4|`gnm score_skin.py R 出力先 K/tex2 scores.csv front side oblique gloss`|つやの強さも含めて採点する|
|5|`run page_surface.py assetsのフォルダ C`|比較画面を作る|

## 目元と鼻を仕上げる

結果は第1回の `assets/detail/README.md`。GNM専用。L は `C/surface/maps`、D は `C/detail/maps`。

|順|実行|内容|
|---|---|---|
|1|`EYES=1 FINISH=1 gnm textures.py …`（出力先は `K/tex3`）|鼻の穴と下まぶたを直した肌と、眉を薄くした肌を作る|
|2|`gnm detail.py R C/face/paint K L D`|二重の溝と、眉の毛を作る。環境変数 `BROWS`(本数)と `BROWPOW`(濃い所への偏り)で変えられる|
|3|`run draw_detail.py K C/hair/skin.png L D 出力先 F0,F1,F2,F3,F4 front side oblique left right eyes nose move`|段階ごとに描く。`BROWR` は眉の毛の太さ、`BROWC` は明るさ|
|4|`gnm score_detail.py R 出力先 scores-parts.csv`|正面の目元と鼻だけを採点する|
|5|`run page_detail.py assetsのフォルダ C`|比較画面を作る|

## 原本を1つのファイルにまとめる

結果は第1回の `assets/404/README.md`。

|順|実行|内容|
|---|---|---|
|1|`run save_master.py gnm C/master/yome-gnm.blend K C/hair/skin.png L D`|GNMの嫁(F4)を保存する。まつげなどを、体の表情と連動する面に替える|
|2|`BODY=mh MHWORK=C/face/paint-mh run save_master.py mh C/master/yome-mh.blend C/skin/mh C/hair/skin.png`|MakeHumanの嫁(S3)を保存する|
|3|`run test_master.py 原本.blend 出力先`|別の空の場面に読み込み、素材の欠けと表情の連動を確かめる|

ほかの場面で使うときは、コレクション `Yome` を追加(アペンド)する。瞳にだけ当てる光は、原本の場面の側にあり、一緒には移らない。
