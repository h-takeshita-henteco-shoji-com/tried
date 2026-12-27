# 描画方式を比べる(#399)

結果は第1回の `assets/render/README.md`。C はキャッシュ、A は第1回の `assets`、S は `C/talk/scene`。`run` は Blender環境を指す。

1つずつ実行する。2つ同時に描くと、かえって遅くなる。

```sh
GPU=1 LOOK_ENGINE=C2 FRAMES=70-80 run ../kimono/draw.py C/talk/yome-act.blend S/body.npy S S/tied.npz collar C/render/C2 talk bust > C/render/logs/r-C2.log
run page.py C A/render C/render/logs
```

|環境変数|内容|
|---|---|
|`LOOK_ENGINE`|`C1`(ノイズ消しはCPU)、`C2`(GPU)、`C2-16`(光の計算を16回に)、`E1`、`E2`(EEVEE)|
|`FRAMES`|描くコマ。`70-80` か `5,72,140`|
|`SIZE`|画面の大きさ。`1920x1080` など|
|`TWIN=1`|動かない複製をもう1人置く|

`page.py` は、記録 `r-名前.log` の C1、C2、C2-16、C2-8、E1、E2、C2-64、HD、HD64、TWIN、HD64-TWIN と、48枚の `clip-C2`、`clip-C2-16`、`clip-E2` を読む。
`kimono/draw.py` は、`GPU=1` を付けると、ふだんから C2 と同じ設定で描く。
