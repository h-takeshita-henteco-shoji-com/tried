# 反物を日にかざす場面の費用

[動画を見比べる](compare.html) ｜ [共通の指示文](prompt.txt)

| 記号 | モデル・公式仕様 | 元の画面サイズ | 元の秒数 | 取得まで | 課金単位 × 米ドル単価 | 円換算 |
|---|---|---:|---:|---:|---:|---:|
| A | [MiniMax Hailuo 2.3](https://fal.ai/models/fal-ai/minimax/hailuo-2.3/standard/image-to-video/api) | 1364×768 | 5.875秒 | 108秒 | 1 × 0.28 | 約42円 |
| B | [Wan 3.0](https://fal.ai/models/alibaba/wan-3.0/image-to-video/api) | 1280×720 | 6.000秒 | 135秒 | 12 × 0.05 | 約90円 |
| C | [Seedance 2.6](https://fal.ai/models/bytedance/seedance-2.6/image-to-video/api) | 画像判定で生成不可 | — | — | 未確認 | — |
| D | [Veo 3.1](https://fal.ai/models/fal-ai/veo3.1/image-to-video/api) | 1280×720 | 6.000秒 | 69秒 | 3 × 0.4 | 約180円 |
| E | [Grok Imagine 1.5](https://fal.ai/models/xai/grok-imagine-video/v1.5/image-to-video/api) | 1280×720 | 6.042秒 | 42秒 | 85 × 0.01 | 約128円 |
| F | [LTX-2.3 Fast](https://fal.ai/models/fal-ai/ltx-2.3/image-to-video/fast/api) | 1920×1080 | 6.120秒 | 30秒 | 6 × 0.06 | 約54円 |
| G | [HappyHorse](https://fal.ai/models/alibaba/happy-horse/image-to-video/api) | 1280×720 | 6.123秒 | 147秒 | 6 × 0.14 | 約126円 |
| H | [Kling V4](https://fal.ai/models/kling/v4/image-to-video/api) | 1280×720 | 6.042秒 | 364秒 | 6 × 0.157 | 約141円 |
| I | [PixVerse V7](https://fal.ai/models/pixverse/v7/image-to-video/api) | 1280×720 | 6.042秒 | 70秒 | 96 × 0.00444 | 約64円 |

成功分の合計は 5.49824 米ドル相当。1ドル150円で約825円。
各応答の課金単位数とfal.aiの料金照会結果を掛けた推計。各行は個別に丸めた。
請求明細の閲覧権限がないため、生成不可の1件を含む確定額は未確認。
時間は送信から取得までの概算。待ち時間やダウンロードも含む。

## 演技を見比べた所感

台詞の「いい色でしょう」が伝わるかを重視した。
布に光が当たり、客に微笑むときにも顔と布が見えるかを確認した。
同じ画像から各1回だけ試した結果なので、別の場面での優劣は分からない。

| 動画 | 画面で確認できたこと |
|---|---|
| [MiniMax Hailuo 2.3](assets/A.mp4) | 布を斜めに広げる。ひだの光沢が目立つ。青はかなり鮮やか。 |
| [Wan 3.0](assets/B.mp4) | 細幅の布を障子に近づけてから微笑む。途中で背後に掛け軸が見える。 |
| [Veo 3.1](assets/D.mp4) | 布を頭上まで持ち上げ、途中で目元が隠れる。最後に布を下ろす。 |
| [Grok Imagine 1.5](assets/E.mp4) | 巻いた反物を斜めに広げる。両角を持つ指示とは違うが、光沢が分かりやすい。 |
| [LTX-2.3 Fast](assets/F.mp4) | 大きく広げた布で顔を覆い、最後に下ろす。 |
| [HappyHorse](assets/G.mp4) | 正面に広げた布に光が当たる。最後の笑顔が大きい。 |
| [PixVerse V7](assets/I.mp4) | 胸の前で紺色の布を広げる。微笑みは控えめ。 |
| [Kling V4](assets/H.mp4) | 片端を障子の方に高く掲げる。布を見てから客に微笑む。 |

この台詞にはKling V4を推したい。
布に光を当てる動作と、客に同意を求める表情が順に見える。
ただし、両角を肩の高さで広げる指定とは違う。
反物の幅と両手の位置を優先するならWan 3.0が近い。
