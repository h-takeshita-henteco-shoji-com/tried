"""試写用の動画から台詞ごとに音声付きの確認画面を作る。"""
import json,csv
from pathlib import Path as P
def read(name):return json.loads(P(name).read_text().split('=',1)[1].rstrip().rstrip(';'))
lines={n+j:x for a,b,n,g in read('../reading/cues.js')[0] for j,x in enumerate(g)}
spans={}
for a,b,s,i in read('ja.js'):
 spans.setdefault(i,[a,b])[1]=b
rows=[]
for i,x in lines.items():
 if x['role']=='語り':continue
 a,b=spans[i]
 rows.append([i,a,b,x['role'],x['text']])
assert len(spans)==len(lines)==90
inspection={int(i):[kind,note] for i,kind,note in csv.reader(open('inspection.tsv'),delimiter='\t')}
assert set(inspection)=={r[0] for r in rows} and len(rows)==73
with open('inspection.csv','w',encoding='utf-8-sig') as f:
 out=csv.writer(f)
 out.writerow(['発言番号','開始秒','終了秒','役','台詞','第9版の区分','確認内容'])
 for row in rows:
  row.extend(inspection[row[0]])
  out.writerow(row)
P('review.html').write_text("""<!doctype html><html lang=ja><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>台詞と口元の確認</title>
<style>
*{box-sizing:border-box}body{font:16px/1.65 system-ui;background:#102633;color:#fcf3dd;max-width:1160px;margin:auto;padding:16px}a,b{color:#f2c579}main{display:grid;grid-template-columns:60% 1fr;gap:18px}video{width:100%;background:black}aside{max-height:76vh;overflow:auto}button,select{font:inherit;padding:7px;background:#193745;color:inherit;border:1px solid #54717a;border-radius:5px;cursor:pointer;margin:2px}aside button{display:block;text-align:left;width:98%;margin-bottom:6px}button.on{border-color:#f2c579;background:#294956}#words{min-height:3.5em} @media(max-width:760px){main{display:block}aside{max-height:42vh}}#note{background:#193745;border-left:3px solid #f2c579;padding:9px 14px;margin:10px 0}#words{margin:8px 0;min-height:2em;font-size:18px}button,select{font-size:15px}header{display:flex;flex-wrap:wrap;justify-content:space-between}h2{margin:8px 0}#total{color:#f2c579}aside button:hover{border-color:#f2c579}#version{font-weight:600;color:#f2c579}</style>
<header><a href="index.html">本編へ戻る</a><a href="gaze.mp4">目線を左右で比較</a><a href="review-v8.html">第7版と第8版</a><a href="inspection.csv" download>73発言の記録を保存</a></header>
<h2>声と口元を見比べる</h2>
<main><section><div id=version>第9版</div><video controls playsinline preload=metadata></video><p id=words></p><div id=note></div><button id=swap>第8版と比較</button>
<button id=again>もう一度</button><button id=slow>半分の速さ</button><button id=next>次の台詞</button>
<p>判定は第9版のものです。「口元」は台詞の一部または全部で話者の口の動きを確認できたものです。音の一つひとつとの一致は未判定です。</p></section>
<div><select id=role><option value="">全員</option></select><select id=kind><option value="">全区分</option><option>今回の編集</option><option>話者の動画</option><option>聞き手</option><option>図解</option><option>目線</option><option>撮り直し</option><option>口元</option><option>画面外</option></select> <span id=total></span><aside></aside></div></main>
<script>
const rows="""+json.dumps(rows,ensure_ascii=False)+""";
const v=document.querySelector('video'),sel=document.querySelector('#role'),list=document.querySelector('aside'),words=document.querySelector('#words');
v.src='feature.mp4';
for(const name of new Set(rows.map(r=>r[3])))sel.add(new Option(name,name));
const kind=document.querySelector('#kind'),swap=document.querySelector('#swap'),version=document.querySelector('#version'),note=document.querySelector('#note');
let chosen,stop=0,old=false;
function show(r){
 chosen=r;
 words.textContent=r?r[3]+'　'+r[4]:'該当する台詞はありません';
 note.textContent=r?'第9版　'+r[5]+'　｜　'+r[6]:'';
 for(const btn of list.children)btn.classList.toggle('on',+btn.value===r?.[0]);
 for(const id of ['again','slow','swap','next']) document.getElementById(id).disabled=!r;
}
swap.onclick=()=>{
 old=!old;v.src=old?'feature-v8.mp4':'feature.mp4';
 version.textContent=old?'第8版　修正前':'第9版　修正後';
 swap.textContent=old?'第9版に戻す':'第8版と比較';choose(chosen)
};
function choose(r,rate=1){
 chosen=r;const [i,a,b,name,line]=r;stop=b+.25;v.currentTime=Math.max(0,a-.25);v.playbackRate=rate;
 show(r);
 for(const btn of list.children)btn.classList.toggle('on',+btn.value===i);
 v.play().catch(e=>{if(e.name!=="AbortError")throw e});
}
function draw(){
 v.pause();stop=0;list.replaceChildren();
 for(const r of rows.filter(r=>(!sel.value||sel.value===r[3])&&(!kind.value||kind.value===r[5]||(kind.value==='今回の編集'&&[48,50,52].includes(r[0]))))){
 const [i,a,b,name,line]=r,btn=document.createElement('button');btn.value=i;
 btn.textContent=Math.floor(a/60)+':'+String(Math.floor(a%60)).padStart(2,'0')+'　'+name+'　〔'+r[5]+'〕 '+line;
 btn.onclick=()=>choose(r);list.append(btn)}
 document.querySelector('#total').textContent=list.children.length+'件';
 show(rows.find(r=>r[0]===+list.firstChild?.value));if(chosen)v.currentTime=chosen[1]-.25
}
if(location.hash==='#changes')kind.value='今回の編集';
if(location.hash==='#gaze')kind.value='目線';
if(location.hash==='#retakes')kind.value='撮り直し';
kind.onchange=sel.onchange=draw;draw();
v.ontimeupdate=()=>{if(stop&&v.currentTime>=stop){v.pause();stop=0}};
document.querySelector('#again').onclick=()=>choose(chosen);
document.querySelector('#slow').onclick=()=>choose(chosen,.5);
document.querySelector('#next').onclick=()=>{const el=list.querySelector('.on')?.nextElementSibling||list.firstChild;el.click();el.scrollIntoView({block:'nearest'})};
</script></html>""")
print(len(rows))
