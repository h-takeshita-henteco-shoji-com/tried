import {readFileSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {join} from 'node:path';
const out=process.env.O;
const model=process.env.GNM_MODEL==='1';
const data=JSON.parse(readFileSync(join(out,'metrics.json')));
const urls={};
for(const name of ['front','side','back','face','lips','reach','reuse','elbow']){
 urls[name]='data:image/webp;base64,'+execFileSync('cwebp',['-quiet','-q','94',join(out,name+'.png'),'-o','-'],{maxBuffer:4e6}).toString('base64');
}
const clip=readFileSync(join(out,'reach.mp4')).toString('base64');
writeFileSync(join(out,'index.html'),`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>肩幅を5%広げたら｜GNM Body</title>
<style>
body{background:#f7f5ef;color:#163638;max-width:940px;margin:auto;padding:3vw;font:16px/1.65 system-ui,sans-serif}
small{color:#805428;letter-spacing:.06em}h1,h2{font-family:serif;line-height:1.35}h1{font-size:clamp(22px,4vw,36px);margin:.3em 0}
h2{margin-top:1.6em}button{font:inherit;border:1px solid #55807b;background:white;color:#174d47;padding:.28em .75em;border-radius:6px;cursor:pointer}
button[aria-pressed=true]{color:white;background:#185a55}
nav{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:12px}
header{display:flex;background:#213e42;color:white;text-align:center;padding:7px 0}header span{flex:1}
figure{margin:0;position:relative;overflow:hidden}
img{width:100%;display:block}figure.zoom{aspect-ratio:2.75}figure.zoom img{position:absolute;top:-8%;width:100%}
i{position:absolute;border-top:2px solid #ffd284;height:0}
i:before,i:after{content:'';position:absolute;top:-6px;width:9px;height:9px;border-radius:100%;background:#ffd284;border:1px solid #473720;transform:translateX(-50%)}
i:after{left:100%}i:before{left:0}video{width:min(100%,600px);display:block;margin:auto}
@media(max-width:620px){body{font-size:14px}header{font-size:12px}}
</style>
<small>へっこき嫁さ　／　人物の原型　　GNM Body v4</small>
<h1>肩幅を5%広げると、指先はどこに届くか</h1>
<p>身長は両方とも150cm。${model?'比較服を外し、人体の形を青い模型で表示しています。':'髪と服は比較用の仮の造形です。'}</p>
<nav></nav>
<header><span>変更前　336.6 mm</span><span>変更後　353.5 mm</span></header>
<figure><img alt="変更前と変更後"></figure><p id="note"></p>
<h2>動きをそのまま使った場合と、補正した場合</h2>
<p>動画は肩幅を広げた後の人物です。1回目は元の動きを使い、2回目は腕と手首の角度を調整しました。指先と器の目標点の距離は9.43mmから0.20mmに縮まりました。</p>
<video controls loop muted playsinline preload="metadata" src="data:video/mp4;base64,${clip}"></video>
<p>目標点は器の縁の一点です。器をつかむ試験はしていません。</p>
<small>Google GNM Body v4.0 ／ Apache 2.0 ／ 体形・姿勢・表情を変更し、${model?'髪を追加して単色で表示':'比較服と髪を追加'}</small>
<script>
const imgs=${JSON.stringify(urls)},m=${JSON.stringify(data)},fig=document.querySelector('figure');
const modes=[
['肩先','front','黄色の線は人体の測定点を正面に投影したものです。${model?'左右の肩先の間隔を比べてください。':'上着の端とは異なります。'}'],
['正面','front','肩先が左右に約8.4mmずつ移動しました。'],
['横','side','肩幅を変えても身長は同じです。'],
['背面','back','${model?'背中と肩のつながりを確認できます。':'髪と衣装は簡易表示です。'}'],
['顔','face','目の間隔と頬幅の変化は0.01mm未満でした。'],
['開口','lips','同じ表情の設定で、下唇の中央が両方とも約7mm下がりました。'],
['肘だけ','elbow','肘だけを48度曲げた場合、両方とも手が届きません。'],
['動きを再利用','reuse','左の人物で合わせた動きを右にも使うと、右の指先は目標から9.43mmずれました。'],
['補正後','reach','目標点と指先の距離は左が0.15mm、右が0.20mmです。']];
modes.forEach(([name,file,note],index)=>{
 let button=document.createElement('button');button.textContent=name;document.querySelector('nav').append(button);
 button.onclick=()=>{
 document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',b===button));
 document.querySelector('#note').textContent=note;
 fig.querySelector('img').src=imgs[file];fig.classList.toggle('zoom',index===0);fig.querySelectorAll('i').forEach(i=>i.remove());
 if(!index)for(let j=0;j<2;j++){
 let marker=document.createElement('i'),[x,y,z]=m.xyz_before.shoulder[0];
 marker.style.left=(50+100*((j?630:-630)+x+j*m.sides_mm[0])/2550)+'%';
 marker.style.top=(-8+100*(.5-(z-775)/1700)*2.75/1.5)+'%';
 marker.style.width=(100*(j?m.after:m.before).shoulder/2550)+'%';fig.append(marker);
 }
 };});
 document.querySelector('button').click()
</script></html>`);
