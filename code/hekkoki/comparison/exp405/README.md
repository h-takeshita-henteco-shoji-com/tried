# 輪郭の差を測って GNM Body を直す（#405・L1）

描画、誤差の計測、数値の修正、再生成を繰り返し、使っていない斜めでも見本に近づくかを測る。
結果は第1回の `assets/405/README.md`、実験前の計画は `assets/405/PLAN.md` にある。

code/hekkoki で実行する。G は `comparison/gnm/README.md` で準備した環境、A は第1回の assets の絶対パス。

```sh
set -eu
export G A
E=$PWD/comparison/exp405
O=$(mktemp -d)
gnm() { PYTHONPATH="$G:$E" "$G/env/bin/python" "$@"; }

# 見本を、使う方向だけの輪郭ファイルに分ける
./run "$E/masks.py" "$A/307/llm/suit/REF" "$O/masks"
# 6条件を修正する。最後の F は開始点(F 固定値、K 前回の輪郭調整、I 前回のCodex指定)
gnm "$E/run.py" "$O/masks" "$O/L1" F
# すべて終わってから描画し、斜めを採点する
./run "$E/draw.py" ref "$A/306/source/REF.blend" "$O/nohair"
./run "$E/draw.py" npz "$O"/L1/*/best.npz
./run "$E/judge.py" "$A/307/llm/suit/REF" "$O/nohair" "$O/scores.csv" \
  T-K="$A/307/llm/retest/K" L1="$O/L1/front_side-full/best"
gnm "$E/check.py" "$O"
gnm "$E/surface.py" "$O/nohair/raw.npz" "$O/surface.csv" L1="$O/L1/front_side-full/best.npz"
```

- `body.py` 数値から人体を作り、輪郭を描く。Blenderの描画とは約98%一致する。
- `fit.py` 1回ごとに各数値の効き方を調べ、差が減る向きへ全数値を直す(Levenberg–Marquardt法)。終了条件もここにある。
- `calibrate.py` 体形の係数を抑える強さを、合成した6体で決める。結果は `prior.json` に書いた。約15分かかる。
- `rounds.py` 修正後に、各回の斜めの一致率を計算する。
- `page.py` 比較画面を作る。
- `surface.py` 立体の表面どうしの平均距離を測る。
- `diagnose/limit.py` 見本の全方向や立体を使い、近づける上限を調べる。手法の成績には使わない。

## 追加の検証（MHR・LLM）

N は `../exp307/instant/README.md` で用意したモデルの場所、PRED は InstantHMR の推定結果（`307/llm/retest/instant/role/03/E/prediction.npz`）。

```sh
export N PRED
PYTHONPATH="$E/mhr" "$N/macenv/bin/python" "$E/mhr/run.py" "$O/masks" "$O/MHR" "$A/307/llm/retest/F/raw.npz"
gnm "$E/llm/items.py" "$O/items.md"
# LLMの1回分。change.json を付けずに実行すると、開始点の資料を作る
gnm "$E/llm/step.py" 作業フォルダ 記録フォルダ "$O/masks/front_side.npz" numbers change.json
gnm "$E/llm/finish.py" "$O/masks/front_side.npz" "$O/L4" T-F=F 名前=記録フォルダ/rounds.jsonl:回
```

- `mhr/body.py` は、`body.py` と同じ名前の関数をMHR用に書いたもの。`fit.py` をそのまま使う。
- 画像を見て直す条件では、`draw.py` で描いた後に `llm/sheet.py` で見本と並べる。
- LLMの判断は毎回変わるため、同じ結果にはならない。使った数値は `assets/405/LLM/*/rounds.jsonl` にある。
