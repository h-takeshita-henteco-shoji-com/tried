# YouTube に投稿する文面(へんロボの解説動画)

動画ID: xyxOxGiURRY(https://youtu.be/xyxOxGiURRY 、2027-01-01に公開)
動画: `~/henrobo-video/278/henrobo-278.mp4`(12分28秒)
サムネイル: `assets/thumbnail.jpg`
字幕: `~/henrobo-video/278/henrobo-278.srt`
作り方: 台本 `henrobo-script.md`、場面 `henrobo_scenes.py`、読みの表 `tts-readings.tsv`。画面は `code/hekkoki/comparison/kimono/explain.py` で作り、`~/henrobo-video/278/slides` に置いた。効果音は、ユーザーが用意したもの(リポジトリには置かない)。
声: へんロボは Irodori-TTS v5 Small(`code/henrobo/voice_lines_irodori.py`)。

## タイトル

着物を着た3Dの人物に、15の動作をさせてみた【Blender】

## 説明

動画生成AIを使わず、Blenderで3Dの短編を作る連載の第4回です。題材は、昔話の「へっこき嫁さ」です。
嫁の「さよ」に着物を着せ、歩く、物を取る、正座する、起き上がるなど、15の動作をさせました。

今日の3つの問い
・着物は、なぜ崩れるのか
・着物を崩さずに、自然な動作にできるか
・起き上がる動作は、なぜ宙に浮いて見えたのか

結果
・多くは、手と腰のように体の2か所が近づき、間の布を挟むためだった。腕を振る動作だけは、布の計算を直した
・腕を体の横に下ろしても、14の動作は崩れなかった。横になる動作は、すき間を空けて直した
・起き上がる途中、体が手や足で支えられていなかった。手のひらとひざで支える動きに変えた

直していない所もあります。起き上がる途中を右横から見ると、着物の下の裾よけが、白いズボンのように見えます。
着物と髪型が江戸時代に合うかは、確かめていません。

さよは、架空の人物です。
プログラムと測定は、Claude Codeに任せました。動きが自然に見えるかは、制作者が判断しました。

使ったもの
・3D: Blender、GNM(Google)
・へんロボの声: Irodori-TTS

第1回「3Dの人物を作る方法を比べてみた」: https://youtu.be/xPbaDbChy6Q
第2回「3Dの人物に声を付けて、口の動きを合わせてみた」: https://youtu.be/vhARuuZ_Jw0
第3回「3Dで、嫁と姑の顔を作り分けてみた」: https://youtu.be/ePVw92bAkmA
記事(note): https://note.com/tried_hs/n/n326a5e9e3fdb
コードと記録: https://github.com/h-takeshita-henteco-shoji-com/tried/tree/main/code/hekkoki/comparison/kimono

チャプター
0:00 できた動き
0:40 どの動作で着物が崩れるか
1:29 全15回の中の、今日の話
1:52 今日の3つの問い
2:25 結論と、検証の一覧
3:11 検証1 15の動作をさせる
4:45 検証2 着物が崩れた原因を直す
6:35 検証3 腕を自然な位置に戻す
7:57 検証4 脚の見え方を減らす
8:53 検証5 起き上がる動作を直す
10:59 まとめ
12:16 詳しい記録

## タグ

Blender, 3DCG, 3Dキャラクター, 着物, クロスシミュレーション, 布の計算, GNM, へっこき嫁さ, 昔話, AI

## 再生リスト

第1回の `youtube.md` に書いた再生リストの6本目に足した: https://www.youtube.com/playlist?list=PLAkzEnc6DG60
