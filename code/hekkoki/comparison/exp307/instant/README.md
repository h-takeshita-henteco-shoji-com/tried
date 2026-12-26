# 正面画1枚から人体を推定する

既存の2方式と同じ表示条件で比べる。先に #402 と #307 の見本と比較画像を用意する。
Macで code/hekkoki から実行する。比較画面の作成には Node.js と cwebp が必要。
初回の上書きを防ぐため、下記では前回の比較資料を一時フォルダに複製する。

```sh
set -eu
Q=$(mktemp -d)
A=$(echo ../../2026/12-26-*-01-3D人物の作り方を比較する/assets)
E=comparison/exp307
B="$Q/307"
O="$B/instant"
mkdir -p "$B" "$Q/instanthmr"
cp "$A/307/scores.csv" "$B/"
for k in scan role; do
  ./run comparison/inputs/prepare.py export "$k" 03 "$Q/$k-03"
  mkdir -p "$B/$k/03"
  cp -R "$A/307/$k/reference" "$B/$k/"
  cp -R "$A/307/$k/03/C" "$A/307/$k/03/D" "$B/$k/03/"
done
uv venv --python 3.12 "$Q/env"
P="$Q/env/bin/python"
uv pip install --python "$P" onnxruntime==1.26.0 numpy==2.5.5 opencv-python-headless==5.1.0.95 scipy==1.18.1 trimesh==5.2.6
U=https://raw.githubusercontent.com/Naturalpad-studio/InstantHMR/6b187eada5cf1deac6a2eaa1a85edcad7bfba660/instanthmr
for f in inference.py models.py; do curl -fsSL "$U/$f" -o "$Q/instanthmr/$f"; done
H=https://huggingface.co/momolesang/InstantHMR/resolve/fcde80ffe1181c946ef99251484c80083e8faede
for f in instanthmr-medium-commercial-fit1.onnx mhr-body.onnx; do curl -fsSL "$H/$f" -o "$Q/$f"; done
PYTHONPATH="$Q" "$P" "$E/instant/infer.py" "$Q" "$O"
for k in scan role; do ./run "$E/views.py" "$O/$k/03/E"; done
./run "$E/score.py" "$O" "$B"
"$P" "$E/instant/feet.py" "$O" "$A/402"
PYTHONPATH="$Q" "$P" "$E/instant/sensitivity.py" "$Q" "$O" "$A/402"
node "$E/instant/gallery.mjs" "$B"
open "$O/index.html"
```

infer.py は入力と初回出力の照合値を残す。prediction.npz に関節や体形の推定値を保存する。
feet.py は左右2つの断面の前後差を計算する。今回の8組ではすべて2つの閉じた断面を想定し、連結成分数を記録した。
sensitivity.py は追加試行の数値だけを残す。人物の検出範囲に対する結果の変化を調べる。

## 推定した姿勢を変更する

上記と同じ環境で実行する。関節の番号は #306 の MHR の rig.npz にある parameter_names を参照した。
動画の作成には clang++ と FFmpeg を使用する。

```sh
clang++ -std=c++17 -O3 -dynamiclib comparison/gnm/five/render.cpp -o "$Q/draw.dylib"
"$P" "$E/instant/pose.py" "$Q" "$O"
open "$O/pose.html"
```
