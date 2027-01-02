# 感情と生理的な反応を、胸から上の映像で試す(#279)

15の表現の時刻表から、表情・まばたき・視線・呼吸・顔色・肩と体の動きを作る。着物は1コマに固定し、体と同じ式で動かすので、布の計算をやり直さない。

`gnm`、`run` は [talk](../talk/README.md) と同じ環境。C はキャッシュ、A は第1回の `assets`、E はこの回のキャッシュ、W は `E/w`。

|順|実行|内容|
|---|---|---|
|1|`gnm ../talk/express.py C/gaze/yome-look.npz E/express.npz`|表情の形を作る。この回で `sad`(口角を下げる)と `wince`(鼻にしわを寄せる)を足した|
|2|`run ../talk/act.py C/gaze/yome-look.blend E/express.npz E/yome-act.blend 0.4`|表情と顔色を動かせる原本を作る。この回で `pale`(青ざめ)、`flush`(顔と首の赤み)、`furrow`(眉間のしわ)を足した|
|3|`gnm build.py plan C/talk/scene W`|時刻表(`states.py`)をコマごとの値にする。最後に表現の名前を書くと、それだけを作る|
|4|`gnm ../kimono/bow.py 体の数値 測定点 C/gaze/yome-look.npz W/neck W/tracks.npz`|首の動きを作る|
|5|`gnm build.py join C/talk/scene W/neck W`|呼吸、肩、体の傾きを、体と着物に加える|
|6|`GPU=1 FRAMES=0-96 run ../kimono/draw.py E/yome-act.blend W/body.npy W W/tied.npz collar W/png talk chest`|描く。1枚約1秒|
|7|`python3 eyes.py W/png chest`|瞳が真っ黒に描かれたコマを探す。続けて描くと途中から起きることがあるので、96コマずつ描き、見つかったコマを描き直す|
|8|`python3 blind.py W 出力先`|名前を隠した画像を作り、別のAIに読み取らせる|

2つのプロセスで手分けしても速くならなかった(2,304コマで47分)。

## 全身の演技を、文章から作る

文章から体の動きを作る [Kimodo](https://github.com/nv-tlabs/kimodo) と、小さな文章の読み取り部分 [kimodo-qwen3-0.6b-adapter](https://huggingface.co/ubaada/kimodo-qwen3-0.6b-adapter) を使う。`text_motion.py` と同じフォルダに、`kimodo`(git clone)と `qwen`(adapter の3つのファイル)を置く。PyTorch は 2.9.1、transformers は 5.1.0。

|順|実行|内容|
|---|---|---|
|1|`python text_motion.py 出力先 文章.json`|文章ごとに、種を変えた動きを作る。文章は [prompts.json](prompts.json)|
|2|`KIMODO=kimodo の場所 python to_bones.py 動きの置き場所 動き.npz …`|骨の名前と向きを、`mocap/track.py` が読む形に直す|
|3|`MOCAP=動きの置き場所 gnm ../kimono/move.py e_fart …`|さよの体に移す。縮め方と、手を置く所は `acts.py`|
|4|`run ../mocap/film.py …`|着物を着せる前に、体だけの映像で確かめる|
|5|`run ../kimono/cloth.py …`|着物を計算する|
|6|`gnm face.py 動作のフォルダ e_fart 両方`|表情・視線・顔色の時刻表を付ける。`顔`、`体` で、片方だけの版を作る|
|7|`GPU=1 run ../kimono/draw.py E/yome-act.blend … move 0`|描く。`NEAR=1.3,0.6` で寄りの画面|
