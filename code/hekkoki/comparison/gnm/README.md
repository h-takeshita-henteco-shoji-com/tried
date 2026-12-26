# 肩幅と手の位置を検証する

[結果と画像](../../../../2026/12-26-動画生成AIを使わずに動画を作る-01-3D人物の作り方を比較する/assets/gnm/README.md)。
Apple M5、16GB、macOS 26.6.2。GNMはPython 3.12.11とNumPyで実行した。
Blender 4.5.18の実行には第1回の ./run 環境を使う。
動画にはFFmpeg、比較画面にはNode.jsとcwebpを使う。

元の結果を残すため、別の作業場所に書き出す。code/hekkoki から実行する。

```sh
set -e
export G=$(mktemp -d)
export O="$G/result"
mkdir "$O"
E=comparison/gnm
P="$G/env/bin/python"
SHA=69a73d4e70c0daacdb2af9e71cc8e52260868781
curl -fsSL "https://codeload.github.com/google/GNM/tar.gz/$SHA" -o "$G/src.tar.gz"
tar xzf "$G/src.tar.gz" -C "$G" --strip-components=1 "GNM-$SHA/gnm" "GNM-$SHA/LICENSE"
cp "$G/LICENSE" "$O/GNM-LICENSE.txt"
curl -fsSL https://huggingface.co/google/gnm-v4/resolve/8d61589a34a9d2edbaf29a36bf280421f3aab632/v4_0/gnm_body.npz -o "$G/gnm_body.npz"
uv venv --python 3.12 "$G/env"
uv pip install --python "$P" -r "$E/requirements.txt"
PYTHONPATH="$G" "$P" "$E/test_body.py"
./run "$E/studio.py"
./run "$E/motion.py"
node "$E/gallery.mjs"
echo "$O"
```

test_body.py は配布データの照合値を確かめる。
左右の肩先に近い表面上の点を初回だけ選ぶ。
骨の長さと肩幅の関係を2点から求め、再計算で目標との差を測る。
指先を合わせる段階では、角度を変えて位置のずれと手の侵入量を減らす。
測定点、補正角、結果は metrics.json に記録する。

studio.py は口の形と腕の姿勢をBlenderのシェイプキー（形の保存機能）に移す。
motion.py は補正前後を横から描き、各13姿勢を往復させる。
動画は毎秒12コマ。接触を見やすくするため途中で静止する。
照明は動きの確認用に簡略化した。比較画面には動画も埋め込む。

比較服を外した単色模型を別に出力する場合は、上記の実行後に同じ環境で `sh comparison/gnm/model.sh` を実行する。
