# 越後屋の人物と衣装

台詞が始まる前に誰が登場したか分かるように、衣装の色を分けた。
全員の顔と体格は演出案。2026年12月23日に人物案を作り、場面ごとの静止画を生成した。

## Nano Banana 3で作った場面

fal.ai の google/nano-banana-3/edit を使用。横長16対9、1K、PNGで各回1枚を指定した。
2026年12月23日、生成6枚のうち下の5枚を参照画像として採用した。画像ごとに使った指示文を添える。

| 場面 | 参照画像 | 生成記録 |
|---|---|---|
| 04　反物を挟む二人 | [高利と清吉](pair-nb3.png) | [指示文](pair-nb3.txt)　高利の場面画と清吉の人物案を入力 |
| 04　高利の問い | [三井高利](takatoshi-nb3.png) | [指示文](takatoshi-nb3.txt) |
| 04　清吉の返答 | [清吉](seikichi-solo-nb3.png) | [修正指示](seikichi-solo-nb3.txt) |
| 06　店先から通りを見る | [三井高富](takatomi-nb3.png) | [指示文](takatomi-nb3.txt) |
| 09　晴れ着の襟を整える | [おきぬとおはる](okinu-oharu-nb3.png) | [指示文](okinu-oharu-nb3.txt) |

![松坂の二人](pair-nb3.png)

清吉の[初回画像](seikichi-nb3.png)には髷を結った別の男性が写った。
[初回の指示](seikichi-nb3.txt)に登場人数の明記がなかったため、一人だけと指定し直した。
単独画と二人の場面では背景の棚や手の位置に違いがある。位置関係は二人の画像を優先する。

以下はCodexの内蔵画像生成で用意した人物案。

## 松坂の二人

[三井文庫の夫妻像](https://mitsui-bunko.or.jp/archives/story01/)は高利の最晩年の姿と推定される。
絵の右側の人物を参考に、駿河町へ移るころの数え62歳を想像した。
高利は剃った頭と茶色の小袖（当時の着物）、薄緑の襟が目印。清吉は灰色の小袖。
二人の位置は高利が左、清吉が右。[初期の構図案](../pair.png)とは高利の輪郭が異なる。

![三井高利](takatoshi.png)
![清吉](seikichi.png)

## 江戸の高富

次男の高富は数え30歳。清吉と見分けられるように濃い藍色でそろえる。

![三井高富](takatomi.png)

## おきぬとおはる

おきぬの赤茶色の小袖と縞の銭入れは、場面02と08で共通にする。
おはるの紺の晴れ着は場面09用。場面02では普段着にする。

![おきぬとおはる](okinu-oharu.png)

## 生成指示

### takatoshi.png

Landscape photographic character study diptych, exactly two equal adjacent frames separated by a fine ivory line, of the same subject(s) with identical face, age and outfit across both frames. Fine Japanese period drama casting photography, accurate 17th century merchant costume, wrap wearer's left lapel over right, soft warm daylight from left, neutral unpatterned warm beige plaster studio background. Honest skin detail, quiet restraint, eye-level, natural colors. No text, letters, symbols, adornment, logos, graphics or additional people. Use the attached historical portrait as a cue ONLY for the face of the bald man on the right, Mitsui Takatoshi. Interpret him about a decade before this portrait, a healthy 62-year-old Japanese merchant of Matsusaka in 1683. Clean shaven head, no facial hair, broad rounded lower cheeks, slightly forward attentive posture, thin arched silver-black brows and narrow thoughtful eyes. Earthy chestnut plain fine woven kosode with muted sage inner collar and slim charcoal obi. No beads or props. Left frame: straight-on natural neutral head and shoulders portrait. Right frame: same person three quarter view visible from head to below sash, turned slightly toward screen right.

### takatomi.png

Landscape photographic character study diptych, exactly two equal adjacent frames separated by a fine ivory line, of the same subject(s) with identical face, age and outfit across both frames. Fine Japanese period drama casting photography, accurate 17th century merchant costume, wrap wearer's left lapel over right, soft warm daylight from left, neutral unpatterned warm beige plaster studio background. Honest skin detail, quiet restraint, eye-level, natural colors. No text, letters, symbols, adornment, logos, graphics or additional people. A 30 year old Japanese male textile merchant of Edo in 1683, Takatoshi's son Takatomi. Lean, pronounced cheekbones, almond shaped eyes, straight eyebrows, clean-shaven face. Edo merchant chonmage, shaved crown, neat small folded topknot, simple dark indigo blue finely woven kosode, slate undercollar, narrow charcoal sash. Decisive and energetic, no sword. Left frame: straight-on natural neutral head and shoulders portrait. Right frame: same person three quarter view visible from head to below sash, turned slightly toward screen left.

### seikichi.png

Landscape photographic character study diptych, exactly two equal adjacent frames separated by a fine ivory line, of the same subject(s) with identical face, age and outfit across both frames. Fine Japanese period drama casting photography, accurate 17th century merchant costume, wrap wearer's left lapel over right, soft warm daylight from left, neutral unpatterned warm beige plaster studio background. Honest skin detail, quiet restraint, eye-level, natural colors. No text, letters, symbols, adornment, logos, graphics or additional people. Seikichi, Japanese male textile clerk, 28 years old in Matsusaka Japan 1683. Soft oval face, slightly rounded cheeks, kind eyes, clean-shaven, neat small Edo merchant chonmage with shaved crown. Slate grey plain kosode and narrow black obi. In earnest, thoughtful. Match exactly the younger man at right in attached cast photo. Exclude older man. Left frame: straight-on natural neutral head and shoulders portrait. Right frame: same person three quarter view visible from head to below sash, turned slightly toward screen left.

### okinu-oharu.png

Landscape photographic character study diptych, exactly two equal adjacent frames separated by a fine ivory line, of the same subject(s) with identical face, age and outfit across both frames. Fine Japanese period drama casting photography, accurate 17th century merchant costume, wrap wearer's left lapel over right, soft warm daylight from left, neutral unpatterned warm beige plaster studio background. Honest skin detail, quiet restraint, eye-level, natural colors. No text, letters, symbols, adornment, logos, graphics or additional people. Two people in each panel: O-Kinu, Japanese working mother aged 34 with an oval face and kind eyes, simple tied black hair in modest bun with plain fabric tie, faded rust brown kosode with tiny tan sprig pattern, narrow brown obi, small striped brown cloth pouch at her hip. Her nine-year-old Japanese daughter O-Haru next to her, black hair tied back simply, bangs, wearing a fully covering plain indigo blue children's kosode, narrow ochre sash. In the left frame both looking at camera, in right frame the mother kneels to straighten her daughter's collar with a fond smile, the girl beams. Show both clearly.
