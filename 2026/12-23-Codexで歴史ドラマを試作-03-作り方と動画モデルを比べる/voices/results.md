# 日本語の声を聴き比べる

[比較画面を開く](compare.html) ｜ [全28本を続けて聴く](all.mp3)

最初に、店員の「お天道様」と、問いの「同じ値」に注目したい。
読み方を比べるため、全モデルに同じ漢字交じりの文を渡した。
各原稿につき1回生成し、聴き比べ用に音量を調整した。
話す速さや間は変えていない。

## 聴いて気づいたこと

- Eleven v4は、店員の呼びかけで「ほら」の後に息を置く。おきぬの語尾が柔らかい。
- Eleven v3 Dialogueは、店員の台詞が短くまとまった。今回は一人ずつ録り、掛け合いは試していない。
- Geminiは「同じ値」を「おなじね」と読んだ。一方、「お天道様」は「おてんどさま」に近く聞こえた。
- MiniMaxも「値」は「ね」。店員の「いい色」は「いいしょく」に聞こえた。
- Qwenはおきぬの台詞の後に笑い声を足した。語りの「同じ布を買っても」が聞き取りにくかった。
- Kotobaは語りが明瞭だった。店員の「お天道様」の部分では音が崩れた。
- Kokoroは店員の台詞に間があり、語りでも句ごとに区切る。「同じ値」は「あたい」に聞こえた。

「値」を「ね」と読む役では、次回は「おなじねで」と仮名で指定したい。
ここでの評価は選んだ声と今回の出力に限る。

## 使用した声と費用

下の表は全28本の再生順にも対応する。
店員を上から7人分聴いた後、おきぬ、問い、語りの順に進む。
声の名前を押すと個別に再生できる。

| モデルと公式仕様 | 店員 | おきぬ | 問い | 語り | 4本の推計 |
|---|---|---|---|---|---:|
| [Eleven v4](https://fal.ai/models/elevenlabs/tts/eleven-v4/api) | [Liam](audio/1-1.mp3) | [Sarah](audio/1-2.mp3) | [George](audio/1-3.mp3) | [Brian](audio/1-4.mp3) | 約1.21円 |
| [Eleven v3 Dialogue](https://fal.ai/models/fal-ai/elevenlabs/text-to-dialogue/eleven-v3/api) | [Liam](audio/2-1.mp3) | [Sarah](audio/2-2.mp3) | [George](audio/2-3.mp3) | [Brian](audio/2-4.mp3) | 約1.52円 |
| [Gemini 3.8 Flash TTS](https://fal.ai/models/google/gemini-3.8-flash-tts/api) | [Puck](audio/3-1.mp3) | [Kore](audio/3-2.mp3) | [Charon](audio/3-3.mp3) | [Iapetus](audio/3-4.mp3) | 約0.68円 |
| [MiniMax Speech 2.8 HD](https://fal.ai/models/fal-ai/minimax/speech-2.8-hd/api) | [Japanese_GentleButler](audio/4-1.mp3) | [Japanese_DependableWoman](audio/4-2.mp3) | [Japanese_IntellectualSenior](audio/4-3.mp3) | [Japanese_GentleButler](audio/4-4.mp3) | 約1.52円 |
| [Qwen3-TTS 1.7B](https://fal.ai/models/fal-ai/qwen-3-tts/text-to-speech/1.7b/api) | [Ryan](audio/5-1.mp3) | [Ono_Anna](audio/5-2.mp3) | [Uncle_Fu](audio/5-3.mp3) | [Aiden](audio/5-4.mp3) | 約54.00円 |
| [Kotoba TTS v2](https://fal.ai/models/kotoba-technologies/kotoba-tts/v2/tts/ws/api) | [male-01](audio/6-1.mp3) | [female-01](audio/6-2.mp3) | [male-01](audio/6-3.mp3) | [female-01](audio/6-4.mp3) | 約0.68円 |
| [Kokoro Japanese](https://fal.ai/models/fal-ai/kokoro/japanese/api) | [jm_kumo](audio/7-1.mp3) | [jf_alpha](audio/7-2.mp3) | [jm_kumo](audio/7-3.mp3) | [jf_tebukuro](audio/7-4.mp3) | 約12.00円 |

合計は約0.4774米ドル。1ドル150円換算で約71.6円。
fal.aiの応答にある課金単位と単価から推計した。確定請求額は未確認。
Kotobaは送信した日本語のデータ量から計算した。
QwenとKokoroは短文でも各回の課金単位が1だった。
表では各回を1,000文字分として計算した。

## 原稿

1. ほら、お天道様にかざすと、いい色でしょう。
2. あの子、この色に目がなくってねえ。
3. なぜ、同じ値で売らぬのじゃ。
4. およそ三百五十年前の江戸では、同じ店で、同じ布を買っても、値切る腕で値段が変わることがありました。
