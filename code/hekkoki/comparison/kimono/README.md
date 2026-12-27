# GNMの体に着物を着せる(#276)

結果は第1回の `assets/kimono/README.md`。

`gnm` は顔用の環境、`run` は Blender環境を指す。C はキャッシュ、A は第1回の `assets`、K は `C/kimono`。
`gnm` では、環境変数 `G` に GNM Body の `gnm_body.npz` があるフォルダを入れる。先に `../shoulder/shape.py` を実行しておく。

|順|実行|内容|
|---|---|---|
|1|`gnm pose.py A/405/L4/T-F/result.json A/gnm/metrics.json C/face/yome-parts.npz C/shoulder/shape.npz C/shoulder/shape.json K`|着付けから手を伸ばすまでの体の動きを作る。元の体 `body` と、肩幅105%の体 `wide`|
|2|`run cloth.py K/body.npy K K/juban-body.npz length=1.19 sleeve=0.252 drop=0.392 neck=0.046 over=0.15 out=0.004`|襦袢の布の動きを計算する。1回約5分。`wide` も同じ|
|3|`run cloth.py K/body.npy K K/tied-body.npz out=0.010 skin=0.006 length=1.295 slack=0.025 cinch=1`|着物を着せ、帯の輪を縮めて締める|
|4|`run check.py K/body.npy K K/tied-body.npz K/check-body.json`|突き抜け、前の重なり、袖、帯のすき間、布の伸びを測る|
|5|`run draw.py C/master/yome-gnm.blend K/body.npy K K/tied-body.npz K/juban-body.npz K/out2-body still`(映像は `movie`)|仕上げた嫁に着せて描く。帯は `obi.py` が着物の輪郭に張る|
|6|`run join.py K A/kimono`、`run page.py A C`|映像と比較画面を作る。画面の「前回の帯」には、1回目に描いた `K/out-body` を使う|

## お辞儀(#278)

結果は第1回の `assets/bow/README.md`。B は `C/bow`。`turn.npz` がある作業フォルダでは、帯と頭が体の動きに合わせて傾く。

|順|実行|内容|
|---|---|---|
|1|`gnm neck.py C/face/F2.npz C/face/yome-parts.npz C/shoulder/shape.npz C/face/yome-neck.npz`|首の付け根の皮膚の折れを直す。顔は動かない|
|2|`gnm bow.py A/405/L4/T-F/result.json A/gnm/metrics.json C/face/yome-neck.npz B`|両手を前で合わせ、お辞儀をして戻る動きを作る|
|3|上の表の2・3・4・5を、K を B に、体の動きを `B/body.npy` にして実行する。着物の出力は `B/tied.npz`、描画の出力先は `B/out`|映像は `movie front`、`movie angle`、`movie side` の3回|
|4|`run bow_page.py B A/bow`|映像と比較画面を作る|

`cloth.py` の `PATTERN` が着物の寸法、`SET` が布の設定。`half=0.29` のように、最後に付けて変えられる。

## 作るときの注意

- Blender 4.5.18 では、布の設定「Rest Shape Key」が効かなかった。型紙の形から計算を始めて、元の長さを覚えさせる。
- 体の側の「Single Sided」(`use_culling`)を入れると、布が震えて肩へずり上がった。使わない。
- 丈には、肩から胸や背中へ回り込む長さを含める。忘れると、布が足りずに肩から引き下ろされる。
- 布の重さ `mass` は0.3より軽くしない。0.12や0.2では、布が肩へずり上がった。
- `under=襦袢.npz` を付けると、襦袢を障害物にできる。ただし、着物が絡んで崩れた。`skin` で体を太らせる方法を使う。
