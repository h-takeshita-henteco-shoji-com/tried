import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
const file=n=>join(process.env.O,n);
const cross=JSON.parse(readFileSync(file('crossings.json')));
const cases=[
 ['歩行','walk','2歩で94cm前進。足を着いた区間の前後のずれは最大約1.05mm。腕の付け根には重なりがあります。'],
 ['着座','sit','約35cmの高さの椅子に合わせました。腰と太ももの境目に重なりがあります。'],
 ['お辞儀','bow','足を床に残して上体を前に倒すと、頭頂が約19cm下がりました。'],
 ['左を向く','left','本人から見て左へ50度。両目の中心を結ぶ線の向きも約50度変化しました。'],
 ['右を向く','right','本人から見て右へ50度。左右とも足元に変化はありませんでした。'],
 ['上を向く','up','首と頭を計20度上げました。目の高さは約26mm上がりました。'],
 ['うなずく','down','計30度下を向いて戻ります。目の高さは約59mm下がりました。'],
 ['握る・開く','fist','左手の5本の指を曲げて戻しました。指先は68〜120mm移動。曲げた関節に重なりがあります。'],
 ['器を持つ','hold','両手を器に沿わせて8.5cm持ち上げました。器の位置も指定しています。重さや摩擦による保持は未検証です。'],
 ['笑顔','smile','口角を平均5.8mm上げました。'],
 ['怒り','anger','眉頭を約5.5mm下げ、口角も下げました。'],
 ['悲しみ','sad','眉頭を約5.4mm上げ、口角を約4.8mm下げました。'],
 ['驚き','surprise','上下の唇の間隔を約16mm広げ、目を見開きました。'],
 ['まばたき','blink','まぶた中央の測定点の間隔が約7.36mmから約0.14mmになりました。'],
 ['身長','height','150cmから165cmへ。全身を一様に拡大したので手や顔も大きくなりました。'],
 ['体格','build','胴の幅を10%広げると頬幅も約4.7mm広がりました。顔を保つには追加調整が必要です。'],
 ['顔つき','face','顔の設定で頬幅を127.5mmから137.7mmに広げました。'],
 ['腕の長さ','arm','左肩から肘を通って手首までの骨の長さが447.7mmから483.5mmに変わりました。'],
 ['脚の長さ','leg','左脚の骨の長さを8%伸ばすと身長も約5.6cm伸びました。']
];
const groups=[['腕と脚',0,3],['首',3,7],['指',7,9],['表情',9,14],['体形',14,19]];
const img=n=>'data:image/webp;base64,'+execFileSync('cwebp',['-quiet','-q','95',file(n+'.png'),'-o','-']).toString('base64');
const media=cases.map(([label,n])=>[img(n+'-start'),img(n),cross[n].added?img(n+'-check'):null,'data:video/mp4;base64,'+readFileSync(file(n+'.mp4')).toString('base64'),cross[n].added]);
writeFileSync(file('index.html'),`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>人体の動作と形の検証｜GNM Body</title>
<style>
body{margin:auto;max-width:970px;padding:2vw 3vw;color:#143537;background:#faf8f2;font:16px/1.6 system-ui,sans-serif}small{color:#89552e;letter-spacing:.065em}h1{font-size:clamp(21px,4vw,33px);margin:5px 0 14px}button{background:white;color:#174643;border:1px solid #aac2bb;padding:6px 13px;cursor:pointer;border-radius:5px;font:inherit}button[aria-pressed=true]{background:#145b55;color:white}nav{display:flex;gap:5px;flex-wrap:wrap}#items{margin:10px 0;font-size:.9em}p{margin:10px 0}figure{margin:0;min-width:0}figcaption{background:#264144;color:white;text-align:center;padding:4px}img,video{display:block;width:100%;aspect-ratio:1}section{display:grid;grid-template-columns:1fr 1fr 1.23fr;gap:6px}aside{border-left:3px solid #bf652b;padding:0 12px;margin:16px 0;font-size:.94em}footer{font-size:13px;color:#486461}#sheet{display:grid;grid-template-columns:repeat(5,1fr);gap:5px}#sheet figcaption{font-size:14px}article{display:none}body.summary article{display:block}body.summary main{display:none}
@media(max-width:650px){body{font-size:14px}button{padding:5px 8px}section{grid-template-columns:1fr 1fr}section figure:last-child{grid-column:1/3}video{max-height:42vh;background:#e8eef0}#sheet{grid-template-columns:repeat(2,1fr)}}
</style>
<small>へっこき嫁さ　／　GNM Body v4　　5項目・19例</small>
<h1>人体の動きと体形を確かめる</h1>
<article><div id="sheet"></div><p>器の高さは指定しています。表情は指定した形で、感情の伝わり方は未評価です。</p></article>
<main><nav id="groups"></nav><nav id="items"></nav>
<p id="text"></p>
<section><figure><figcaption>開始時</figcaption><img id="a" alt="開始時"></figure><figure><figcaption id="end">動作中</figcaption><img id="b" alt="動作中"></figure><figure><figcaption>動画</figcaption><video controls playsinline muted loop></video></figure></section>
<aside><label><input type="checkbox">新たな重なりを赤で示す</label><p id="info"></p></aside>
<footer>赤は表面同士が交差した候補です。内側や裏側は見えないことがあります。動作中の画像1枚を開始前の基本姿勢と比較しました。表情名は動かす際に想定した感情です。</footer></main>
<script>
const cases=${JSON.stringify(cases)},groups=${JSON.stringify(groups)},media=${JSON.stringify(media)},q=s=>document.querySelector(s);
const check=q('input'),vid=q('video');let current=0;
function update(){
 const m=media[current];
 q('#b').src=check.checked&&m[2]?m[2]:m[1];
 q('#info').textContent=m[4]?'基準姿勢になかった面の交差を'+m[4]+'組検出。数は破綻の大きさを表しません。':'この姿勢では、基準姿勢にない交差は検出されませんでした。';
}
function select(i){
 current=i; q('#a').src=media[i][0];q('#text').textContent=cases[i][2];q('#end').textContent=i>=14?'変更後':'動作中';
 vid.src=media[i][3];vid.poster=media[i][1];vid.play().catch(()=>{});update();
 q('#items').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b.textContent===cases[i][0]));
}
function button(parent,title,action){let b=document.createElement('button');b.textContent=title;b.onclick=action;q(parent).append(b);return b}
groups.forEach(([title,start,end],i)=>button('#groups',title,()=>{
 q('#groups').querySelectorAll('button').forEach((b,k)=>b.setAttribute('aria-pressed',i===k));q('#items').replaceChildren();
 for(let j=start;j<end;j++)button('#items',cases[j][0],()=>select(j));select(start)
}));
check.onchange=update;
if(location.hash==='#summary'){
 document.body.className='summary';
 for(const i of [0,3,8,9,15,1,6,7,10,16,2,5,13,12,18,4,11,14,17]){
 const box=document.createElement('figure');box.innerHTML='<figcaption>'+cases[i][0]+'</figcaption><img alt="'+cases[i][0]+'" src="'+media[i][1]+'">';q('#sheet').append(box)}
}else q('button').click()
</script></html>`);
