# YouTube に投稿する文面(へんロボの解説動画)

動画: `~/henrobo-video/276/henrobo-276.mp4`(13分55秒)
サムネイル: `assets/thumbnail.jpg`
字幕: `~/henrobo-video/276/henrobo-276.srt`
作り方: 台本 `henrobo-script.md`、場面 `henrobo_scenes.py`、読みの表 `tts-readings.tsv`。画面は `code/hekkoki/comparison/video_slides.py` で作り、`~/henrobo-video/276/slides` に置いた。章の始まりの効果音は、ユーザーが用意したもの(リポジトリには置かない)。
声: Irodori-TTS v5 Small(`code/henrobo/voice_lines_irodori.py`)。

動画ID: xPbaDbChy6Q(https://youtu.be/xPbaDbChy6Q 、2026-12-28に公開)

## タイトル

動画生成AIを使わずに、3Dの人物を作る方法を比べてみた【Blender】

## 説明

動画生成AIを使わず、Blenderで3Dの短編を作る連載の第1回です。題材は、昔話の「へっこき嫁さ」です。
前回の歴史ドラマは、従量課金の動画生成サービスで作りました。セリフを言う人をAIが間違えたり、思った構図にならなかったりするたびに作り直し、利用料が増えました。この利用料を節約するため、人物を3Dで作ることにしました。
今回は、3Dの人物の土台(体と顔の形)の作り方を、7つの方法で比べました。

選ぶ条件
・見本の人物に似せられるか
・一部だけを直せるか
・会話や家事の場面で動かせるか

結果
・Googleが公開している人体のデータ、GNM Bodyを使うことに決めた
・体は、正面と横の輪郭を見て43項目を直すと、見本に近づいた
・顔は、見本の絵を肌に貼ると、見本の女性に見えた
・肩幅だけを5%広げても、顔と髪は変わらなかった
・着物を着せて、約13秒の会話の場面を作れた

人物の顔の見本は、画像生成AIで作った架空の人物です。肌の色も、この絵から作りました。
プログラムは、CodexとClaude Codeに書いてもらいました。へんロボの声は、AIの音声合成(Irodori-TTS)です。

記事(note): https://note.com/tried_hs/n/n22d0e929df01
前回の歴史ドラマ「値切らなくていい店」: https://youtu.be/kJqzbpC7Qts
コードと記録: https://github.com/h-takeshita-henteco-shoji-com/tried/tree/main/code/hekkoki/comparison

チャプター
0:00 3Dで作った、さよ
0:26 動画生成AIの利用料を節約したい
1:24 全15回で、昔話を3Dの短編にする
1:39 3Dの人物の作り方と、選ぶ条件
2:46 結論と、検証の一覧
3:40 検証1 7つの方法で作る
5:03 検証2 体の形を合わせる
6:11 検証3 顔の形を合わせる
6:55 検証4 見本の絵を肌に貼る
7:35 検証5 肩幅だけを広げる
8:37 検証6 まばたきをさせる
9:10 検証7 着物を着せる
9:57 検証8 会話の場面を作る
11:01 検証9 採点する
11:55 検証10 描く時間を測る
12:39 まとめ
13:38 次回

## タグ

Blender, 3DCG, GNM Body, MakeHuman, 3Dキャラクター, Claude Code, Codex, 着物, へっこき嫁さ, AI

## 再生リスト

前回の歴史ドラマと、「へっこき嫁さ」の動画をまとめる。第2回からは、後ろに足す。
URL: https://www.youtube.com/playlist?list=PLAkzEnc6DG60 (2026-12-28に作成)

1. 歴史ドラマ「値切らなくていい店」(本編): https://youtu.be/kJqzbpC7Qts
2. 動画生成AIと音声生成AIを6つの基準で比べてみた(解説): https://youtu.be/yjXAE0oIHRo
3. 動画生成AIを使わずに、3Dの人物を作る方法を比べてみた【Blender】(この回): https://youtu.be/xPbaDbChy6Q

### 再生リストのタイトル

AIと作る歴史ドラマと昔話【動画生成AI／Blender】

### 再生リストの説明

AIと一緒に、江戸時代を舞台にした動画を作っています。完成した作品と、作り方の解説をまとめた再生リストです。

歴史ドラマ「値切らなくていい店」
のちの三越につながる呉服店、越後屋を開いた三井高利の話です。複数の動画生成AIと音声生成AIを組み合わせて、10分のドラマにしました。使ったAIを6つの基準で比べた解説動画もあります。

昔話「へっこき嫁さ」(制作中)
動画生成AIを使わず、無料の3D制作ソフトBlenderで短編を作ります。人物、着物、表情、声、家や村を1つずつ検証し、その結果を動画で報告します。

解説は、へんロボが担当します。うまくいかなかったことや、まだできていないことも、そのままお伝えします。

制作の記録(note): https://note.com/tried_hs

「のちの三越につながる」は、三井広報委員会の「[日本初の百貨店、三越のはじまり](https://www.mitsuipr.com/history/columns/058/)」などで確かめた。
