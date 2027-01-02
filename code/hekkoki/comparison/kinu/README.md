# きぬの顔を作り、さよと見分ける(#277)

結果は第3回のフォルダの `log.md`。GNM専用。
さよ(第1回)のプログラムを、そのまま別の人物に使う。人物ごとに違う値は、見本のフォルダの `hair.json` に書く。きぬの値は、このフォルダの `hair.json`。無ければ、さよの値になる。

K は `~/Library/Caches/tried/277`。見本は `run kinu/crop.py 第3回の assets/kinu K/face/yome` で切り分ける。フォルダ名の `yome` は、さよのプログラムの決まりに合わせた。

|順|実行|内容|
|---|---|---|
|1|`sh kinu/build.sh`|特徴点、頭の形、体への取り付け、髪、肌、質感、眉を作る|
|2|`gnm kinu/swap.py 形の人物 肌の人物 K/swap/名前`|形と肌を別の人物から取った素材を作る(`sayo` か `kinu`)|
|3|`gnm kinu/age.py K/swap/名前 K/age/名前 0.12`|肌に残したしわの濃淡から、凹凸を足す|
|4|`sh kinu/draw.sh 素材 体の名前 倍率 出力先 front oblique`|描く。体の名前は、さよが `F2parts`、きぬが `F2kinu`|
|5|`sh kinu/build.sh master act`|まばたき、視線、表情を動かせる原本 `K/master/kinu-act.blend` を作る|
|6|`run talk/faces.py K/master/kinu-act.blend 出力先 名前=値…`|表情を変えて描く。`YAW` は顔の向き(度)|
|7|`run kinu/judge.py K K/judge`|名前を伏せて、年齢と人物を答える画面を作る|

- `note_figures.py` は記事の図を、`explain.py` は解説動画の画面を作る。どちらも、描いた画像を並べるだけである。
- `blend.py` は、しわを深くした見本(`K/ref/angles-older-v1.png`)の目じりだけを、肌の色を取る絵に重ねる。頭の形を合わせる絵は変えない。
- しわの筋の場所は `folds.py` が正面の絵から読み取る。`skin/textures.py` の `AGE=1` は、しわ、目じり、涙袋の濃淡を肌に残す。
- 倍率は、肌の色を見本に合わせる値。きぬは `1.008,0.761,0.465`、さよは `0.647,0.632,0.551`。
- `BLACK=1` を付けると、白髪も黒く描く。

## hair.json の項目

|項目|内容|
|---|---|
|`gray`|白髪も髪とみなす|
|`outline`、`seam`、`gather`、`into`|横の絵から読んだ、まげの輪郭、頭との境目、毛が集まる点、毛先の入る深さ|
|`nape`、`bottom`|うなじの生え際と、外形を数える下の端|
|`rise`|生え際から内側へ1度進むごとに、髪の厚みを何mmまで増やすか|
|`silver`|白髪の割合(全体、生え際)|
|`white`|白目の明るさ|
|`lid`|二重の線の高さ|
|`brows`、`browpow`|眉の本数と、濃い所への偏り|
|`fine`、`soft`、`even_out`、`whole`|生え際を絵から細かく読む、生え際のばらつき(額、こめかみ。度)、厚みの山をならす強さ、前髪を左右に分けない|

## 茂作を作る(#281)

同じプログラムで、男性の茂作を作る。見本は第7回の `assets/mosaku` にある。`hair-mosaku.json` を `K/face/yome/hair.json` に置く。

```sh
export K=~/Library/Caches/tried/281/mo CODE=F2mosaku WHO=mosaku
BROAD=0.75 MIDDLE=0.3 sh kinu/build.sh
GAIN=0.50,0.415,0.245 sh kinu/build.sh master act
```

`CODE` を渡さずに動かすと、きぬの体を上書きする。

|項目|内容|
|---|---|
|`clear`|絵の中で、髪ではないのに暗く写った所(剃った頭頂部、あごの影)を髪から外す|
|`small`、`start`|髷のように小さい束を探すための、大きさの下限と始まりの値|
|`crown`、`pate`|月代の縁。横の絵の点で決める|
|`queue`|髷の中心線と太さ|
|`shaved`、`calm`|剃った所の短い毛の範囲(`stubble.py`)と、肌のむらをならす強さ|
|`stray`|浮いた毛の割合|

`BROAD` は、こけた頬のように広い影を弱める割合。
