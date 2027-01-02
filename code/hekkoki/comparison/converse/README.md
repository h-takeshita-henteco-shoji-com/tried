# 3D人物による日本語の会話を試す(#281)

声の時刻から、視線・頭の向き・うなずき・まばたき・表情・口の動きを人物ごとに作り、1つの画面に重ねる。結果は第7回のフォルダの `log.md`。

`gnm`、`run` は [talk](../talk/README.md) と同じ環境。C は第1回のキャッシュ、A は第1回の `assets`、T はこの回のキャッシュ(`~/Library/Caches/tried/281`)、H は会話のフォルダ。別のワークスペースから `run` を使うときは、環境変数 `CACHE` に C を渡す。

|順|実行|内容|
|---|---|---|
|1|`python voice.py 採用した声の場所 T/voice`|台詞を3本ずつ作る。1本を選び、`H/lines/行の名前.wav` に置く|
|2|`sh ../lips/align.sh H/lines H/align`|音の時刻を読む。台詞の文は `H/lines/lines.tsv` に書く|
|3|`python ../lips/pitch.py H/lines H/align/pitch.json '12-?.wav'`|声の高さを読む|
|4|`python ../lips/mouth.py …`|人物ごとに、口の形の時刻表 `H/mouth-人物/` を作る|
|5|`python nod.py H H/lines scene12 0.2`|[MaAI](https://github.com/MaAI-Kyoto/MaAI) で、うなずきの時刻と形を予測する。採用した「要所だけ」の版には要らない|
|6|`gnm play.py H V script few scene12`|人物ごとの時刻表を作る。視線の版は `fixed`、`timing`、`script`、うなずきの版は `none`、`maai`、`few`|
|7|`gnm ../kimono/bow.py 体の数値 測定点 人物-look.npz V/人物/neck V/人物/tracks.npz`|人物ごとに、首の動きを作る|
|8|`gnm ../emotion/build.py join C/talk/scene V/人物/neck V/人物`|呼吸と体の傾きを、体と着物に加える|
|9|`SCENE=scene12 SAMPLES=48 RUN=… MASTER_sayo=… python film.py V three`|人物ごとに背景を透明にして描き、奥の人から重ねる|
|10|`python mix.py H/lines V/three 出力.mp4 scene12`|声を付ける|

- 場面は3つ。`scene3.py`(脚本3番。嫁と姑)、`scene12.py`(脚本12番。茂作を加えた3人)、`glance.py`(目だけで見る場合と、首も動かす場合の比較。声はない)。台詞の時刻、立つ位置、表情、視線とうなずきの指示を、場面のファイルに書く。
- 視線の規則。目は0.1秒、頭は0.6秒かけて動き、頭は目より0.12秒遅れる。10度までは目だけで見る。78度より大きく向くときは、頭に時間をかける。
- 目が頭に対して回る角度は、左右32度、上8度、下32度の楕円の内側に収める。上限がないと、頭が向き終わるまでの間、白目だけになる。上を小さくするのは、斜め上を見たときに黒目が上まぶたに隠れるため。足りない分は、頭を向ける。
- 体の丸めと腰の曲げは、着物を固定したコマの値から変えない。体だけを丸めると、着物を突き抜ける。前に傾けるときは `lean` で着物ごと傾ける。
- 描いたコマは `V/画角/parts` に残る。1人だけを直すときは、その人の変わったコマを消して、9をもう一度動かす。
- 採用した3人の声の設定は `voices/` にある(Qwen3-TTS)。できた声を参照音声にして、Irodori-TTS で台詞を作る。
- 3人の並び(`scene12.py`)は、絵コンテの12番と違う。体ごと振り向く動きはまだない。直し方は第7回の `log.md` の「次に引き継ぐこと」。
