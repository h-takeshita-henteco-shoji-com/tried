# 正面だけで作ってから横を確かめる

見本を先に見た担当者は独立試行に数えない。
制作処理に渡すのは書き出した資料と既存人体だけにする。
以下は code/hekkoki で実行する。#306 の環境と #402 の資料を使う。
出力先には新しいフォルダを指定する。

```sh
W=$(mktemp -d)
O="$W/results"
E=comparison/exp307
mkdir "$W/model" "$W/TripoSR"
curl -fsSL https://codeload.github.com/VAST-AI-Research/TripoSR/tar.gz/107cefdc244c39106fa830359024f6a2f1c78871 | tar -xz --strip-components=1 -C "$W/TripoSR"
U=https://huggingface.co/stabilityai/TripoSR/resolve/5b521936b01fbe1890f6f9baed0254ab6351c04a
for file in config.yaml model.ckpt; do curl -fsSL "$U/$file" -o "$W/model/$file"; done
curl -fsSL https://huggingface.co/facebook/dino-vitb16/resolve/main/config.json -o "$W/dino.json"
uv venv --python 3.11 "$W/env"
P="$W/env/bin/python"
uv pip install --python "$P" -r "$E/cpu.txt"
cp ../../2026/12-26-*-01-3D人物の作り方を比較する/assets/306/source/B1.blend "$W/template.blend"
for k in scan role; do
  ./run comparison/inputs/prepare.py export "$k" 03 "$W/$k"
  ./run "$E/fit.py" "$W/$k" "$W/template.blend" "$O/$k/03/C"
done
"$P" "$E/tripo.py" "$W" "$O"
./run "$E/freeze.py" "$W" "$O"
```

Mac の CPU（通常の計算装置）で実行した。
追加の背景除去は使わない。入力画像はそのまま渡す。
表面を取り出す処理には scikit-image を使った。
学習済みの値は変更しない。格子は各辺256、しきい値は25。
設定ファイル dino.json の SHA-256（照合値）は
`b87c0270b97db085fd82cf114a761fd0f62ae7914fbd407c752a2260646b689c`。

## 初回を固定した後

横から見た厚みの情報を増やすため、06は正面と横を選ぶ。
05は正面と背面の幅を平均し、全高を実寸にする。
幅と奥行きの数値は評価だけに使う。両条件とも手直しはしない。

```sh
R=$(echo ../../2026/12-26-*-01-3D人物の作り方を比較する/assets/402)
for k in scan role; do
  /usr/bin/time -p ./run comparison/inputs/prepare.py export "$k" 06 "$W/$k-06" front side > "$O/$k/06-files.txt" 2>&1
  ./run comparison/inputs/prepare.py export "$k" 05 "$W/$k-05" > "$O/$k/05-files.txt"
  for n in 05 06; do
    ./run "$E/fit.py" "$W/$k-$n" "$W/template.blend" "$O/$k/$n/C"
  done
  for m in 03/C 03/D 05/C 06/C; do
    ./run "$E/views.py" "$O/$k/$m"
  done
  ./run "$E/views.py" "$O/$k/reference" "$R/$k/judge/surface.obj.gz"
done
./run "$E/score.py" "$O"
PYTHONPATH="$W/env/lib/python3.11/site-packages" ./run "$E/surface.py" "$O/scan" "$R/scan/judge/surface.obj.gz"
node "$E/gallery.mjs" "$O"
```

比較画面には Node.js と cwebp が必要。画像は画面に埋め込む。
見本は上方向をZ、前方向の読み込み指定をYとする。
横から見て鼻先とつま先が画面右を向くことを確認する。
TripoSR では正面のカメラがXの正側にあるため、全例を同じ角度で回す。
