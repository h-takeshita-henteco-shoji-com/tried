# YouTube に投稿する文面(へんロボの解説動画)

動画ID: ePVw92bAkmA(https://youtu.be/ePVw92bAkmA 、2026-12-30に公開)
動画: `~/henrobo-video/277/henrobo-277.mp4`(10分29秒)
サムネイル: `assets/thumbnail.jpg`
字幕: `~/henrobo-video/277/henrobo-277.srt`
作り方: 台本 `henrobo-script.md`、場面 `henrobo_scenes.py`、読みの表 `tts-readings.tsv`。画面は `code/hekkoki/comparison/kinu/explain.py` で作り、`~/henrobo-video/277/slides` に置いた。効果音は、ユーザーが用意したもの(リポジトリには置かない)。
声: へんロボは Irodori-TTS v5 Small(`code/henrobo/voice_lines_irodori.py`)。

## タイトル

3Dで、嫁と姑の顔を作り分けてみた【Blender】

## 説明

動画生成AIを使わず、Blenderで3Dの短編を作る連載の第3回です。題材は、昔話の「へっこき嫁さ」です。
第1回で嫁の「さよ」を作った手順を使い、姑の「きぬ」の顔を作りました。

今日の3つの問い
・さよの手順で、別の人の顔を作れるか
・別の人に見せるのは、形か、肌か。年上に見せるのは、形か、肌か
・自然に見えるしわは、どう作るか

結果
・髪と服を隠しても、さよときぬを見分けられた
・顔の形を変えると別の人に、肌の色としわを変えると年上に見えた
・しわは、自分で線を決めて描くより、見本の絵の濃淡ごと写すほうが自然に見えた

年齢と見分けは、制作者が一人で判断しました。見本の絵を先に見ているので、初めて見る人の答えとは違うかもしれません。

さよときぬは、架空の人物です。顔の見本は、画像生成AIで作った絵です。
プログラムと寸法の測定は、Claude Codeに任せました。

使ったもの
・3D: Blender、GNM(Google)
・見本の絵: Codexの画像生成
・へんロボの声: Irodori-TTS
・顔の見分け方の研究(紹介した論文): https://pmc.ncbi.nlm.nih.gov/articles/PMC7939092/

第1回「3Dの人物を作る方法を比べてみた」: https://youtu.be/xPbaDbChy6Q
第2回「3Dの人物に声を付けて、口の動きを合わせてみた」: https://youtu.be/vhARuuZ_Jw0
記事(note): https://note.com/tried_hs/n/ne67a89794cb8
コードと記録: https://github.com/h-takeshita-henteco-shoji-com/tried/tree/main/code/hekkoki/comparison/kinu

チャプター
0:00 できた二人の顔
0:36 顔だけで見分けられる二人が必要
1:21 全15回の中の、今日の話
1:40 今日の3つの問い
2:14 結論と、検証の一覧
2:46 検証1 きぬの見本を決める
4:08 検証2 さよの手順で、別の人を作る
5:18 検証3 形と肌を入れ替える
6:36 検証4 しわを足す
8:30 検証5 髪と着物を隠して見分ける
9:21 まとめ
10:17 詳しい記録

## タグ

Blender, 3DCG, 3Dキャラクター, キャラクターデザイン, 顔の作り方, GNM, 画像生成AI, へっこき嫁さ, 昔話, AI

## 再生リスト

第1回の `youtube.md` に書いた再生リストの5本目に足す: https://www.youtube.com/playlist?list=PLAkzEnc6DG60
