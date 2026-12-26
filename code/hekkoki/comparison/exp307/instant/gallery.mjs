import {readFileSync,writeFileSync} from 'node:fs';
import {join} from 'node:path';
import {execFileSync} from 'node:child_process';
const root=process.argv[2],out=join(root,'instant');
const rows=(name)=>readFileSync(name,'utf8').trim().split(/\r?\n/).slice(1).map(v=>v.split(','));
const scores=[...rows(join(root,'scores.csv')),...rows(join(out,'scores.csv'))];
const steps=['front','side','back','oblique','reverse'], subjects=['scan','role'], data=[];
const feet=rows(join(out,'feet.csv')).filter(r=>r[1]==='6');
for(const k of subjects){
 const make=p=>'data:image/webp;base64,'+execFileSync('cwebp',['-quiet','-q','93',p,'-o','-']).toString('base64');
 data.push({feet:feet.find(v=>v[0]===k).slice(2,4),cols:['reference','E','C','D'].map(m=>({
 pics:steps.map(a=>make(join(m==='E'?out:root,k,m==='reference'?m:'03/'+m,a+'.png'))),
 scores:scores.find(r=>r[0]===k&&r[1]==='03'&&r[2]===m)?.slice(3,8)
 }))});
}
writeFileSync(join(out,'index.html'),`<!doctype html><html lang="ja"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>正面1枚から足の位置を復元できるか</title>
<style>
*{box-sizing:border-box}body{max-width:1160px;background:#f7f6f0;color:#193336;margin:22px auto;padding:0 18px;font:16px/1.6 system-ui}
small{letter-spacing:.14em;color:#14685e;font-weight:700}h1{font-size:clamp(21px,3vw,32px);margin:4px 0 12px}nav,div.tools{display:flex;flex-wrap:wrap;gap:5px;align-items:center}.tools{justify-content:space-between}
button{font:inherit;font-size:15px;background:#fff;border:1px solid #a4b5ae;border-radius:7px;padding:7px 12px;cursor:pointer;color:inherit}
button[aria-pressed=true]{background:#105c51;color:white;border-color:#105c51}
section{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}
figure{margin:0;min-width:0;background:#e3e9e6;border-radius:9px;overflow:hidden}figcaption{padding:8px 10px;background:#233e41;color:#fff;font-size:15px}
figure:nth-child(2) figcaption{background:#105c51}aside{background:#e0eee7;padding:10px 15px;margin:14px 0;border-left:4px solid #216858}
img{display:block;width:100%}.frame{overflow:hidden}.zoom img{transform:scale(2.05);transform-origin:50% 96%}
footer{color:#47605c;font-size:13px;margin-top:8px}p{margin:9px 0}a{color:#105c51}
@media(max-width:760px){section{grid-template-columns:repeat(2,1fr)}button{padding:5px 8px;font-size:14px}figcaption{font-size:13px}body{margin:12px auto;padding:0 10px}}
</style><small>3D人物の復元　 /　 正面1枚からの推定</small><h1>横から見ると、足の位置は合っているか</h1>
<div class="tools"><nav id="who"></nav><nav id="angle"></nav><button id="zoom" aria-pressed="false">足元を拡大</button></div>
<aside></aside><section></section>
<p>数値は見本との輪郭の重なりです。100%で完全に一致します。高さをそろえ、衣服や髪も含めて比較しています。</p>
<footer>各方式に渡したのは正面画のみです。見本の立体は評価用です。InstantHMRは人体の形と姿勢を推定し、服や髪は作りません。<br>実在人物の見本は Digital Reality Lab (2025), <a href="https://huggingface.co/datasets/digitalrealitylab/HSRD-100">HSRD-100</a> HSR0015-Body-023, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。向き・高さ・材質を統一。架空の嫁は自作見本。推定にはInstantHMR、MetaのMHRおよびSAM 3D Body由来のデータを使用。</footer>
<script>
const data=${JSON.stringify(data)},captions=['見本','InstantHMR','既存人体の調整','TripoSR'],titles=['正面','横','背面','斜め右','斜め左'];
let k=0,a=1;const stage=document.querySelector('section'),zoom=document.querySelector('#zoom');
function group(selector,names,fn){const g=document.querySelector(selector);names.forEach((s,i)=>{let b=document.createElement('button');b.textContent=s;b.onclick=()=>{fn(i);draw()};g.append(b)})}
group('#who',['実在人物','架空の嫁'],i=>k=i);group('#angle',titles,i=>a=i);
zoom.onclick=()=>zoom.setAttribute('aria-pressed',stage.classList.toggle('zoom'));
function draw(){
 document.querySelectorAll('nav').forEach((g,j)=>Array.from(g.children).forEach((b,i)=>b.setAttribute('aria-pressed',i===(j?a:k))));
 const item=data[k];stage.replaceChildren();
 document.querySelector('aside').textContent='足の前後差は、見本で'+(+item.feet[0]/10).toFixed(1)+'cm、InstantHMRで'+(+item.feet[1]/10).toFixed(1)+'cm。'+(k?'見本は両足をそろえています。':'見本の大きな一歩を再現できませんでした。')+'（床から全高の6%で測定）';
 item.cols.forEach((m,i)=>{const f=document.createElement('figure'),c=document.createElement('figcaption'),d=document.createElement('div'),p=new Image();d.className='frame';p.alt=captions[i]+'　'+titles[a];p.src=m.pics[a];c.textContent=captions[i]+(i?'　'+Number(m.scores[a]).toFixed(1)+'%':'　'+titles[a]);d.append(p);f.append(c,d);stage.append(f)})
}draw()</script></html>`);
