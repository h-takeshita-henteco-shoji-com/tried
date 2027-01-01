# GNMの体に着物を着せる(#276)

結果は第1回の `assets/kimono/README.md`。

`gnm` は顔用の環境、`run` は Blender環境を指す。C はキャッシュ、A は第1回の `assets`、K は `C/kimono`。
`gnm` では、環境変数 `G` に GNM Body の `gnm_body.npz` があるフォルダを入れる。先に `../shoulder/shape.py` を実行しておく。

|順|実行|内容|
|---|---|---|
|1|`gnm pose.py A/405/L4/T-F/result.json A/gnm/metrics.json C/face/yome-parts.npz C/shoulder/shape.npz C/shoulder/shape.json K`|着付けから手を伸ばすまでの体の動きを作る。元の体 `body` と、肩幅105%の体 `wide`|
|2|`run cloth.py K/body.npy K K/juban-body.npz length=1.19 sleeve=0.252 drop=0.392 neck=0.046 over=0.15 out=0.004`|襦袢の布の動きを計算する。1回約5分。`wide` も同じ|
|3|`run cloth.py K/body.npy K K/tied-body.npz out=0.010 skin=0.006 length=1.295 slack=0.025 cinch=1`|着物を着せ、帯の輪を縮めて締める|
|4|`run check.py K/body.npy K K/tied-body.npz K/check-body.json`|突き抜け、前の重なり、袖、帯のすき間、布の伸びを測る|
|5|`run draw.py C/master/yome-gnm.blend K/body.npy K K/tied-body.npz K/juban-body.npz K/out2-body still`(映像は `movie`)|仕上げた嫁に着せて描く。帯は `obi.py` が着物の輪郭に張る|
|6|`run join.py K A/kimono`、`run page.py A C`|映像と比較画面を作る。画面の「前回の帯」には、1回目に描いた `K/out-body` を使う|

## お辞儀(#278)

結果は第1回の `assets/bow/README.md`。B は `C/bow`。`turn.npz` がある作業フォルダでは、帯と頭が体の動きに合わせて傾く。

|順|実行|内容|
|---|---|---|
|1|`gnm neck.py C/face/F2.npz C/face/yome-parts.npz C/shoulder/shape.npz C/face/yome-neck.npz`|首の付け根の皮膚の折れを直す。顔は動かない|
|2|`gnm bow.py A/405/L4/T-F/result.json A/gnm/metrics.json C/face/yome-neck.npz B`|両手を前で合わせ、お辞儀をして戻る動きを作る|
|3|上の表の2・3・4・5を、K を B に、体の動きを `B/body.npy` にして実行する。着物の出力は `B/tied.npz`、描画の出力先は `B/out`|映像は `movie front`、`movie angle`、`movie side` の3回|
|4|`run bow_page.py B A/bow`|映像と比較画面を作る|

## 手、裾、帯の結び目を直す(#278)

結果は第1回の `assets/bow2/README.md`。B は直す前の `C/bow`、N は直した後の `C/bow2`。体は、目頭を直した `C/gaze/yome-look.npz` を使う。

|順|実行|内容|
|---|---|---|
|1|`TOUCH=B/tied.npz gnm bow.py 体の数値.json 測定点.json C/gaze/yome-look.npz N`|前の着物の表面に手を添えて、動きを作る|
|2|`run cloth.py N/body.npy N N/tied.npz out=0.010 skin=0.006 length=1.253 slack=0.025 cinch=1`|丈を4.2cm短くして、着物を計算する|
|3|N の中身を別のフォルダに写し、それを `TOUCH` にして1と2をもう一度|できた着物に手を合わせ直す|
|4|`KEEP=N/arms.npz TOUCH=N/tied.npz gnm bow.py …`(出力は別のフォルダ)|着物を変えずに、腕の角度だけを少し動かす。動かしすぎると腕が袖を突き抜けるので、`check.py` で確かめ、突き抜けたら2をやり直す|
|5|`run touch.py N N/tied.npz N/touch.json`|手のすき間と裾の高さを、全コマで測る|
|6|`KNOT=1 run draw.py C/talk/yome-act.blend N/body.npy N N/tied.npz collar N/out still`(映像は `movie angle`、`side`、`back`)|結び目(`knot.py`)を付けて描く|
|7|`run finish_page.py 直す前 N 肩幅5%増 A/bow2`|直す前と後を並べた画面を作る|

肩幅を5%増やした体では、1と4に `SHOULDER=C/shoulder` を付ける。

`cloth.py` の `PATTERN` が着物の寸法、`SET` が布の設定。`half=0.29` のように、最後に付けて変えられる。

## いろいろな動作(#278)

結果は第4回の `log.md`。動作は `moves.py` に名前を付けて書く。W は動作ごとの作業フォルダ `K/動作の名前`。ここでの K は、結び目の形 `knot.npz` と、顔の面 `face/F2.npz` を置いたキャッシュ。

|順|実行|内容|
|---|---|---|
|1|`run knot_shell.py 動作のフォルダ 着物.npz K/knot.npz`|帯の結び目の点を `knot.npz` に書く。布に当てるため。初めに1回だけ行う|
|2|`sh move_run.sh 動作の名前 knot=K/knot.npz`|体の動き(`move.py`)、着物の計算(`cloth.py`)、測定(`move_check.py`)、確認用の絵(`peek.py`)までを続けて行う。1つの動作に10〜30分|
|3|`SIDE=90 sh move_movie.sh W W/tied.npz 出力.mp4`|正面、斜め、右横、後ろの4方向を1つの映像にする。約10分|
|4|`run tile.py W/out 出力.png 列の数 左,上,幅,高さ v0-052 …`|映像用に描いた画像から、同じ範囲を切り出して並べる|
|5|`run move_collar.py W`|襟が胸に対して動いた量を測る|

