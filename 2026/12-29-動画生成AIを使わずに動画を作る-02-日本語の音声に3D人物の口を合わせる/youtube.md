# YouTube に投稿する文面(へんロボの解説動画)

動画: `~/henrobo-video/280/henrobo-280.mp4`(12分44秒)
サムネイル: `assets/thumbnail.jpg`
字幕: `~/henrobo-video/280/henrobo-280.srt`
作り方: 台本 `henrobo-script.md`、場面 `henrobo_scenes.py`、読みの表 `tts-readings.tsv`。画面は `code/hekkoki/comparison/lips/explainer_slides.py` で作り、`~/henrobo-video/280/slides` に置いた。効果音は、ユーザーが用意したもの(リポジトリには置かない)。
声: へんロボは Irodori-TTS v5 Small(`code/henrobo/voice_lines_irodori.py`)。

動画ID: vhARuuZ_Jw0(https://youtu.be/vhARuuZ_Jw0 、2026-12-29に公開)

## タイトル

3Dの人物に声を付けて、口の動きを合わせてみた【Blender】

## 説明

動画生成AIを使わず、Blenderで3Dの短編を作る連載の第2回です。題材は、昔話の「へっこき嫁さ」です。
第1回で作った3Dの人物「さよ」に、AIで作った日本語の声を付け、その声に口の動きを合わせました。

今日の3つの問い
・人物に合う声を、AIで作れるか
・口の動きを、声に合わせられるか
・必死なセリフが、必死に見えるか

結果
・声の特徴と話し方を文章で伝えて、人物に合う声を作れた
・口は、音ごとの時刻に合わせて形を切り替えると、「ば」や「ま」で唇が閉じた
・必死なセリフは、口が声に合うだけでは足りず、眉、目元、口元にも力を入れた

試したのは、さよの3つのセリフだけです。早口や長いセリフで口が合うかは、まだ分かりません。

声は、すべてAIの音声合成です。実在の人の声は使っていません。さよの顔の見本は、画像生成AIで作った架空の人物です。
プログラムと、時刻や寸法の測定は、Claude Codeに任せました。

使ったもの
・声: Qwen3-TTS、Irodori-TTS
・音ごとの時刻: Montreal Forced Aligner と日本語のモデル(McAuliffe、Sonderegger、CC BY 4.0)
・3D: Blender、GNM(Google)

記事(note): https://note.com/tried_hs/n/n3618a892729c
第1回「3Dの人物を作る方法を比べてみた」: https://youtu.be/xPbaDbChy6Q
コードと記録: https://github.com/h-takeshita-henteco-shoji-com/tried/tree/main/code/hekkoki/comparison/lips

チャプター
0:00 さよに声を付けた場面
0:49 動画生成AIの利用料を節約したい
1:39 全15回の中の、今日の話
2:19 今日の3つの問い
2:49 結論と、検証の一覧
3:19 検証1 声を作る
5:07 検証2 口の動かし方(方法)
6:18 検証2 口の動かし方(結果)
8:00 検証3 叫ぶ口の大きさを決める
9:12 検証4 表情を付ける
10:36 検証5 会話の場面に入れる
11:34 まとめ
12:32 詳しい記録

## タグ

Blender, 3DCG, リップシンク, 音声合成, Qwen3-TTS, Irodori-TTS, Montreal Forced Aligner, 3Dキャラクター, へっこき嫁さ, AI

## 再生リスト

第1回の `youtube.md` に書いた再生リストの4本目に足した: https://www.youtube.com/playlist?list=PLAkzEnc6DG60
