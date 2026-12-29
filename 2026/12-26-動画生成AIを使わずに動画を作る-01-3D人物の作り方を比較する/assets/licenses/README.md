# 人体データの利用条件

採用した嫁に使った絵、ソフト、データの確認は[嫁の利用条件](yome.md)にある。

第1回の `assets/` に置いた人体データの元と、条件、変えた点をまとめた。2026年12月27日に配布元の許諾文を確認した。

|元のデータ|許諾|商用利用|守ること|このフォルダの該当データ|
|---|---|---|---|---|
|[GNM Head・Body](https://github.com/google/GNM)、[GNM Prediction](https://github.com/google/GNM/blob/main/gnm/prediction/README.md)（Google）|[Apache 2.0](GNM-LICENSE.txt)|できる|再配布では許諾文を添え、変更したことを示す|`gnm/`、`307/llm/`、`405/L1`・`405/L4`、`face/`|
|[MHR 1.2.2](https://github.com/facebookresearch/MHR/releases/tag/v1.2.2)（Meta）|[Apache 2.0](MHR-LICENSE.txt)|できる|同上|`306/source/B2.blend`、`307/instant/motion/`|
|[InstantHMR](https://huggingface.co/momolesang/InstantHMR) の medium-commercial と mhr-body.onnx|[SAM License](SAM-LICENSE.txt)|できる|軍事などの用途に使わない。再配布では許諾文を添える。研究の発表では使用を明記する|`307/instant/`、`307/llm/retest/instant/`、`405/MHR/`|
|[MPFB・MakeHuman](https://github.com/makehumancommunity/mpfb2/blob/v2.0.18/LICENSE.md) の人体と変形データ|CC0 1.0|できる|なし。作者名の表示も不要|`306/source/` の A・B1・REF、`307/*/C`|

## 変えた点

- GNM：体形、姿勢、顔の形の数値を変えた。顔を体に付け替え、頂点を移動した。
- MHR、InstantHMR：姿勢と体形の数値を変えた。学習済みモデルそのものは含めていない。
- MPFB・MakeHuman：体形、顔、姿勢を変え、服と髪を加えた。

## 注意

- MPFBの**プログラム**はGPLv3。`code/hekkoki/comparison/mpfb_body.py` と `exp306/build.py` はMPFBを呼び出す。出力した人体と画像にGPLは及ばないと、配布元が説明している。
- InstantHMR の medium（商用版でないもの）は非商用限定。使っていない。
- mhr-body.onnx はMHRの人体を含むが、配布元が SAM License で配っている。新しい検証では、Metaが Apache 2.0 で配る公式データを使う。