`python move.py` だけを実行すると、体の動きだけを作れる。布の計算の前に、次の数値を見る。どれも、間の布が挟まれて崩れた所。

|表示|目安|
|---|---|
|手と胴・腿の最小のすき間|動いている間は6cm以上。触れるときは、布の厚み2.5cmを残す|
|ひじの近くと胴のすき間|動いている間は3cm以上|
|帯の下のふちとももの間(`fold` の動作だけ)|4cm以上。しゃがむときは腰を後ろへ傾ける|
|体が台に入り込んだ深さ|0に近いこと|

- `"legs": True` の動作では、足と腰の位置から脚の角度を求める。歩く、走る、段差は `gait()` で足運びを作る。
- ひざをついた姿勢の腰と足の位置は、`gnm kneel.py` で求めて `moves.py` に書き写す。
- `"fold": True` を付けると、ひざを深く曲げたときに、ももの裏とすねの裏の重なりを押しつぶす。
- `"intro"` は、映像に入れない準備の時間。床に寝る動作は、立って着付けた後に正座してから始める。
- `"hold": {"side": "right", "times": [(始め, 終わり)]}` を付けると、その間だけ、上前の端を親指の動きに合わせる。何度でもつかめる。つかむ所は `cloth.py` の `HELD`。
- 裾を持つ手は、ももの横に置く。手の目標に `("thigh", 付け根からの割合, 上へ向ける角度, すき間m)` を書くと、`beside()` が腕の角度を求める。手を前へ出して持つと、裾の端が流れて前が開く。
- 手の目標の4つ目に、前腕と胴のすき間(cm)を書ける。8cmを目安に空ける。
- 襦袢の身頃と袖は、`draw.py` が体の表面から4〜8mm外に張る。布の計算はしない。
- 裾よけも `draw.py` がコマごとに作る(`slip()`)。立ち姿で同じ高さにある両脚の輪を、1枚の布でまとめて包む。着物より外へ出る所は、着物の裏へ引き込む。引き込みすぎた所の肌を隠すため、両脚にも同じ布を張る。
- 床に手やひざをつく動作は、着物を計算する前に `move_support.py` で支えを測る。重心が、床に着いた手・ひざ・足で囲まれた範囲の外に続けて出ると、宙に浮いて見える。
- 片ひざを床につけたまま動かすときは、手の目標と一緒に `"right_knee": (ひざの点, 足首の点)` を書く。`plant()` が腰の高さと脚の形を求める。左手をひざ頭に置くときは `"left": ("cap", 前腕と胴のすき間cm, ひじ近くと胴のすき間cm)` と書く。
- 床を手で押すときは、手の目標に `"floor": {側: (x, y, 指先の向き)}` を書く。`press()` が、手のひら全体が床に着く腕の角度を求める。腕だけでは届かないことが多いので、`"give": {項目: 幅}` で、上体も一緒に動かす。手の向きだけを下に向ける書き方(`DOWN`)では、届かないまま指先だけが床に着くことがある。
- 手を着いたまま体を動かす間は、`"pinned": [(側, 始め, 終わり, x, y, 指先の向き)]` を書く。コマごとに腕を求め直すので、手が床の上を滑らない。続けて `(x, y, 指先の向き, 高さcm)` を書くと、そこまで手を持ち上げて運ぶ。姿勢づくりは約9分かかる。
- 片ひざをついたまま脚の決め方を切り替えるときは、`"knee_on": [(ひざの点, 始め, 終わり)]` を書く。ひざの皮膚は床から約2cm離す。0.5〜1.3cmでは、間の裾が床の下へ押し出されて崩れた。書かないと、切り替わる間にひざが床から浮く。
- ひざなどに置く手は、布が挟まれないように浮かせて計算する。計算の後で `gnm hand_on.py 動作のフォルダ 側 始め 終わり` を実行すると、着物の形を変えずに、手のひらを着物の上に乗せる。そのあと `move_check.py` で突き抜けを確かめ、変えたコマを `FRAMES` で描き直す。
- `move_support.py` は、指先だけが床に着いているコマと、手を着いたまま滑っているコマも表示する。
- お尻を床へ下ろすときは、先に両足を横へ抜く。足がお尻の下に残ると、間の布がつぶれて崩れる。

- 人の動きのデータから作る動作は、`../mocap/track.py` に書く。使い方は [`../mocap/README.md`](../mocap/README.md)(#284)。

## 作るときの注意

- Blender 4.5.18 では、布の設定「Rest Shape Key」が効かなかった。型紙の形から計算を始めて、元の長さを覚えさせる。
- 体の側の「Single Sided」(`use_culling`)を入れると、布が震えて肩へずり上がった。使わない。
- 丈には、肩から胸や背中へ回り込む長さを含める。忘れると、布が足りずに肩から引き下ろされる。
- 布の重さ `mass` は0.3より軽くしない。0.12や0.2では、布が肩へずり上がった。
- 腕と胴、前腕と帯の間は、2cmほど空ける。間に入った布が挟まると、着物全体が少しずつ引き上げられる。
- `under=襦袢.npz` を付けると、襦袢を障害物にできる。ただし、着物が絡んで崩れた。`skin` で体を太らせる方法を使う。

記事の図は `note_figures.py` で作る。描き終えた画像を並べるだけで、着物の計算はしない。
