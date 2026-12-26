# 正面画から3D人物を作る候補を選ぶ

**InstantHMR の商用版を検証した。** 正面画2枚から別々に人体を生成できた。
実在人物の足の前後差は見本28.4cmに対して推定1.4cmだった。UniBodyは必要なデータの利用承認を確認してから比べる。

[第1回の画像からの復元実験 #307](https://github.com/h-takeshita-henteco-shoji-com/tried/issues/307) の候補選定。
2026年10月26日から12月26日15時台の調査時点までを対象とした。時刻は日本時間。
[前回の1か月調査](practices-2026-12.md)に、11月25日以前の公開分と12月の追加候補を加えた。

## 何を優先したか

正面で重なる足の前後を推定できるかを確かめたい。
GitHub、Hugging Face、arXivで、人体の立体復元、姿勢推定、着衣人物の制作を調べた。
英語の検索語には human mesh recovery、3D human reconstruction、single image human avatar を使った。
期間中の初公開か、静止画の復元に関わる更新を対象とした。
実行に必要なデータの入手、商用利用の条件、Macでの動作を順に確認した。
順位は検証に着手する順。復元精度の順位はまだつけられない。

|判断|候補と公開時期|判断理由|
|---|---|---|
|先に試す|[InstantHMR](https://arxiv.org/abs/2611.09195)（11月6日）|画像内の人物の範囲から姿勢と体形を推定する。商用版の計算に必要な2ファイルを申請なしで取得できた。|
|承認を確認後に比較|[UniBody](https://github.com/DaraVaram/UniBody)（12月）|体と手をまとめて推定する。[Metaの配布元](https://huggingface.co/facebook/sam-3d-body-dinov3)で承認が必要。今回の調査では申請していない。|
|配布確認まで保留|[OmniHMR](https://github.com/agelosk/omnihmr)（[12月8日の論文](https://arxiv.org/abs/2612.13981)）|決まった人体の形に頼らずに表面を推定する。公式ページは公開準備中。|
|配布確認まで保留|[3D Human Reconstruction](https://github.com/nasim-zf/3D_Human_Reconstruction/releases)（12月）|輪郭からの復元。学習済みデータの配布を確認できなかった。|
|外見の検討用に保留|[ZARA](https://arxiv.org/abs/2611.10562)（11月7日）|1枚から動かせて光の当たり方も変えられる人物を作る。公式の実行一式と商用条件を確認できなかった。|
|衣装の検討用に保留|[Animatable-PIFu](https://arxiv.org/abs/2612.00627)（12月1日）|服を着た人物を標準姿勢に直す。元の足の位置を比べる試験から外す。|

## このMacで確かめた範囲

実行できる候補を見極めるため、[公式の処理](https://github.com/Naturalpad-studio/InstantHMR/blob/6b187eada5cf1deac6a2eaa1a85edcad7bfba660/instanthmr/inference.py)に沿って2つの計算をつないだ。
Apple M5、メモリ16GB、macOS 26.6.2、Python 3.12.11、ONNX Runtime 1.26.0のCPU版を使った。

1. [配布元の固定版](https://huggingface.co/momolesang/InstantHMR/tree/fcde80ffe1181c946ef99251484c80083e8faede)からinstanthmr-medium-commercial-fit1.onnx と mhr-body.onnxを取得した。両方とも配布元の照合値と一致した。
2. 288画素四方の灰色画像を入力した。人物の検出は省いた。姿勢と体形の出力を人体の計算に渡した。
3. 70点の位置と、体表を作る18,439点の座標が得られた。全て有限の数値だった。

この起動確認では人物の復元精度や処理速度は測っていない。
[提供元の説明](https://github.com/Naturalpad-studio/InstantHMR#license)では既定の medium は非商用限定。
medium-commercial と共通の人体データにも [SAM License](https://github.com/Naturalpad-studio/InstantHMR/blob/main/LICENSE-SAM) が適用される。
取得時の申請が不要でも利用条件は残る。配布データはリポジトリに含めない。

## 起動確認後の判定方法

[入力条件](inputs/README.md)に従い、まず技術検証用と架空の嫁の正面画を1枚ずつ使う。
人物の範囲は正面画だけから決める。画像からの自動検出と手による指定を区別する。
初回の結果を保存してから、伏せておいた横画像で左右の足の前後と間隔を確認する。
人体の足と靴の外形は分けて記録する。髪や衣服の復元は別の評価にする。

[InstantHMRの実画像による検証結果](../../../2026/12-26-動画生成AIを使わずに動画を作る-01-3D人物の作り方を比較する/assets/307/instant/README.md)
