# 顔の3Dモデルを作る

結果は第1回の `assets/face/README.md`、方法を選んだ調査は `../face-2026-12.md`。

## 準備

Python 3.12の環境に、GNMのソース(`../gnm/README.md` と同じ版)を `predict` 付きで入れる。学習済みデータ約3.5GBは、初回に `GNM_CACHE_DIR` へ保存される。

```sh
uv venv --python 3.12 env && uv pip install --python env/bin/python -e "src[predict]"
```

## 実行の順番

`gnm` は上の環境(PYTHONPATH にこのフォルダ)、`run` は `code/hekkoki/run`(Blender環境)を指す。R は見本の画像、O は出力先。

|順|実行|内容|
|---|---|---|
|1|`run reference.py R`|見本の顔を5方向から描く|
|2|`gnm practice.py P`、`run practice_draw.py P`|抑えの強さを決めるための練習用の顔を作る|
|3|`gnm detect.py R P/*`|特徴点を読み取る|
|4|`gnm calibrate.py P R calibration.json`|抑えの強さを、練習用の顔だけで決める|
|5|`gnm run.py R O`、`gnm official.py R O`|自動推定、反復修正、付属の仕上げ処理|
|6|`gnm judge.py R O scores.csv`|斜めと立体の誤差を採点する。修正がすべて終わってから実行する|
|7|`gnm attach.py 顔 大きさ 体 出力`|顔を GNM Body に付ける|

カメラの位置が分からない絵(#403)には `fit_photo.py` を使う。`yome.py` が嫁の顔を作る。
LLMが直す方法は `named.py`。比較には `angles.py` で向きを変えて描き、`likeness.py` で最も合う向きを選ぶ。

比較画面は、Blender環境の Python で `page.py assetsのフォルダ キャッシュのフォルダ` を実行して作る。

`parts.py` は、誤差を目・涙袋・眉・額・鼻・唇・頬に分けて出す。

## 部位を直す(#403)

`features.py` が画像から眉・唇・黒目を読み取り、`paint.py` が顔の表面に貼る画像と仮の髪を作る。
`attach.py` の最後に `extra.npz` を渡すと、髪と画像の座標も体に移る。`draw_yome.py` で描き、`parts_score.py` で部位ごとに見本と比べる。

`paint.py` の最後の2つの数は、涙袋を動かす強さと、目元の明暗を写す濃さ。採用した値は 3 と 0.8。`eye_score.py` で目元の似かたを測る。

## 別の人体に同じ手順を使う(family/)

`mhr_export.py` と `mh_export.py` が、MHRとMakeHumanから頭の形と表情の動きを取り出す。
`scene.py neutral` で標準の顔を描き、`detect.py` で特徴点を読み取ると、`fit_any.py` が面の上の位置に対応させる。
`calibrate_any.py` で抑えの強さを選び、`run_family.py` で見本に合わせる。
MakeHumanに部位を写すときは `paint.py` の最後に `mh` を付け、`draw_mh.py` で描く。

## 頂点を少しずつ動かす(free/)

`free.py` が、数値で合わせた頭から始めて頂点を動かす。PYTHONPATH に、このフォルダ、`family`、`free` を並べる。

|順|実行|内容|
|---|---|---|
|1|`gnm free/capacity.py 出力.csv`|正解の立体に直接合わせ、メッシュの細かさで届く限界を見る|
|2|`gnm free/calibrate_free.py calibration-free.json`|抑えの強さと明暗の重みを、練習用の顔0〜3で選ぶ|
|3|`gnm free/judge_free.py calibration-free.json scores-free.csv`|練習用の顔4〜7と、体と同じ見本の顔で採点する|
|4|`gnm free/perfect.py perfect.csv`|正解の特徴点を渡し、読み取り誤差の影響を分ける|
|5|`gnm free/yome_free.py 見本 calibration-free.json O`|嫁の顔で頂点を動かす|

描くときは、GNMでは `attach.py` の最後に、MakeHumanでは `family/scene.py` の最後に、5の出力(npz)を渡す。
まばたきと口の動きの数値は、`exp398/refit_gnm.py face` と GNM Body の `samples.npz` から読む。
