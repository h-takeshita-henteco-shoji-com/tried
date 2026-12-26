import {readFileSync,writeFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
import {join} from 'node:path';
const root=process.argv[2];
const rows=readFileSync(join(root,'scores.csv'),'utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(','));
const angles=['front','side','back','oblique','reverse'];
const labels=['正面','横','背面','斜め 45°','斜め −45°'];
const data={};
for(const key of ['scan','role']){
 for(const dir of ['reference','03/C','03/D','05/C','06/C']){
  data[key+'/'+dir]=angles.map(a=>execFileSync('cwebp',['-quiet','-q','93',join(root,key,dir,a+'.png'),'-o','-']).toString('base64'));
 }
}
writeFileSync(join(root,'index.html'),`<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>人物の復元を比べる｜第1回</title>
<style>
body{margin:auto;max-width:1060px;padding:20px;background:#f6f5ef;color:#193637;font:16px/1.6 system-ui,sans-serif}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:center}strong{font-size:14px;letter-spacing:.08em;color:#86542d}
h1{font:700 clamp(22px,4vw,34px) serif;margin:.3em 0}p{margin:.7em 0}
select{font:inherit;padding:6px;color:inherit;background:white;border:1px solid #738a82;border-radius:5px}
section{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
figure{margin:0;background:#e4e9e7;text-align:center}
figcaption{background:#224244;color:white;padding:6px}
figure:nth-child(2) figcaption{background:#23685f}figure:last-child figcaption{background:#72523f}
img{width:100%;display:block;cursor:zoom-in}small{display:block;margin-top:10px}a{color:#17685b}
dialog{padding:0;border:none;background:#e4e9e7}dialog img{max-height:90vh;cursor:zoom-out;object-fit:contain}
@media(max-width:650px){body{font-size:13px;padding:8px}figcaption{font-size:12px;padding:5px 0}header{gap:5px}}
</style>
<strong>へっこき嫁さ　／　形の検証　#307</strong>
<h1>正面から作った立体を見比べる</h1>
<header>
<select id="subject" aria-label="見本"><option value="role">架空の嫁</option><option value="scan">実在人物の着衣姿</option></select>
<select id="angle" aria-label="向き">${labels.map((s,i)=>'<option value="'+i+'">'+s+'</option>').join('')}</select>
<select id="trial" aria-label="入力"><option value="03">初回　正面だけ</option><option value="05">追加　3方向と寸法</option><option value="06">追加　正面と横</option></select>
</header>
<p id="note"></p><section></section>
<p>数値は見本と輪郭が重なる割合です。色と光をそろえました。画像を押すと拡大します。</p>
<small>実在人物の見本とその加工結果　<a href="https://huggingface.co/datasets/digitalrealitylab/HSRD-100">Digital Reality Lab, HSRD-100</a> ／ HSR0015-Body-023 ／ <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>。向きと縮尺を合わせ、形を推定して描画。</small>
<dialog><img alt="拡大"></dialog>
<script>
const data=${JSON.stringify(data)},rows=${JSON.stringify(rows)},get=s=>document.querySelector(s);
function show(){
 const key=get('#subject').value,a=+get('#angle').value,t=get('#trial').value;
 get('#note').textContent=t!='03'?'追加資料を使うのは中央の方式だけです。右は初回のままです。':key=='scan'?'手の形と、横から見たブーツの前後差を確認してください。':'結い髪と指先を確認してください。中央の人体と見本は同じ素体から作りました。';
 get('section').innerHTML=['reference',t+'/C','03/D'].map((dir,i)=>{
 const score=rows.find(r=>r[0]==key&&r[1]+'/'+r[2]==dir);
 return '<figure><figcaption>'+['見本','C　既存人体','D　TripoSR'][i]+(score?'　'+score[a+3]+'%':'')+'</figcaption><img alt="'+dir+'" src="data:image/webp;base64,'+data[key+'/'+dir][a]+'"></figure>';
 }).join('');
 document.querySelectorAll('figure img').forEach(img=>img.onclick=()=>{get('dialog img').src=img.src;get('dialog').showModal()});
}
get('dialog').onclick=()=>get('dialog').close();
document.querySelectorAll('select').forEach(s=>s.onchange=show);show()
</script></html>`);
