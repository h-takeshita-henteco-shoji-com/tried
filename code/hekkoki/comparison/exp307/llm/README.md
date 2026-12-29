# 正面画から全身を作る

同じ形を再計算するため、Codex が画像から読み取った点、断面、角度をコードに保存した。
画像からの自動推定を行うプログラムではない。別の人物には数値の指定が必要。

最初に #402 の各 brief.txt と front/front.png を参照した。
初回は各方式で全身を作り、修正時は正面の出力と見本を比べる。
初回を確定するまで横・背面の出力を修正に使わない。
今回の担当は過去の結果を知っている。独立試行には別の会話と資料の分離が必要。

code/hekkoki で実行する。G は comparison/gnm/README.md で準備した環境。
A は前回の assets の絶対パス。L は別の空の場所を使う。
比較画面には従来の出力も必要。下記は同じ 307 配下に作る例。

```sh
export G A
export L=$(mktemp -d "$A/307/repeat.XXXXXX")
e=comparison/exp307/llm
sh "$e/run.sh" initial "I H G" 0
(cd "$L" && find initial -name raw.blend -exec shasum -a 256 {} + > initial.sha256)
sh "$e/run.sh" revised "I H G" 1
(cd "$L" && shasum -c initial.sha256)
./run "$e/check.py" "$L"
./run "$e/report.py" "$L"
```

G と H は build.py、I は body.py と build.py が作成する。
check.py は保存した立体を開き、I の変形を個別に有効にして頂点の変位を検査する。
出力の形は raw.blend、検査結果は check.json にある。
描画は従来の views.py を使う。重なりは score.py と同じ透明度の境界で計算する。
画面端に触れる方向は空欄にする。

## 全身タイツで見比べる

元の試行を残し、架空の嫁だけを別の表示にする。上記の report.py の前に実行する。

```sh
./run "$e/suit.py" "$L" REF I H G
```

見本は assets/306/source/REF.blend を使う。タイツの色は描画時に割り当てる。

## タイツの正面画で再生成する

見本を作成した後、report.py の前に実行する。Q と P は ../instant/README.md のモデルと実行環境を指定する。G は ../../gnm/README.md の環境を使う。
画像の透明部分は灰色で埋める。人物の範囲は透明度から取り出す。

```sh
set -eu
T="$L/retest"
img="$L/suit/REF/front.png"
mkdir "$T"
PYTHONPATH="$Q" "$P" "$e/../instant/infer.py" "$Q" "$T/instant" "$img"
./run "$e/fit_suit.py" "$img" "$T" measure
PYTHONPATH="$G" "$G/env/bin/python" "$e/fit_suit.py" "$img" "$T" fit
./run "$e/draw_suit.py" "$T" E I K F
./run "$e/report.py" "$L"
```

methods.json の手法名を画面と再検証の測定表で共用する。
T-I は今回 Codex が決めた数値の再現。画像を差し替える場合は再度数値を決める。
T-K は T-I を出発点に、腕、脚、肩の順で一つずつ変更する。
高さ別の左右端のうち中心から遠い点を使う。誤差の平均が最小の設定を順に採用する。
T-F の生成値は画像から独立している。
