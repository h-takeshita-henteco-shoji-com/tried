# 仕上げた嫁の肩幅だけを変える(#308)

結果は第1回の `assets/308/README.md`。GNM専用。原本は `../skin/save_master.py` で作った `C/master/yome-gnm.blend`。

`gnm` は顔用の環境、`run` は Blender環境を指す。C はキャッシュ、A は第1回の `assets`。
`gnm` では、環境変数 `G` に GNM Body の `gnm_body.npz` があるフォルダを入れる。

|順|実行|内容|
|---|---|---|
|1|`gnm shape.py A/405/L4/T-F/result.json A/gnm/metrics.json C/face/yome-parts.npz C/face/paint/shape.npy C/face/paint/extra.npz C/shoulder`|肩幅が105%になる数値を求め、体の移動量と、器に手を伸ばす動きを作る|
|2|`run edit.py C/master/yome-gnm.blend C/shoulder/shape.npz C/shoulder/yome-gnm-shoulders.blend`|原本の複製に「肩幅」のつまみを付ける|
|3|`run check.py C/shoulder/yome-gnm-shoulders.blend C/shoulder/shape.npz C/shoulder/out still movie`|別の空の場面に読み込み、測って描く|
|4|`run join.py C/shoulder/out A/308`、`run page.py A C`|映像と比較画面を作る|

つまみは、空の物 `Yome` の独自の値 `shoulders`。0が元、1が105%。
原本の人物は、見本のカメラに合わせて0.75度回った向きで保存されている。ほかの場面で使うときは、向きを0に戻す。
