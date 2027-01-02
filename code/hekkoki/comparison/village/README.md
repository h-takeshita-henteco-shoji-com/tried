# 江戸時代の農村を作る(#282)

梨の木、田、道、山、家を、3Dの形を並べて作る。結果は第8回のフォルダの `log.md`。

`run` は [hekkoki/run](../../run) と同じ Blender の環境。T はこの回のキャッシュ(`~/Library/Caches/tried/282`)、素材は T/src に置く。素材は Poly Haven(CC0)から取る。名前は各プログラムの先頭に書いた。

|順|実行|内容|
|---|---|---|
|1|`run plan.py`|配置と寸法。3人が梨と布を見る角度を表示する。位置と高さは、ほかのプログラムもここから読む|
|2|`run block.py 出力先 [画角...]`|単純な形で置いて描く。`TREE_BLEND` に3の出力を渡すと、仮の木と置き換える|
|3|`run tree.py T/src T/tree.blend`|梨の木を作る。実は `Pear1` から `Pear3`。枝とは別なので、動かせる|
|4|`run land.py T/src T/tree.blend T/village.blend`|地面、稲、草、木、山、家を並べる。約3秒|
|5|`SIZE=1.5 SAMPLES=160 run draw.py T/village.blend 出力先 [画角...]`|空の光とかすみを入れて描く|
|6|`GPU=1 KNOT=1 VILLAGE=T/village.blend run ../kimono/draw.py 原本.blend W/body.npy W W/tied.npz collar 出力先 village`|人物を村に立たせて描く。W は歩く動作のフォルダ。`FRAMES`、`SIZE`、`SAMPLES`、`ZORI=0`(裸足)|

- `kit.py` は、形・質感・並べ方の道具。`plants.py` は、稲や木の形。
- 近くの稲だけ、粒を1つずつ作る。カメラを大きく動かすときは、`land.py` の `close`(近いとみなす範囲)を変える。
- 新しく並べる物は、`plan.py` の `ground(x, y)` で高さと区分(田、草地、道、屋敷)を調べて置く。
- 太陽の向きは `SUNWAY`、高さは `SUN`、明るさは `EXPOSURE` で変える。既定の値は、人物の顔が見えるように決めた。
- 道の上に置く物は、`plan.py` の `surface(x, y)` の高さに置く。`ground` だと、道のくぼみの分だけ浮く。
- 風の揺れは `kit.py` の `scatter` の `sway`(傾く角度)で決める。
