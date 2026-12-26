# 第2案の声を別のモデルで使う

[音声と映像を比べる](index.html)

第2案の声をほかのモデルでも使えた。
演技の間を残すには、先にBillで読ませる方法が向いていた。
台詞から直接作る場合は、MiniMaxでも声の低さが残った。

## 見本にない台詞を試した理由

見本と同じ文章だけでは、別の場面でも使えるか判断しにくい。
そこで脚本第6稿の第4場から二つの台詞を選んだ。
読み違いを避けるため、「値」と「匁」はひらがなにした。

- 見本と同じ台詞「同じ品物じゃぞ。なぜ、買う人によってねが違うのじゃ。」
- 新しい台詞「八もんめで売れるものなら、初めから八もんめで売ればよいではないか。」

[第2案](../design-2.mp3)はQwen3で作った約6秒の声。
音声の生成と変換にはすべてfal.aiを使った。
比較用の音声は、再生時の音量がおおむねそろうように調整した。

## Billの演技を残す

[Eleven v3 Dialogue](https://fal.ai/models/fal-ai/elevenlabs/text-to-dialogue/eleven-v3/api)でBillを指定し、日本語で一人分ずつ生成した。
[Chatterbox](https://fal.ai/models/fal-ai/chatterbox/speech-to-speech/api)で、Billの声を第2案の声に変換した。

最初は「違うのじゃ」の語尾が短く聞こえた。
そこでBillの音声の末尾に0.55秒の無音を足してから変換した。
再試行では最後の「じゃ」まで聞き取れた。
「八匁」では、前半と後半を分けるBillの間が残った。

「売れるものなら」の後の間を測った。
Billは0.56秒、変換後は0.57秒、MiniMaxは0.74秒だった。
音量が−37デシベルを下回る時間を無音とみなした。

今回は一人ずつの台詞で試した。複数人の声が重なる場面は未検証。

## 見本の声で直接読ませる

[MiniMaxの声の登録](https://fal.ai/models/fal-ai/minimax/voice-clone/api)には10秒以上の見本が必要だった。
第2案に[もう一つの台詞](../second.mp3)をつないで約10.6秒にした。
登録時の試聴にはSpeech 02 HDを使った。
「ね」と「が」の間に不自然な間が入った。

登録した声を[Speech 2.8 HD](https://fal.ai/models/fal-ai/minimax/speech-2.8-hd/api)に指定した。
日本語を選ぶと「ねが」が続けて聞こえた。
「八匁」では後半を一息で言い切るように聞こえた。

## 映像で声を試す

[声の登録](https://fal.ai/models/fal-ai/kling-video/create-voice/api)には第2案の最初の音声だけを使った。
[Kling v4](https://fal.ai/models/kling/v4/reference-to-video/api)に登録した声を指定した。
口元を確認できるよう、架空の商人一人の胸から上を映すよう頼んだ。
映像は横長の720pで、長さは6秒にした。

### 映像の指示文

One continuous locked medium close-up, a fictional sixty-two-year-old Japanese cloth merchant in a plain indigo kosode with a period chonmage inside a quiet 17th century wooden fabric shop. Warm daylight from the side, folded cloth on shelves, naturalistic historical drama. His mouth stays clearly visible. He looks just off camera at a young apprentice and speaks only in Japanese in the voice @Voice1, calmly, with a short pause after the first phrase: 「同じ品物じゃぞ。なぜ、買う人によって値が違うのじゃ。」 No other speakers, no music, no subtitles, no lettering, no on-screen text.

### 結果

日本語で最後まで話した。見本の「なぜ」の後の息継ぎも似ていた。
0.5秒ごとに確認した12枚には字幕がなかった。
台詞は見本と同じ。別の台詞でも同じ声になるかは未確認。

## 今回の費用

1ドル150円で約376円と見積もった。請求確定額とは異なる場合がある。

- MiniMaxの声の登録と試聴が約225円。
- Klingの声の登録と6秒の映像が約142円。
- 声の変換3回と追加の読み上げを合わせて約8円。

各項目は個別に丸めた。前回までに用意した音声の費用は含めていない。
