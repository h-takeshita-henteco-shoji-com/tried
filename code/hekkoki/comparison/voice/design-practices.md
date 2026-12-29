# Qwen3-TTSを使った声の設計のプラクティス

作成日: 2026-12-29
対象モデル: `Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign`

## 要点

声の設計は、説明文を一度で完成させる作業ではない。次の3つを繰り返す作業である。

1. 耳で確かめられる特徴を、英語か中国語で具体的に書く。
2. seedを変えて10本作り、全体の傾向を聞く。
3. 説明文を1か所だけ直し、また10本作る。

気に入った声が出たら、その音声を見本にして固定する。説明文だけでは、同じ声を再現できないためである。

## 根拠の区別

このメモの内容は、確かさが3段階に分かれる。

| 印 | 意味 |
| --- | --- |
| [資料] | 公開資料かソースコードで確認した |
| [試聴] | 実際に生成した音声を聞いた感想に基づく |
| [仮説] | 資料と試聴からの推定。効果は未確認 |

## 前提となるしくみ

- **説明文は、声の範囲を決めるだけである。** その範囲の中から、乱数が1人を選ぶ。[資料: [検証記事](https://abhilakshsinghreen.com/blog/consistent-voices-with-qwen3-tts)]
- **seedを固定しても、文章を変えると声はずれる。** 同じ設定と同じ文章なら、同じ音声になる。[資料: 同上]
- **説明文を変えると、同じseedでも話者が変わることがある。** 1本ずつではなく、10本の傾向で比べる。[仮説]

## 説明文(instruct)の書き方

### 書く項目

次の順に書くと、抜けが出にくい。

| 項目 | 書き方 | 例 |
| --- | --- | --- |
| 年齢と性別 | 年代で書く | `A woman in her mid-20s.` |
| 声質 | 2〜3語に絞る | `Soft, delicate, slender voice` |
| 高さ | 基準を付ける | `slightly high-pitched for an elderly woman` |
| 声量 | 必要なときだけ書く | `with low volume` |
| 速さ | 大まかな言葉で書く | `slightly faster than average` |
| 話し方 | 動作で書く | `sentence endings that trail off quietly` |
| 場面 | 誰に話すかを書く | `like an everyday chat with a neighbor` |

### 原則

1. **英語か中国語で書く。** 指針が挙げる言語はこの2つだけである。出力が日本語でも変わらない。[資料: [OCDevel](https://ocdevel.com/blog/20260302-qwen-tts-voice-cloning)]
2. **主観的な言葉を避ける。** `nice` や `normal` では、結果が安定しない。[資料: 同上]
3. **強調を重ねない。** `very, very deep` と書いても、`deep` と変わらない。[資料: 同上]
4. **秒数で指定しない。** 「5秒以内」は効かない。「ゆっくり」などの大まかな言葉を使う。[資料: 同上]
5. **性格は音の特徴に置き換える。** 「気が弱い」は、声量、ためらい、語尾の弱さで表す。[仮説]
6. **似た意味の言葉を重ねない。** `husky`、`gravelly`、`rough`、`raspy` を並べると、かすれが強く出すぎるおそれがある。[仮説。ただし、4つとも使った版3が、きぬの声として採用された。1例だけの反例]
7. **否定形を使わない。** `not breathy` と書くと、`breathy` のほうに引かれるおそれがある。[仮説]
8. **引っ張り合う指定に注意する。** 「低い」と「細い」、「高め」と「高齢」は両立しにくい。[仮説]

## 読み上げる文章(text)の書き方

文章も、声の印象を左右する。説明文だけで直そうとせず、文章も合わせて直す。

- **人物に合う内容にする。** 説明文と食い違うと、声が安定しにくい。[資料: [ElevenLabsの手引き](https://elevenlabs.io/docs/creative-platform/voices/voice-design)。別製品の指針]
- **1文以上の長さにする。** 短い語句だけでは、声の特徴が出にくい。[資料: 同上]
- **息切れを避けたいときは、読点と短い文を減らす。** 区切りが息継ぎを増やすためである。[仮説]
- **気弱さを出したいときは、言いよどみを入れる。** 「あの」「えっと」などを使う。[仮説]

## 聞こえ方から直す

一度に直すのは1か所だけにする。複数を同時に変えると、どれが効いたか分からなくなる。

| 聞こえ方 | 疑う言葉 | 直し方 | 根拠 |
| --- | --- | --- | --- |
| 若い | 高めの音域、速め、`full` | 年齢を10歳上げる。高さに `for an elderly woman` を付ける | 症状も直し方も[試聴]。50代の人物に70代と書いて、狙いどおりになった(1例) |
| 息切れしている | `breathy`、`thin`、`tremor`、`weakened` | これらを外し、`steady` と `well supported` を入れる | 症状は[試聴]、直し方は[仮説] |
| ず太い | `medium-low pitch`、`warm`、`mellow` の重なり | `delicate, slender` と `light resonance` に替える | 症状は[試聴]、直し方は[仮説] |
| 高い、硬い | `slightly high-pitched`、`light`、`clear` | 高さを1段下げ、`smooth, gently rounded` を入れる | 要望は[試聴]、直し方は[仮説] |
| 低すぎる | `gravelly`、`rough` | 外す | [仮説] |
| 幼い | `girl`、`cute`、高めの音域 | `woman in her mid-20s` とし、高さの指定を外す | [仮説] |

高齢者の声は、特に外れやすい。英語での研究では、公開モデル7種類のうち4種類で、再現が偶然の水準を下回った。日本語でも同じかは分からない。[資料: [論文](https://arxiv.org/html/2611.19030v1)]

## 設定の値

最初は既定値のまま使う。説明文とサンプリングを同時に変えると、原因を切り分けられないためである。

| 項目 | 値 | 理由 |
| --- | --- | --- |
| `language` | `Japanese` | 読み上げる文章の言語を明示する |
| `temperature` | 0.9 | 既定値 [資料: qwen-ttsのソースコード] |
| `subtalker_temperature` | 0.9 | 既定値 [資料: 同上]。音の細部の揺れを抑えたいときは0.7を試す [仮説] |
| `max_new_tokens` | 512 | 約41秒分。1秒あたり約12.5トークンで計算した。生成が止まらないときの待ち時間を抑える |

次のものはIrodori-TTS用なので、Qwen3-TTSでは使わない。

- `cfg_scale_voice`
- 角かっこのタグ(`[calm]` など)
- 声の説明と話し方の説明を分ける2つの欄

## 作業の手順

1. **設定ファイルに `text` と `instruct` を書く。**
2. **読み込みを確認する。** `./run_seeds.sh 設定.yaml --dry-run`
3. **seed 0〜9で10本を作る。** `./run_seeds.sh 設定.yaml`
4. **10本の傾向を聞く。** 1本でも合う声があれば、説明文は変えずにその声を採用する。
5. **合う声がなければ、説明文を1か所だけ直す。** 直したら手順3に戻る。
6. **採用した声を保管する。** wav、同じ名前の `.yaml`、読み上げた文章をまとめて残す。

何度直しても合わない場合は、`model: voxcpm` に替えて同じ説明文を試す。

## 声の固定

採用した声で別の文章を読ませるには、Baseモデルでの複製が必要である。[資料: [検証記事](https://abhilakshsinghreen.com/blog/consistent-voices-with-qwen3-tts)]

1. 採用したwavと、その文章を用意する。
2. Baseモデル(`Qwen/Qwen3-TTS-12Hz-1.7B-Base`)の `create_voice_clone_prompt` に渡す。
3. 返ってきた値を `generate_voice_clone` に渡し、文章ごとに生成する。

この手順は `adopted_lines.py` に書いた。

見本の感情や抑揚は、複製した声にも写る。息切れや癖のない音声を見本に選ぶ。[資料: [CapTalk](https://arxiv.org/html/2604.08363)]

採用した2つの声で確かめると、叫ぶ台詞が弱くなった。小声や日常会話の見本では、大きな声が出ない。[試聴]

Baseモデルは話し方の指示を受け取れないので、台詞はIrodori-TTS v5 Smallで生成することにした。採用した声を `ref_wav` に渡し、話し方をタグと `style_caption` で指示する(`calling.py`、`shout.py`)。[試聴]

- 強く叫ばせると、声が高くなりすぎて別人に聞こえる。さよ(採用した声は253Hz)では、495Hzは別人、419Hzはギリギリだった。
- 「叫ぶ」より「必死に頼む」のように、人柄に合う気持ちで指示したほうが、本人らしさと勢いが両立した。
- 出力の大きさは、小声の台詞も叫ぶ台詞も約−15 LUFSでそろう。大きさの差は、後から付ける。

## 説明文の採用した版

採用した音声と設定は、`~/Library/Caches/tried/275-ai-21/voice/adopted/` に置いた(リポジトリには入れていない)。どちらもseed 1、サンプリングは既定値。

### きぬ: 70代女性、嗄れ声、普段の会話

人物は50代。説明文だけを70代にすると、イメージどおりになった。

```yaml
text: さっきスーパーに行ったらお隣の奥さんにばったり会って、つい話し込んじゃったのよ。それでお昼はもう食べたの？

instruct: |-
  An elderly woman in her 70s with an aged, husky, gravelly voice. Her voice is steady and full, with a rough, raspy texture. Slightly high-pitched for an elderly woman. She speaks a little faster than average, in smooth, connected phrases, in a natural, everyday conversational tone.
```

| 版 | 主な指定 | 結果 |
| --- | --- | --- |
| 1 | 60代半ば、やや高め、かすれ声 | 声が若い [試聴] |
| 2 | 70代、息の混じり、震え、張りの弱さ | 息切れして聞こえる [試聴] |
| 3 | `husky, gravelly`、`steady and full` | **採用** [試聴] |
| 4 | かすれの言葉を2つに減らし、`full` を外す | 採用せず。版3に決めた |

### さよ: 20代女性、気が弱く恥ずかしがり屋

```yaml
text: あの、すみません。えっと、もしよかったら、なんですけど。この席、隣に座ってもいいですか？あ、だめなら全然、大丈夫です。

instruct: |-
  A woman in her mid-20s. Soft, delicate, slender voice with a smooth, gently rounded tone, in a medium pitch, with low volume. Timid and shy, speaking hesitantly at a slightly slow pace, with small pauses and sentence endings that trail off quietly. Natural, everyday conversational tone, as if nervously talking to someone she has just met.
```

| 版 | 主な指定 | 結果 |
| --- | --- | --- |
| 1 | `light, clear`、やや高め | もう少し低く、丸みがほしい [試聴] |
| 2 | `warm, rounded`、`mellow`、中低音 | ず太い [試聴] |
| 3 | `delicate, slender`、`light resonance`、中音 | 採用せず。版4に進んだ |
| 4 | 版3から `light resonance` を外す | **採用** [試聴] |
