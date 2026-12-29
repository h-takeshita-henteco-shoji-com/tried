# 25例を同じ時間で比較する

前回の [InstantHMRの試験](../README.md) と [MHRの導入](../../../exp306/README.md) を済ませる。
GNMの19例と6演技の動画は同じ日付の成果物を使う。単体の動画がなければ比較画面から取得する。
以下はこのディレクトリから実行する。作業場所はこのMacで使った構成。
Q は mhr-body.onnx と macenv を含む。上位に assets と human がある。
MHR 1.2.2 と PyTorch 2.16.0 は human、その他は macenv の Python 3.12 を使う。
描画に clang++ と FFmpeg、交差検査に #306 の bpy を使用する。

```sh
export Q="$HOME/Library/Caches/tried/275-ai-21/nov-check"
export A="$(cd ../../../../../../2026/12-26-*01-3D*/assets && pwd)"
export O="$A/307/instant" B="$(mktemp -d)" T="$(mktemp -d)" P="$Q/macenv/bin/python"
clang++ -std=c++17 -O3 -dynamiclib ../../../gnm/five/render.cpp -o "$Q/draw.dylib"
"$P" render.py
sh verify.sh
"$P" marks.py
"$P" gallery.py
open "$B/index.html"
```

## 調べ方

- model.py は role/03/E/prediction.npz を使う。姿勢をそろえ、寸法を保つ。目標から体形の係数を求める。表情を使う場合だけMHRの追加機能を使う。姿勢補正は付属の人体と同様に無効化する。
- solve.py は関節角度を少しずつ変え、手首の位置と手の向き、足首の位置と足裏の傾きを目標に近づける。
- actions.py は19例と、既存の codex.json に合わせた6演技を構成する。props.py はGNM版の道具の形状を再使用する。
- render.py は体形と関節の設定を保存し、表示を毎秒16コマにそろえる。操作値は姿勢など204、体形45、表情72、全体の倍率1、平行移動3の順。
- verify.py は保存した操作値で頂点を再計算し、保存した姿勢と照合する。姿勢の復元は物理的な逆再生ではなく設定値の再適用。measurements.json の seq は表示コマから操作値への対応を示す。寸法は全高、胴幅、頬幅、腕長、脚長の順。距離はmm、角度は度。
- verify.sh は既存の三角形の交差検査を呼ぶ。marks.py は該当コマの再計算後、交差の位置を表示用に変換する。検査は小道具を除いた人体の面が対象。
- gallery.py は左右の動画のコマ数を照合し、単独で動くHTMLに埋め込む。右の表示は480画素、左は既存の768画素。静止画は比較画面の記録。
