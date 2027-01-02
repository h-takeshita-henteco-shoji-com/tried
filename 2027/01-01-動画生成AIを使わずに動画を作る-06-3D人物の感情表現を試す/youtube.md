# YouTube に投稿する文面(へんロボの解説動画)

動画ID: nyYLFTAZ9oY(https://youtu.be/nyYLFTAZ9oY 、2027-01-02に公開)
動画: `~/henrobo-video/279/henrobo-279.mp4`(11分53秒)
サムネイル: `assets/thumbnail.jpg`
字幕: `~/henrobo-video/279/henrobo-279.srt`
作り方: 台本 `henrobo-script.md`、場面 `henrobo_scenes.py`、読みの表 `tts-readings.tsv`。画面は `code/hekkoki/comparison/emotion/explain.py` で作り、`~/henrobo-video/279/slides` に置いた。効果音は、ユーザーが用意したもの(リポジトリには置かない)。
声: へんロボは Irodori-TTS v5 Small(`code/henrobo/voice_lines_irodori.py`)。

## タイトル

着物を着た3Dの人物に、おならと笑いを我慢させてみた【Blender】

## 説明

動画生成AIを使わず、Blenderで3Dの短編を作る連載の第6回です(第5回は記録だけで、動画はありません)。題材は、昔話の「へっこき嫁さ」です。
嫁の「さよ」に、台詞なしで、おならと笑いを我慢させました。顔と体の動きだけで、どこまで伝わるかを確かめます。

今日の3つの問い
・顔と肩の動きだけで、気持ちは伝わるか
・何を我慢しているかは、どうすると伝わるか
・笑いの我慢では、体をどう動かすとよいか

結果
・15の表現のうち、12が狙いどおりに伝わった。伝わらなかった3つは、どれも我慢の表現だった
・おならの我慢では、脚をよじる動きが便意をこらえていることを、愛想笑いが隠していることを伝えた。おならだとまでは、伝わらなかった
・笑いの我慢は、体を大きく揺らすと、普通に笑っているように見えた。小さく動かすと、制作者には、こらえているように見えた

伝わったかどうかは、新しい会話で始めたClaudeに、映像のコマを見せて答えさせ、最後に制作者が映像を見て判断しました。答えは1本につき1つなので、目安です。

さよは、架空の人物です。
映像を作る作業は、Claude Codeに任せました。

使ったもの
・3D: Blender、GNM(Google)
・体の動き: Kimodo(NVIDIA)
・へんロボの声: Irodori-TTS
・恥ずかしさの表情の研究: Keltner (1995) https://greatergood.berkeley.edu/dacherkeltner/docs/keltner.embarrassment.jpsp.1995.pdf

第1回「3Dの人物を作る方法を比べてみた」: https://youtu.be/xPbaDbChy6Q
第2回「3Dの人物に声を付けて、口の動きを合わせてみた」: https://youtu.be/vhARuuZ_Jw0
第3回「3Dで、嫁と姑の顔を作り分けてみた」: https://youtu.be/ePVw92bAkmA
第4回「着物を着た3Dの人物に、15の動作をさせてみた」: https://youtu.be/xyxOxGiURRY
記事(note): https://note.com/tried_hs/n/n8f2428c644a0
コードと記録: https://github.com/h-takeshita-henteco-shoji-com/tried/tree/main/code/hekkoki/comparison/emotion

チャプター
0:00 できた動き
0:32 おならと笑いを我慢させる理由
1:27 全15回の中の、今日の話
1:48 今日の3つの問い
2:19 結論と、確かめ方
3:13 検証1 顔と肩で、15の表現を作る
4:43 検証2 我慢している顔を直す
5:48 検証3 体の動きを、文章から作る
7:12 検証4 顔と体のどちらが伝えているか
8:48 検証5 笑いの我慢で、動きを小さくする
10:34 まとめ
11:39 詳しい記録

## タグ

Blender, 3DCG, 3Dキャラクター, 表情, フェイシャルアニメーション, モーション生成, Kimodo, GNM, へっこき嫁さ, 昔話, AI

## 再生リスト

第1回の `youtube.md` に書いた再生リストの7本目に足した: https://www.youtube.com/playlist?list=PLAkzEnc6DG60
