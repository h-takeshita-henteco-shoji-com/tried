# 目頭を直し、視線を動かす(#400)

結果は第1回の `assets/gaze/README.md`。GNM専用。

`gnm` は顔用の環境、`run` は Blender環境を指す。C はキャッシュ、A は第1回の `assets`、K は `C/kimono`、Z は `C/gaze`。
`gnm` では、環境変数 `G` に GNM Body の `gnm_body.npz` があるフォルダを入れる。

|順|実行|内容|
|---|---|---|
|1|GNMの `skinning_weights` で、左右の目の骨に付く点の番号を `Z/eyes.npz`(`left`、`right`)に保存する|眼球の点|
|2|`run look.py C/master/yome-gnm.blend C/face/yome-neck.npz C/shoulder/shape.npz Z/eyes.npz Z/yome-look.blend`|目頭を広げ、視線と肩幅を動かせる原本を作る。`yome-neck.npz` は `../kimono/neck.py` で作る|
|3|`run shots.py Z/yome-look.blend Z/new close front=0,2 left=30,0 …`|視線を変えて目元を描く|
|4|`run reuse.py Z/yome-look.blend Z/reuse.json`|別の空の場面で、視線とまばたきを測る|
|5|`gnm turn.py K Z/yome-look.npz C/face/yome-parts.npz Z/scene`|見る相手に合わせて首を回す|
|6|`run ../kimono/draw.py Z/yome-look.blend Z/scene/body.npy Z/scene K/tied-body.npz K/juban-body.npz Z/out gaze wide`(顔の拡大は `face`)|着物の嫁が、相手と器を見る映像を描く|
|7|`run page.py Z 見本.png A/gaze`|映像と比較画面を作る。直す前の画像は、手順3を元の原本で行い `Z/old`、`Z/full-old` に置く|

原本を使うときは、空の物 `LookAt` を動かすと両目がそこを見る。まばたき、口、肩幅は、空の物 `Yome` の独自の値 `blink`、`mouth`、`shoulders`。
