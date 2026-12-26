# 店員の台詞と口の動きを比べる

今回の店員の台詞では、MiniMax H3 Maxを第一候補にする。
声の出だしに口が合い、最後の微笑みも自然だった。

Klingの元動画には、1.50秒から最後まで左下に白い文字列が映る。
台詞と一致せず、字幕をオフにしても消せない。
左端には指示していない別人の顔も一部映る。
口元の拡大では見落としたため、今後は画面全体も確認する。

[4分割で比較する](compare.html) ｜ [口元の拡大動画](mouth.mp4)

## 比べた条件

前回、台詞の冒頭で店員の口が開くのが遅れた。
話者の交代が影響しないように、今回は店員だけを映した。

- [清吉の静止画](../../../12-22-Codexで歴史ドラマを試作-02-史料をもとに脚本と絵コンテを作る/assets/cast/seikichi-solo-nb3.png)と[共通の台詞](assets/line.wav)を使った。
- 音声はEleven v3 Dialogueの先頭5秒。速さや間を変えていない。
- 各モデルで1回ずつ生成した。MiniMaxは文章での演技指示がない。
- ほかの3候補には、冒頭から話し、間で口を休めるよう指示した。
- 比較用動画は先頭をそろえ、共通の音声を1本だけ重ねた。
- 拡大版では顔が動くLTXの切り抜き位置を追従させた。
- 元動画の音量の変化を5ミリ秒ごとに比べた。入力との相関は4本とも時間をずらさないときに最大だった。口の動きの一致度は別に確認した。

## どこを聴くか

「お嬢さんの晴れ着で？　ほら、お天道様にかざすと、いい色でしょう。」

声は約0.10秒で始まる。約1.23秒から1.81秒まで間がある。
下の時刻はコマ送りで見た目安。個々の発音との誤差を測った数値ではない。

| 元動画 | 冒頭と聞こえ方 | 生成サイズ | 5秒の推計 |
|---|---|---|---:|
| [MiniMax H3 Max](assets/minimax.mp4) | 約0.1秒で「お」の形。間に少し歯が見える。最後は微笑む。 | 1344×768 | 60.00円 |
| [OmniHuman V2](assets/omni.mp4) | 約0.1秒で口を丸める。前半の間も口が少し開いている。 | 1280×720 | 78.75円 |
| [LTX 2.3](assets/ltx.mp4) | 約0.3秒で口が開く。途中で横を向き、終盤は判定が難しい。 | 1920×1080 | 75.00円 |
| [Kling Avatar V2 Standard](assets/kling.mp4) | 約0.17秒で口を丸める。「ほら」の前は口を閉じる。不要な文字が映るため今回の映像は採用を見送る。 | 1280×720 | 42.71円 |

合計は約256.46円。fal.aiの課金単位を1ドル150円で換算した。
Klingは5.066秒分。音声と静止画は再利用した。確定請求額は未確認。
前回のLTX 2.5 Fastは二人の会話だった。今回とは条件が異なる。

## 仕様と指示文

[MiniMax H3 Max](https://fal.ai/models/minimax/h3-max/lip-sync/image-to-video/api) ｜ [OmniHuman V2](https://fal.ai/models/bytedance/omnihuman/v2/api) ｜ [LTX 2.3](https://fal.ai/models/fal-ai/ltx-2.3/audio-to-video/api) ｜ [Kling Avatar V2 Standard](https://fal.ai/models/fal-ai/kling-video/ai-avatar/v2/standard/api)

> Locked-off camera. This fictional Japanese silk shop clerk speaks the supplied Japanese audio immediately, starting with the first syllable. Precise natural articulation, lips at rest during pauses, a gentle smile at the end. Maintain his face, topknot, gray robe, gaze toward a customer offscreen left and the room. No other people. No camera movement, cuts or text.
