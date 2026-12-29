# 口を声に合わせる(#280)

声の音声と台詞から、口の動きと、それに重ねる表情・頭の動きを作る。GNM専用。調べたことと結果は [notes.md](notes.md)。

`uv` は numpy、soundfile(`pitch.py` は praat-parselmouth)を入れた環境、`gnm` と `run` は [talk](../talk/README.md) と同じ環境を指す。
V は採用した台詞の音声、T は `talk` のキャッシュ、O は出力先。

|順|実行|内容|
|---|---|---|
|1|`sh align.sh V O/align`|MFA(japanese_mfa v3.0.0、CC BY 4.0)で、音ごとの時刻を求める|
|2|`uv pitch.py V O/align/pitch.json`|声の高さを測る|
|3|`uv mouth.py V O/align/phones.json T/scene T/express.npz O/mouth phone 150 sayo-4=8 sayo-5=18`|口の動きを作り、唇のすき間を確かめる。最後の数字は、すき間の最大(mm)|
|4|`gnm gesture.py plan O/mouth O/align/phones.json O/align/pitch.json T/scene O/act [A-強]`|眉、視線、まばたき、頭の動きを重ねる|
|5|`gnm ../kimono/bow.py 体の数値 測定点 仕上げた体 O/neck O/act/tracks.npz`|首の動きを作る|
|6|`gnm gesture.py join O/mouth O/neck O/act`|首の動きと、固定した着物を合わせる|
|7|`GPU=1 run ../kimono/draw.py T/yome-act.blend O/act/body.npy O/act O/act/tied.npz collar O/act/png talk face`|描く。1枚約1秒|
|8|`python3 page.py O V O/page all mouth=口だけ act=口・表情・頭`|声を付けて並べる|

`mouth.py` の方法を `volume` にすると、音量に合わせる口の動きになる。
口の規則は [JALI](https://dgp.toronto.edu/~elf/JALISIG16.pdf)、「え」の顎の開きは[川原ほか(2017)](https://www.jstage.jst.go.jp/article/ast/38/2/38_E1638/_pdf/-char/en)による。
体と着物は1コマに固定している。
`gesture.py` の最後に `tense.py` の名前(`A-強`、`B-強` など)を書くと、台詞5に緊張した顔を当てる。この顔には、`talk/express.py` と `talk/act.py` で作り直した原本(`wide`、`stretch`、`clench` を足したもの)が要る。
`scene.py` は、会話の場面(#400)の時刻表を、実際の声の長さに合わせて作り直す。続きは [talk](../talk/README.md) の順6からと同じ。`scene_page.py` で、描いた映像に字幕と声を付ける。
`note_figures.py` は記事の図を、`explainer_slides.py` は解説動画の画面を作る。使い方は、それぞれのファイルの先頭に書いた。
