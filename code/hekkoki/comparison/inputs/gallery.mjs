import {execFileSync} from 'node:child_process';
import {writeFileSync,readdirSync} from 'node:fs';
import {join} from 'node:path';
const folder=join('../../2026',readdirSync('../../2026').find(n=>n.startsWith('12-26-')&&n.endsWith('-01-3D人物の作り方を比較する')),'assets/402');
const files=['front/front','extra/side','extra/back','judge/oblique','judge/reverse'];
const names=['正面','横','背面','斜め 45°','斜め −45°'];
function row(key,offset,end){
 return '<section>'+files.slice(offset,end).map((name,j)=>{
   const data=execFileSync('cwebp',['-quiet','-lossless',join(folder,key,name+'.png'),'-o','-'],{maxBuffer:4000000});
   return '<figure><img alt="'+names[offset+j]+'" src="data:image/webp;base64,'+data.toString('base64')+'"><figcaption>'+names[offset+j]+'</figcaption></figure>';
 }).join('')+'</section>';
}
writeFileSync(join(folder,'index.html'),`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>人物制作の基準｜へっこき嫁さ</title><style>
body{margin:auto;padding:3vw;max-width:1100px;background:#f6f4ed;color:#203333;font:16px/1.7 system-ui,sans-serif}h1,h2{font-family:serif;line-height:1.4}h2{border-top:1px solid #c1c9c0;padding-top:18px}section{display:flex;gap:8px}figure{flex:1;min-width:0;margin:0;overflow:hidden;background:#1d3e40;text-align:center;color:white}figcaption{padding:5px}img{width:100%;display:block}summary{cursor:pointer;padding:12px 0;color:#13645e;font-weight:600}a{color:#17605b}small{display:block;margin:12px 0}strong{color:#805219}@media(max-width:600px){body{font-size:14px}h1{font-size:24px}h2{font-size:19px}section{gap:3px}figcaption{font-size:12px}}
</style>
<strong>第1回　／　評価者用　•　#402</strong>
<h1>同じ人物をどこまで再現できるか</h1>
<p>以下は制作前の見本です。正面だけの試行では、中央と右の画像も制作担当に渡しません。</p>
<h2>01　全身スキャンで形を検証する</h2>
<p>登録身長は163cm。靴と髪を含む外形の高さは約171.5cmです。正面では重なる足が横からどう見えるかに注目します。</p>
${row('scan',0,3)}<details><summary>評価専用の斜め2方向を確認</summary>${row('scan',3,5)}</details>
<small>Digital Reality Lab (2025), <a href="https://huggingface.co/datasets/digitalrealitylab/HSRD-100">HSRD-100</a>, HSR0015-Body-023, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。向きと位置を調整し、配布された立体から描画しました。</small>
<h2>02　架空の嫁の体形を保てるか確認する</h2>
<p>身長150cm。既存の仮モデルを使い、顔や手の形、別の場面での再利用を調べます。写実性の目標は実写写真で別に判断します。</p>
${row('role',0,3)}<details><summary>評価専用の斜め2方向を確認</summary>${row('role',3,5)}</details>
<small>第1回の自作見本 #306。MakeHumanの基本人体と自作の比較服を使用。</small></html>`);
