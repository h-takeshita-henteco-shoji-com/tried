# 昔話と制作手段の調査

## #293　梨を落とす場面を残す

同じ話でも、語られた土地によって家族の役割が違う。
今回は次の二例を手がかりにする。

- [秋田県立博物館「屁ひり嫁」](https://www.akihaku.jp/monogatari/show_detail.php?serial_no=2020)では、本荘市小友・石沢の話を紹介している。嫁を送り返す道中に梨もぎの場面がある。爺と婆が嫁の力を見直す。
- [国際日本文化研究センター「屁っぴり嫁ご」](https://www.nichibun.ac.jp/YoukaiCard/C0410946-000.html)は『宮城縣史』第21巻395〜396頁を参照している。姑が山まで飛び、嫁は梨を落として反物を手に入れる。

[文化庁の解説](https://www.bunka.go.jp/seisaku/chosakuken/seidokaisetsu/toroku_seido/faq.html)は、発想と創作した表現を区別している。
今回は我慢、突風、梨という筋を参考にした。
採録文や現代の絵本の台詞、挿絵、録音は転用しない。
柱の印、裸足で追う姑、最後の椀は今回考えた。
姑は梨が取れる前から嫁を迎えに走っている。

## #294　幕末の秋の農村を描く

一つの実在の村に限定できる資料はそろっていない。
地域をまたいで参考にした箇所を下に示す。

|対象|根拠と制作上の判断|
|---|---|
|住居|[秋田の三浦家住宅](https://online.bunka.go.jp/heritages/detail/188206)は茅葺きの大きな家。屋根の形を参考にする。家の規模は小さくする。庭へ抜ける障子の位置は演出で決めた。|
|衣装|[越谷市の農民の衣服に関する記録](https://adeac.jp/koshigaya-city-digital-archives/texthtml/d000010/mp000010-100010/ht004230)に木綿や紺の縞が登場する。嫁は紺、姑は黒に近い縞を予定する。|
|家事|[津南町の近世の女性に関する資料](https://tsunan-maibun.jp/deau/)から農家での働き方を参照した。針仕事と椀の片付けを室内の演技に選んだ。具体的な所作は創作。|
|作物|[千葉県の梨の栽培史](https://www.pref.chiba.lg.jp/ryuhan/pbmgm/zukan/kajitsu/nashi.html)に江戸への出荷記録がある。木には和梨を付ける。明治に見つかった二十世紀とは呼ばない。|

## #298　声と顔をつなぐ方法

後から片方の口だけ直せるよう、話者の音声を別々に扱う。

|候補|入力と出力|動作環境と制限|
|---|---|---|
|[MakeHuman](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data)|人体の形と変化量から顔を作る|今回はMacで数値を直接読み込んだ。肌や髪、眼球は別途必要。|
|[Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync)|録音から口の形と時刻の一覧を作る|Mac用あり。英語以外は音から推定する方式。日本語での精度と立体の口への割り当ては要検証。|
|[FaceFormer の論文](https://arxiv.org/abs/2112.05329)と[実装](https://github.com/EvelynFan/FaceFormer)|声と無表情の顔から、顔の各点の動きを推定する|機械学習用のPyTorchと学習済みデータが必要。顔の構造や関連素材の利用条件が違うため未採用。|

## #299　今回使ったものと表示

商用公開を想定し、使った素材と道具を区別した。
ソフト本体や実行環境は配布しない。

- [Blender](https://www.blender.org/about/license/) は改変や再配布の条件を定めた GPL を採用している。[制作した映像](https://archive.blender.org/www/education-help/faq/gpl-for-artists/index.html)に同じ条件は及ばない。
- 人物の元データと変形用データ6点は各ファイル冒頭で [CC0](https://creativecommons.org/publicdomain/zero/1.0/) を確認した。商用利用と改変が可能で、氏名表示は不要。元の著作者情報は残した。人物の髪、目、衣装、背景は今回作った。
- [pyopenjtalk-plus](https://github.com/tsukumijima/pyopenjtalk-plus/blob/master/LICENSE.md) を仮音声の合成に使った。ソフトを再配布する場合は著作権表示と許諾文を残す。声には別の条件がある。
- [声の利用条件](https://github.com/tsukumijima/pyopenjtalk-plus/blob/master/pyopenjtalk/htsvoice/LICENSE_mei_normal.htsvoice)に沿い、下の表示を添える。商用利用と変更が可能。映像にも表示情報を埋め込んだ。
- [FFmpeg](https://www.ffmpeg.org/legal.html) は映像と音声をまとめる道具。ソフトの再配布条件は組み込む機能によって変わる。今回の配布対象は映像と自作の手順のみ。

> 仮音声　HTS Voice “Mei”, MMDAgent Project Team.
> © 2009–2013 Nagoya Institute of Technology, Department of Computer Science.
> [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)。台詞を合成し、役ごとに声の高さを変更。
