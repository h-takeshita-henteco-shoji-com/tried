# 人体の5項目を再検証する

前回の[環境構築手順](../README.md)に従い、G に公式コードと全身モデルを用意する。
Apple Silicon のMacで実行した。追加で clang++ と FFmpeg、Node.js、cwebp を使う。
code/hekkoki から次を実行する。出力先は新しい場所にする。

```sh
export O=$(mktemp -d)
cd comparison/gnm/five
sh run.sh
open "$O/index.html"
```

body.py が公式データを照合して読み込む。tests.py が19例の姿勢と測定値を作る。
render.cpp は人体を構成する三角形の前後を判定して描画する。
intersections.py は体表の三角形の交差を検出する。
gallery.mjs は比較画面に動画と画像を埋め込む。単独の動画ファイルはリポジトリの除外対象。
一覧画像は index.html#summary を開いたときの画面。モデルの配布データは含めない。
