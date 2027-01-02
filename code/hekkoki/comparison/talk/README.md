# 表情を付け、会話の短い場面を作る(#400)

結果は第1回の `assets/talk/README.md`。GNM専用。

`gnm` は顔用の環境、`run` は Blender環境を指す。C はキャッシュ、A は第1回の `assets`、Z は `C/talk`、S は `Z/scene`。
`gnm` では、環境変数 `G` に GNM Body の `gnm_body.npz` があるフォルダを入れる。布の計算の前に、`C/face` への参照を `Z/face` に作る。

|順|実行|内容|
|---|---|---|
|1|`gnm express.py C/gaze/yome-look.npz Z/express.npz`|顔の点の動きから、表情の形を求める|
|2|`run act.py C/gaze/yome-look.blend Z/express.npz Z/yome-act.blend 0.4`|表情と頬の赤みを動かせる原本を作る|
|3|`run faces.py Z/yome-act.blend Z/faces rest= smile=smile:0.9,squint:0.7 …`|表情を変えて顔を描く|
|4|`run reuse.py Z/yome-act.blend Z/reuse.json`|別の空の場面で、表情を1つずつ試す|
|5|`gnm scene.py S`|演技の時刻表と字幕を作る|
|6|`gnm ../kimono/bow.py A/405/L4/T-F/result.json A/gnm/metrics.json C/gaze/yome-look.npz S S/tracks.npz`|時刻表どおりの体の動きを作る|
|7|`run ../kimono/cloth.py S/body.npy S S/tied.npz out=0.010 skin=0.006 length=1.295 slack=0.025 cinch=1`|着物を計算する。約12分|
|8|`run ../kimono/check.py S/body.npy S S/tied.npz Z/check.json`|着物を測る|
|9|`GPU=1 run ../kimono/draw.py Z/yome-act.blend S/body.npy S S/tied.npz collar Z/out talk bust`|映像を描く。`PART=0/2` と `PART=1/2` で手分けできる|
|10|`run page.py Z 見本.png A/talk`|字幕を入れ、比較画面を作る|

原本の表情は、空の物 `Yome` の独自の値で動かす。`brow_worry`、`brow_up`、`brow_down`、`smile`、`squint`、`press`、`A`、`I`、`U`、`E`、`O`、`blush`。顔色の `pale`、`flush` と眉間のしわ `furrow` は [emotion](../emotion/README.md) で足した。
