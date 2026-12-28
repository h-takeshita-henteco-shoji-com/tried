# 制作用の資料だけを書き出す

第1回の assets/402 にある見本を使う。リポジトリの code/hekkoki で実行する。
既存の作業と混ざらないよう、出力先は存在しないフォルダにする。
試行ごとに出力したファイル名と照合値を保存する。入力一式は内部試行用。
第三者へ示すときは assets/402/README.md の作者名、出典、許諾、変更点を添える。

```sh
./run comparison/inputs/verify.py
./run comparison/inputs/prepare.py export scan 03 /tmp/scan-03
./run comparison/inputs/prepare.py export role 05 /tmp/role-05
./run comparison/inputs/prepare.py export scan 06 /tmp/scan-06 front side
```

最後の例では正面と横を選ぶ。選択肢は front、side、back、dimensions。
対象資料だけを複製する機能なので、元の作業場所へのアクセスは別途分ける。
同じ会話に正解を渡した後は独立試行に数えない。

## 元の素材から作り直す場合

#306 の実験環境と原本が必要。保存済みの画像と表面データは上書きされる。
#401 のHSRD-100だけを対象にし、配布版とファイルの照合値を固定した。
撮影元の写真を確認しない場合は --photos を外せる。
写真は書庫の一部だけを取得し、作業用キャッシュに置く。公開リポジトリに含めない。

```sh
./run comparison/inputs/get.py --photos
./run comparison/inputs/scan.py
./run comparison/inputs/prepare.py setup
./run comparison/inputs/verify.py
node comparison/inputs/gallery.mjs
```

比較画面の再作成にはNode.jsとcwebpを使用する。
体形確認用のスキャンには元の陰影が含まれる。追加照明を当てず、色画像を直接表示した。
形状比較で材質を統一する場合は、評価側で表面データを使う。
