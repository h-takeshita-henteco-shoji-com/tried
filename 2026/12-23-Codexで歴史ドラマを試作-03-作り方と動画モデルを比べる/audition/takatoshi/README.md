# 三井高利の声を作る

[前回のBillと新しい3案を聴き比べる](index.html)

62歳の高利が若い店員に問いかける場面を選んだ。
年齢と台詞をそろえ、声の低さや話す速さを変えた。
3案とも、実在の人物の録音は使っていない。

## 声を作る

「値」を「ね」と読ませるため、次の表記で入力した。

> 同じ品物じゃぞ。なぜ、買う人によってねが違うのじゃ。

[fal.aiで声を設計する機能](https://fal.ai/models/fal-ai/qwen-3-tts/voice-design/1.7b/api)を使った。
Qwen3の1.7B版で、言語は Japanese にした。
出力の長さを制限する max_new_tokens は400にした。

### [第1案　重みのある低音](design-1.mp3)

> Native Japanese male, early sixties. A wise Edo period merchant with a rich low baritone, slightly gravelly breath, patient measured pace. Firm but calm. He addresses a single young clerk, sounding him out gently. Pause after the first sentence. Clear, intimate studio sound.

### [第2案　穏やかな主人](design-2.mp3)

> Native Japanese male voice aged about sixty-two, warm resonant mid-low pitch, soft with a trace of age. An affectionate, thoughtful mentor, almost smiling as he asks a sincere question, speaking slowly and quietly in Japanese. Clean recording, clear diction.

### [第3案　歯切れのよい商人](design-3.mp3)

> Japanese male merchant in his early sixties. An alert, worldly, confident voice, slightly husky, medium low register, lively conversational pace. Crisp spontaneous Japanese, a touch of dry wit. A quick assertion followed by a probing question. Natural close microphone.

## 別の台詞でも試す

穏やかな問いかけから、商売の決断を語る口調に変えてみた。

> [一つ売ってもうけが減るなら、二つ、三つと売ればよい。](second.mp3)

第2案の声を使った。語尾は最初の台詞よりも短い。
役に合うかは、掛け合いでも確かめたい。

### 保存した声を使う手順

次の台詞でも声をそろえるため、3案の特徴を保存した。
[声の特徴を取り出す機能](https://fal.ai/models/fal-ai/qwen-3-tts/clone-voice/1.7b/api)に、各案の生成音声と最初の台詞を渡した。

1. settings にある voice-1.safetensors から voice-3.safetensors のうち、使いたい案を選ぶ。
2. そのファイルをfal.aiに送り、受け取ったURLを控える。
3. [読み上げ機能](https://fal.ai/models/fal-ai/qwen-3-tts/text-to-speech/1.7b/api)の speaker_voice_embedding_file_url にそのURLを指定する。
4. reference_text には「ね」を含む最初の台詞を入れる。
5. text に新しい台詞を入れる。言語と長さの設定は初回にそろえる。

保存したファイルはQwen3用。Eleven v3 Dialogueの声の番号には使えない。

## 費用の目安

読み上げは計4回で0.36ドル。声の特徴の保存は3件で0.0024ドル。
1ドル150円で約54円と見積もった。比較用のBillは前回の音声を使った。
