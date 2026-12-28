# 人体に自然に服を着せる方法　直近3か月の調査（2026年9月27日〜12月27日）

**帯やベルトは、体や服の輪郭に張って作り、下の服ごと締める。** 円や楕円の筒を外に置くと、浮いて見える。
服は内側から1枚ずつ着せ、布の動きは着せ終えてから計算する。
この方法で帯を直すと、着物とのすき間は半分以下になり、浮いて見えなくなった。

最初に1か月分（11月27日〜12月27日）を調べ、その後3か月に広げた。広げても結論は変わらず、根拠が増えた。
Blenderで服を着せる手順と道具を、記事、公開プログラム、論文から探した。
**紹介する道具は手元で動かしていない。** 説明文とプログラムの構成を読んだ。性能は作者の説明による。

## 3か月に広げて分かったこと

1. **着物の型紙は、私たちの作りとほぼ同じだった。** 服作りの専用ソフトMarvelous Designerに、[公式の着物の教材](https://www.marvelousdesigner.com/en-ph/tutorials/Cultural_Historical/f4c6cb46687945dda9b4c787aeaf9119)がある（10月12日更新）。公開されている[型紙の画像](https://cdn.marvelousdesigner.com/images/misc/78fc037f0b6bde4a7f2b7cf64a0ac334.png)は、後ろ身頃、左右の前身頃、袖、襟、帯で構成される。
2. **帯は、着物の幅より短い長方形の布だった。** 型紙の画像で、横長の長方形を帯と読んだ。その横幅は後ろ身頃の約83%で、小さめの輪で締める作りだと考えられる。手順の本文は確認できていない。
3. **ベルトの下にある服は、全部締める。** [MeshTailor](https://github.com/khelevaster-ship-it/MeshTailor/tree/1fe5d79)（11月24日公開、MIT）は、ベルトを布のひだの頂点に沿う輪として作る。12月25日の修正で、下に着た服もすべて腰で絞るようにした。
4. **内側の服は、先に仕上げて障害物にする。** Blenderの無料の拡張[Devil Designer](https://github.com/Artbyo3/DEVIL-DESIGNER/pull/20)（10月28日の変更）の方法。シャツの上に上着を着せる試験で、入り込みは23mmから0mmになった。
5. **同じ不具合に気づいた人がいた。** 画面なしのBlenderで服を作る[clothcode](https://github.com/Aeturnis-Development-Labs-LLC/clothcode/blob/cf4d9d2/docs/findings.md)（10月8日、MIT）は、布の設定「Rest Shape Key」がBlender 5.2で効かないと記録している。私たちの4.5.18でも効かなかった。

## 直近の公開物に共通する手順

|順|手順|根拠|私たちの状態|
|---|---|---|---|
|1|体と服の間を空けて始め、約1秒かけてなじませる|[nedo-blenderの服の手引き](https://github.com/Ni-zav/nedo-blender/blob/50feb2c/docs/GARMENTS.md)（12/12）|済み|
|2|内側から1枚ずつ着せ、着せた層を土台にする|同上、[型紙の作業手順書](https://github.com/tsist/blender-garment-pattern-workflow/tree/624188a)（12/8〜9）、Devil Designer|**別の方法にした**。襦袢を土台にすると着物が絡んだ|
|3|着せる間だけ布を硬くし、着せ終えたら元に戻す|型紙の作業手順書|未実施|
|4|帯やベルトは、体や服の輪郭に沿わせる|[FormFabric 0.65.0](https://github.com/nodemode-dev/formfabric/blob/e814fa6/CHANGELOG.md)（12/21）、[444_lab](https://github.com/Liyucheng1997/444_lab-clothes-simulation/tree/995a571)（12/26）、MeshTailor|**済み**|
|5|帯を計算に入れ、縮めて締める|[Oded Erellさんの記事](https://odederell3d.blog/2019/12/08/blender-modeling-character-clothes-using-cloth-simulation/)（2019年。期間外）|**済み**|
|6|布どうしの衝突は「衝突の精度」を上げる。布どうしの距離は、重ねる間隔より小さくする|[Hybrid Clothの比較](https://github.com/circle132-sys/hybrid-cloth/blob/4079c36/docs/blender-vs-zozo.md)（12/25）|済み|
|7|厚みは計算の後に付ける。端は折り返して厚く見せる|nedo-blenderの手引き、型紙の作業手順書|厚みは済み。端は帯だけ|
|8|留め具や飾りは、服の表面に結び付けて一緒に動かす|nedo-blenderの手引き|済み。帯はコマごとに張り直す|

FormFabricには、私たちと同じ不具合を直した記録がある。
ベルトを「最も遠い点に合わせた円」で作ると、輪のように浮いた。腰の輪郭に沿う形に変え、服の上から12mm外に置いて直した。

## 帯を直した結果

着物と帯のすき間を、腕を下ろした姿勢で測った。袖は除いた。

|帯の作り方|すき間の中央|95%がこの値以下|帯の横の半径|
|---|---:|---:|---:|
|前回。楕円の筒を外に置いた|10.8mm|35.5mm|18.5cm|
|今回。帯で締め、着物の輪郭に張った|4.9mm|14.9mm|14.6cm|

残るすき間は、布のへこみを帯がまたぐ所にある。本物の帯でも同じように空く。

## 手元で試して分かった注意点

- **襦袢を障害物にすると崩れた。** 薄い布のひだに、上の着物が挟まって抜けなくなった。5つの条件すべてで失敗した。Devil Designerの方法は、ひだの多い着物には向かないと考える。
- **代わりに、体を襦袢の分だけ太らせて着物を着せた。** 襦袢は別に計算し、見える襟元だけを重ねた。
- **布を軽くしすぎると崩れた。** 重さの設定0.2では肩へずり上がり、0.3では安定した。clothcodeは0.05を勧めており、布の目の細かさなどで適した値が変わる。

## 着物を扱った12月の記事

[real-cnt.netの記事](https://www.real-cnt.net/post/cc-%E3%82%AD%E3%83%A3%E3%83%A9%E3%82%AF%E3%82%BF%E3%83%BC%E3%81%AB%E7%9D%80%E7%89%A9%E3%81%A8%E4%B8%8B%E9%A7%84%E3%82%92%E7%9D%80%E3%81%9B%E3%82%8B-blender-mcp-claude)（12月11日ごろ）は、Claudeを使って人物に着物を着せた。
身頃は楕円の断面を重ねて作り、布の計算には触れていない。帯を密着させる方法も書かれていない。
Blenderで着物の帯を締める手順を詳しく書いた記事は、3か月に広げても見つからなかった。

## 使える道具

私たちの環境は、Apple M5のMacとBlender 4.5.18である。

|名前|できること|Macで動くか|判断|
|---|---|---|---|
|Blenderの布の計算|今の方法|動く|**続ける**。今回の着物と帯は、これで破綻しなかった|
|[ZOZO's Contact Solver](https://github.com/st-tech/ppf-contact-solver/tree/b015a39)（9/19にMacのGPUへ対応、最新版は12/19）|布が突き抜けず、伸びすぎない計算|対応。作者は「遅い。評価や小さな例向け」と説明。拡張はBlender 5以降|**予備**。しゃがむ、座るなど、布が強く挟まる動きで破綻したら試す。Apache 2.0|
|[nedo-blender](https://github.com/Ni-zav/nedo-blender/tree/9097170)（12/7公開）|学習済みのAIで布を計算する。重ね着に強いとされる|MacのCPUで動く。Blender 4.2以降|**予備**。GPL-3.0。更新が多く、まだ安定していない|
|[FashionCraft](https://github.com/opopina/fashioncraft/tree/92852a2)（11/21公開）|型紙を描き、縫い、着せる専用ソフト|Macが主な対象|保留。MIT。着物の例は見つからない|
|[FormFabric](https://github.com/nodemode-dev/formfabric/tree/e814fa6)（11/2公開）|同上。CC0の人体が付く|対応|保留。Apache 2.0|
|[Devil Designer](https://github.com/Artbyo3/DEVIL-DESIGNER)（10/26公開）|Blenderの中で型紙から着せる。布の計算はBlender標準|確認できず。Blender 5.2以降|保留。GPL-3.0。今のプログラムと同じことができる|
|[AC9 Cloth Sim](https://github.com/openfashion-labs/ac9_cloth_sim)（12/4に0.6.0）|同上|**動かない**。WindowsとNVIDIA製GPUが必要|除外|
|Marvelous Designer、Simply Cloth、Cloth Designer|既製の服と布の設定|—|除外。有料で、必須条件（#389）に合わない。型紙の考え方だけ参考にする|

Blender 5.2以降には、ノードで組む新しい布の計算もある。5.3の[説明書](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/simulation/cloth_dynamics.html)では実験段階で、布どうしの衝突に対応していない。重ね着には使えない。

## 論文

- [DressAgent](https://arxiv.org/abs/2610.15582)（10/11）は、写真1枚から着られる型紙を作る。重ね着は最大4層のデータを使う。
- [キャラクター用の服の変形](https://arxiv.org/abs/2611.18253)（11/13）は、人物1人と服1着ごとに学習する。重ね着は対象外。
- 帯で締める動きや、重ね着のもつれを扱う論文は、この期間では見つからなかった。

## 調べ方と限界

- 検索語は、Blender、布、服、着物、帯、襦袢、漢服、型紙の日本語と英語の組み合わせ。GitHubは9月27日以降に公開または更新された物を調べた。
- Blender Conference 2026（9月23〜25日）に、重ね着を扱う講演は見つからなかった。講演一覧のすべては確認できていない。
- 動画とSNSの投稿は、内容を確認できていない。
