# 演技と動きの比較を再現する

同じ数値から動画を再作成できる。AIの再実行は不要。
[導入手順](../README.md)に従い、G に公式の全身モデルと実行環境を用意する。
Macで clang++ と FFmpeg を使う。以下はこのフォルダから実行する。

```sh
export O=$(mktemp -d) D=$(mktemp -d)
src=../../../../../2026/12-26-動画生成AIを使わずに動画を作る-01-3D人物の作り方を比較する/assets/gnm/acting
cp "$src"/trial-*.json "$src/GNM-LICENSE.txt" "$O/"
sh run.sh
open "$O/index.html" "$O/compare.html"
```

## 比較条件をそろえる

- codex.json は最初の6演技。調整を含むため、独立した初回回答の採点から除く。
- primitives.py は既存19例の計算を切り出したもの。staging.py が6演技を加える。
- run.py は6演技を描画し、身体や小道具の位置を記録する。既存の交差検査も使う。
- compare.py は各回答を読み、25例のキー、操作数、値の範囲を確認する。
- 0〜3秒の間を滑らかにつなぐ。数値条件を外れても、描画可能なら回答をそのまま使う。
- gallery.py が動画を画面に埋め込む。動画単体はGitの除外対象。

## 新しい回答を取る場合

利用契約とモデルが確認できる場合だけ実行する。
専用の空の D を用意し、認証済みのツールを使う。
trial.py は文字の指示だけを各モデルに順番に渡す。
今回の順序は Claude Opus、Fable、GPT Sol、Astra。各180秒で打ち切る。
機器固有の記録を含むため D は公開しない。
応答と実行モデルを照合して、回答本体だけを trial-番号.json に複製する。
Gemini は下記の手順で試した。

```sh
export D=$(mktemp -d)
"$G/env/bin/python" trial.py claude-opus-5-6 claude-fable-5-2 gpt-6.2-sol gpt-6.3-astra
```

## Antigravityから実行する

agy models で gemini-4-neon-high の表示を確かめる。
agy usage で契約内の残量を確かめる。
新しい D を使い、sh neon.sh で同じ指示を渡す。
回答の本文だけを取り出す。実行記録や認証情報は公開しない。

## 比較に2モデルを追加する

前の5回答は変更せず、同じ prompt.txt を使った。追加分は次の順に実行した。

```sh
export D=$(mktemp -d)
"$G/env/bin/python" trial.py gpt-6.1-terra claude-sonnet-5-6
```

6番にTerra、7番にSonnetの回答を置く。比較画面の番号と名称はこの順序で対応する。
「雑巾絞りの差を見る」で2.25秒に移動する。毎秒12コマで先頭を0とした27コマ目に当たる。
