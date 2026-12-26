# 声のオーディション

[試聴画面](index.html)で役名を選び、「この役を聴き比べる」を押す。
同じ役に用意した3〜4人の声が順に流れる。
気に入った候補は「選ぶ」で記録する。同じ声が他の役にもあれば表示する。
「選んだ声を順に聴く」で、人物の区別がつくかを確認できる。
選んだ声とメモはブラウザに残る。配役表は表計算ソフトで開けるCSV形式で保存できる。

## 試聴の条件

脚本第6稿から、14役の台詞と語りを一つずつ選んだ。
[Eleven v3 Dialogue](https://fal.ai/models/fal-ai/elevenlabs/text-to-dialogue/eleven-v3/api)で台詞47本を一人ずつ生成した。
[Eleven v4](https://fal.ai/models/elevenlabs/tts/eleven-v4/api)で語り4本を生成した。
同じ役の候補には同じ原稿を使った。日本語を指定し、試聴用の音量をそろえた。
読み違いを避けるため、一部の語を仮名で入力した。
おはるは子役専用の声ではない。娘の年頃に合わなければ保留にできる。

## 候補と入力原稿

### 01　店の者（第2場）

晴れ着を勧める声に、押しつけがましさがないか。

> お嬢さんの晴れ着で？　ほら、おてんとうさまにかざすと、いい色でしょう。

[Liam](assets/01-Liam.mp3) ｜ [Charlie](assets/01-Charlie.mp3) ｜ [Chris](assets/01-Chris.mp3) ｜ [Roger](assets/01-Roger.mp3)

### 02　おきぬ（第2場）

娘のことを思い浮かべたときの、語尾の柔らかさ。

> あの子、この色に目がなくってねえ。これだけありゃ、袖も長めに取れるね。

[Sarah](assets/02-Sarah.mp3) ｜ [Matilda](assets/02-Matilda.mp3) ｜ [Laura](assets/02-Laura.mp3) ｜ [Alice](assets/02-Alice.mp3)

### 03　おはる（第2場）

母を心配する娘に聞こえるか。子役専用の声ではない。

> おっかさん、布は？　お金、足りなかったの？

[Jessica](assets/03-Jessica.mp3) ｜ [Lily](assets/03-Lily.mp3) ｜ [Aria](assets/03-Aria.mp3) ｜ [Charlotte](assets/03-Charlotte.mp3)

### 04　隣の客（第2場）

値切り慣れた客の勢い。おきぬとの違い。

> そのねじゃ帰るよ。こないだ、うちの姉さんにゃ、もうちっと負けてくれたじゃないか。

[Laura](assets/04-Laura.mp3) ｜ [Alice](assets/04-Alice.mp3) ｜ [Charlotte](assets/04-Charlotte.mp3)

### 05　奥の声（第2場）

客に一本取られたときの軽い調子。

> こりゃ参った。じゃ、お姉さんと同じおねで。

[Will](assets/05-Will.mp3) ｜ [Roger](assets/05-Roger.mp3) ｜ [Chris](assets/05-Chris.mp3)

### 06　高利（第4場）

声を荒らげず、相手に考えさせる重み。

> 同じ品物じゃぞ。なぜ、買う人によってねが違うのじゃ。

[George](assets/06-George.mp3) ｜ [Bill](assets/06-Bill.mp3) ｜ [Daniel](assets/06-Daniel.mp3) ｜ [Brian](assets/06-Brian.mp3)

### 07　清吉（第4場）

戸惑いながらも、まじめに答える間。

> それは……商いとは、そういうものでございますから。

[Chris](assets/07-Chris.mp3) ｜ [Liam](assets/07-Liam.mp3) ｜ [Eric](assets/07-Eric.mp3) ｜ [Charlie](assets/07-Charlie.mp3)

### 08　高富（第6場）

働く人への気遣いと、すぐ行動に移す決意。

> このままじゃ、働く者がもたない。するがちょうに空いた家がある。私が見てこよう。

[Eric](assets/08-Eric.mp3) ｜ [Charlie](assets/08-Charlie.mp3) ｜ [Adam](assets/08-Adam.mp3)

### 09　手代（第5場）

値引きを断っても、客を突き放さない柔らかさ。

> すみませんねえ。うちはかけねなしでして。

[Charlie](assets/09-Charlie.mp3) ｜ [Will](assets/09-Will.mp3) ｜ [Liam](assets/09-Liam.mp3)

### 10　女客（第5場）

姉に教えたくなるほどの驚きと、得意な気持ち。

> それがね、あたしが口を開く前から、そのねだったのさ。

[Charlotte](assets/10-Charlotte.mp3) ｜ [Aria](assets/10-Aria.mp3) ｜ [Laura](assets/10-Laura.mp3)

### 11　姉（第5場）

妹の買い物上手に感心する勢い。

> お前が、よくそこまで負けさせたねえ！

[Alice](assets/11-Alice.mp3) ｜ [Matilda](assets/11-Matilda.mp3) ｜ [Sarah](assets/11-Sarah.mp3)

### 12　商人甲（第5場）

客を取られた落胆が短い一言に出るか。

> ……あの人まで、えちごやかい。

[Callum](assets/12-Callum.mp3) ｜ [Daniel](assets/12-Daniel.mp3) ｜ [George](assets/12-George.mp3)

### 13　商人乙（第5場）

商いを脅かされた焦り。商人甲と区別できるか。

> あんな商いをされたんじゃ、こっちは商売あがったりだ。

[Roger](assets/13-Roger.mp3) ｜ [Adam](assets/13-Adam.mp3) ｜ [Callum](assets/13-Callum.mp3)

### 14　近所の女の声（第8場）

おきぬの背中を押す親しみやすさ。

> おきぬさん、晴れ着の布ならするがちょうのえちごやへ行ってごらん。ね切らなくていいんだよ。

[Aria](assets/14-Aria.mp3) ｜ [Laura](assets/14-Laura.mp3) ｜ [Matilda](assets/14-Matilda.mp3)

### 15　語り（第1場）

現代の視聴者に、長い一文がすっと届くか。

> およそ三百五十年前の江戸では、同じ店で、同じ布を買っても、ね切る腕でね段が変わることがありました。

[Brian](assets/15-Brian.mp3) ｜ [Daniel](assets/15-Daniel.mp3) ｜ [Rachel](assets/15-Rachel.mp3) ｜ [Alice](assets/15-Alice.mp3)

今回の生成費用は約0.147米ドル。1ドル150円換算で約22円。課金単位からの推計で、請求額は未確認。
