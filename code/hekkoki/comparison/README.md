# 第1回　誰がどの方法で人物を作るか

[GitHub と制作事例の調査報告](practices.md)

[記事 #276](https://github.com/h-takeshita-henteco-shoji-com/tried/issues/276)では作り方を選ぶ。
[作業 #308](https://github.com/h-takeshita-henteco-shoji-com/tried/issues/308)では同じ修正を各AIに頼み、作業の違いを比べる。
二つの結果は別々に記録する。

[本試行 #306 の測定結果と再現手順](exp306/README.md)

## 何を使って人物を作るか

|方法|入力から立体になるまで|確かめること|
|---|---|---|
|A　既存の人物を調整|MakeHumanの基本人体に、成人女性の形を重ねる|手元の表情をそのまま使えるか|
|B　体形を数値で指定|Blenderの拡張機能 MPFB で年齢や体格の値を指定する|同じ設定で作り直せるか|
|C　正面の人物画から立体化|正面の輪郭を読み、既存の人体の幅を合わせる|画像に写らない奥行きはどこまで合うか|

## 人物の修正をどのAIに頼むか

モデルを替えると造形の品質や手直しの負担が変わるかを確かめる。第1回は3ツールで5モデルを使う。共通条件と自由提案で各1回、初回は計10試行とする。表の番号は記録用で、実施順や評価順位を表さない。

|ツール|モデルと指定名|共通条件|自由提案|
|---|---|---|---|
|Codex|[GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol)（`gpt-6.2-sol`）|01 未実施|06 未実施|
|Codex|[GPT-6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra)（`gpt-6.3-astra`）|02 未実施|07 未実施|
|Claude Code|[Claude Opus 5.6](https://platform.claude.com/docs/en/models/opus-5-6/overview)（`claude-opus-5-6`）|03 未実施|08 未実施|
|Claude Code|[Claude Fable 5.2](https://platform.claude.com/docs/en/models/fable-5-2/overview)（`claude-fable-5-2`）|04 未実施|09 未実施|
|Gemini CLI|[Gemini 4 Neon](https://docs.cloud.google.com/gemini/platform/models/guides/gemini-4-neon)（`gemini-4-neon`）|05 未実施|10 未実施|

同じ区分でSolとAstra、OpusとFableをそれぞれ比較する。肩幅の誤差、顔や演技への影響、人の追加指示、手直し時間、所要時間、費用を並べる。ツールが違う組み合わせでは、制作環境を含めた結果として扱う。

初回は各30分、修正は各1回15分まで。追加従量課金の上限は0円。
指定したモデルと実行記録が一致しない場合や、照合できない場合は保留する。
利用条件と課題の全文は[実験計画 #308](https://github.com/h-takeshita-henteco-shoji-com/tried/issues/308)に記録する。
各試行は[評価表](trials.csv)に記入する。修正は初回と別の行に残す。

## 予備試作時の設定

大規模言語モデル（LLM）は指示を読み、コードを書くAIを指す。
同じ制作ツールでも選ばれたモデルが変わるため、両方を記録する。

|制作ツール|手元の版|設定で確認したモデル指定|今回の作業で使用したモデル|
|---|---|---|---|
|Codex|CLI 0.179.0|gpt-6.1-sol|GPT-6 系の Codex。詳細な版はこのセッションでは未確認|
|Claude Code|2.1.353|opus（版を固定しない指定）|未実行|
|Gemini CLI|0.74.1|個人設定に指定なし|未実行|

CLI は文字で指示するためのソフト。表の版は2026年12月26日に確認した。
設定値だけで、実際に応答したモデルを判断しない。
今回のA〜CはCodexによる手法の予備比較。各AIの独立試行の成績には含めない。

## #305　再利用できる素材

- [MakeHumanの基本人体](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data)には目を閉じる、口角を上げる、口を開くための変形データがある。#303で3種類を確認した。歩行やお辞儀には関節の設定が要る。
- [MPFB 2.0.18](https://github.com/makehumancommunity/mpfb2/tree/v2.0.18)は同系統の人体を組み立てる。腕や脚を曲げるには骨格を追加する。[公式の例](https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/script_samples/03_adding_a_default_rig.py)がある。今回の比較では姿勢を固定した。
- どちらも同梱の基本素材はCC0（商用での利用や改変が可能）。[MPFBの利用条件](https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.md)ではプログラムと出力を区別している。追加の外部衣装は使わない。

## 制作に渡す資料

[入力条件の実験 #402](https://github.com/h-takeshita-henteco-shoji-com/tried/issues/402) は、着衣スキャンと架空の嫁を別々に扱う。
[書き出し手順](inputs/README.md)で、正解が制作担当に渡らないようにする。
