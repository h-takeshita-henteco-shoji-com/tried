import base64, json, os
from pathlib import Path

out = Path(os.environ["O"])


def video(file):
    return "data:video/mp4;base64," + base64.b64encode(file.read_bytes()).decode()


titles = dict(
    zip(
        "shy laugh turn wring carry fall walk sit bow left right up down fist hold smile anger sad surprise blink height build face arm leg".split(),
        "恥ずかしそうに下を向く 口元を手で隠しながら笑う 姑に呼ばれて振り返る 雑巾を絞る 両手でお膳を運ぶ 驚いて尻もちをつく 歩く 座る お辞儀 左を向く 右を向く 見上げる うなずく 握って開く 器を持つ 笑顔 怒り 悲しみ 驚き まばたき 身長 胴回り 顔幅 腕の長さ 脚の長さ".split(),
    )
)
notes = [
    "先に目を伏せ、首を傾けて背を丸めます。上唇が最大7.8cm下がりました。",
    "手で口を覆い、目を細めて頭を小刻みに動かします。笑い声はありません。",
    "姑の「ちょっと」という声を想定。足を動かさず、目、首、胴の順で顔を約108度回します。",
    "左右の手首を逆に回し、布の縞をねじります。布の変形は手の角度に合わせています。",
    "お膳を持ち上げて2歩で94cm進みます。食器はお膳に固定しています。",
    "驚いて上体を反らし、腰を下ろします。着地時の腰は床の高さです。",
]


def page(data, compare=False):
    filename = "compare.html" if compare else "index.html"
    title = "25例を見比べる" if compare else "6つの演技を見る"
    info = (
        "試作の番号を押すと表示を切り替えられます。2つに絞ると大きく比べられます。"
        if compare
        else "Codexで作った無音の試作です。各動画は約3秒です。"
    )
    html = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>@@</title><style>
*{box-sizing:border-box}body{margin:22px auto;background:#f7f5ef;color:#193439;font:16px/1.6 system-ui;max-width:1100px;padding:0 18px}
small{color:#17645a;font-weight:700;letter-spacing:.13em}h1{margin:0;font:700 clamp(26px,4vw,38px) serif}p{margin:6px 0 16px}
section{display:grid;grid-template-columns: minmax(225px,30%) 1fr;gap:24px}nav{display:flex;flex-direction:column;gap:6px;max-height:66vh;overflow:auto}
button{font:inherit;font-size:15px;text-align:left;padding:11px;background:white;color:inherit;border:1px solid #d1dbd6;border-radius:8px;cursor:pointer}button[aria-pressed=true],button:hover{background:#145c54;color:white}article{display:flex;gap:10px;justify-content:center}figure{margin:0;min-width:0}video{width:100%;max-height:62vh;display:block;background:#eaf3f2;border-radius:6px}figcaption{font-weight:bold;margin-bottom:6px}footer{font-size:14px;color:#536061;border-top:1px solid #cdd6d4;padding:10px 0}
#trials{display:flex;gap:5px;flex-wrap:wrap;margin-bottom:6px}#trials:empty{display:none}#trials button{padding:4px 9px}main{min-width:0}article{flex-wrap:wrap}figure{flex:1 1 28%}article:has(figure:nth-child(3)) figure{max-width:33%} figcaption{font-size:14px}
@media(min-width:741px){article:has(figure:nth-child(7)) figure{flex:1 1 21%;max-width:24%}}
@media(max-width:740px){section{display:flex;flex-direction:column-reverse;gap:6px}nav{max-height:36vh}body{margin:10px auto}button{padding:7px}p{font-size:14px;margin-bottom:6px}}
</style><small>GNM BODY　 /　 MOTION STUDY</small><h1>@@</h1><p>##</p>
<section><nav></nav><main><div id="trials"></div><strong id="current"></strong><article></article><p id="note"></p><div style="display:flex;align-items:center;gap:10px"><button id="again">最初から再生</button><button id="pause">一時停止</button><input id="seek" type="range" min="0" max="3" step="0.01" value="0" aria-label="再生位置" style="min-width:20px;flex:1;width:50px"></div></main></section>
<footer>関節の動きを確認するための模型です。腕の付け根や腰などに表面の重なりがあります。<br>Google GNM Body v4.0 · Copyright 2026 Google LLC · Apache 2.0 · 姿勢、表情、体形、配色を変更</footer>
<script>const data=DATA, titles=TITLES,notes=NOTES;
const nav=document.querySelector('nav'),stage=document.querySelector('article');
const videos=()=>Array.from(stage.querySelectorAll('video')),seek=document.querySelector('#seek'),stopBtn=document.querySelector('#pause');
function pauseAll(){videos().forEach(v=>v.pause());stopBtn.textContent='続きから'}
stopBtn.onclick=()=>{if(videos().some(v=>!v.paused)){pauseAll();return}videos().forEach(v=>{v.currentTime=+seek.value;v.play().catch(()=>{})});stopBtn.textContent='一時停止'};
seek.oninput=()=>{pauseAll();videos().forEach(v=>v.currentTime=+seek.value)};
function play(){stopBtn.textContent='一時停止';seek.value=0;for(let v of stage.querySelectorAll('video')){v.currentTime=0;v.play().catch(()=>{})}}
const names=['GPT-6.2 Sol','GPT-6.3 Astra','Gemini 4 Neon · High','Claude Opus 5.6','Claude Fable 5.2','GPT-6.1 Terra','Claude Sonnet 5.6'];
let reveal=false;
function label(n){return reveal?names[n]:'試作 '+(n+1)}
let active=0;const visible=Object.values(data)[0].map(()=>true);
if(visible.length>2)visible.forEach((_,i)=>{let b=document.createElement('button');b.textContent='試作 '+(i+1);b.setAttribute('aria-pressed','true');b.onclick=()=>{if(visible[i]&&visible.filter(Boolean).length===1)return;visible[i]=!visible[i];b.setAttribute('aria-pressed',visible[i]);select(active)};document.querySelector('#trials').append(b)});
if(visible.length===7){
const pair=document.createElement('button');pair.id='pair';pair.textContent='追加の2つだけ';
pair.onclick=()=>{
 const all=visible.every((show,i)=>show===(i>=5));
 visible.forEach((_,i)=>{visible[i]=all||i>=5;document.querySelector('#trials').children[i].setAttribute('aria-pressed',visible[i])});
 select(active);
};
const focus=document.createElement('button');focus.id='focus';focus.textContent='雑巾絞りの差を見る';
focus.onclick=()=>{
 visible.forEach((_,i)=>{visible[i]=i>=5;document.querySelector('#trials').children[i].setAttribute('aria-pressed',visible[i])});
 select(Object.keys(data).indexOf('wring'));
 pauseAll();seek.value=2.25;
 for(const v of videos())v.currentTime=2.25;
 document.querySelector('#note').textContent='2.25秒の時点で、試作6と7は手首を逆方向にひねっています。';
};
document.querySelector('#trials').append(pair,focus)
}
if(visible.length>1&&visible.length<=names.length){
const toggle=document.createElement('button');toggle.id='showNames';toggle.textContent='モデル名を表示';
toggle.onclick=()=>{reveal=!reveal;toggle.textContent=reveal?'モデル名を隠す':'モデル名を表示';stage.querySelectorAll('figcaption').forEach(c=>c.textContent=label(+c.dataset.n))};
document.querySelector('#trials').append(toggle)}
function select(i){active=i;
const pairButton=document.querySelector('#pair');
if(pairButton)pairButton.textContent=visible.every((show,n)=>show===(n>=5))?'全て表示':'追加の2つだけ';
videos().forEach(v=>{v.pause();v.removeAttribute('src');v.load()});
stage.replaceChildren();Array.from(nav.children).forEach((b,n)=>b.setAttribute('aria-pressed',i===n));let key=Object.keys(data)[i];document.querySelector('#current').textContent=data[key].length>1?titles[key]:''; for(const [n,src] of data[key].entries()){if(!visible[n])continue;let f=document.createElement('figure'),v=document.createElement('video'),c=document.createElement('figcaption');c.dataset.n=n;c.textContent=data[key].length>1?label(n):titles[key];if(!stage.children.length)v.ontimeupdate=()=>{if(!v.paused){seek.value=v.currentTime;for(let w of videos().slice(1))if(w.readyState>=2&&Math.abs(w.currentTime-v.currentTime)>.09)w.currentTime=v.currentTime}};v.loop=v.muted=v.playsInline=true;v.src=src;f.append(c,v);stage.append(f)}document.querySelector('#note').textContent=Object.keys(data).length===6?notes[i]:'';play()}
Object.keys(data).forEach((k,i)=>{let b=document.createElement('button');b.textContent=String(i+1).padStart(2,'0')+'　'+titles[k];b.onclick=()=>select(i);nav.append(b)});document.querySelector('#again').onclick=play;if(location.hash==="#wring"&&document.querySelector("#focus"))document.querySelector("#focus").click();else select(0)
</script></html>"""
    (out / filename).write_text(
        html.replace("@@", title)
        .replace("##", info)
        .replace("NOTES", json.dumps(notes))
        .replace("TITLES", json.dumps(titles))
        .replace("DATA", json.dumps(data))
    )


if __name__ == "__main__":
    page({k: [video(out / (k + ".mp4"))] for k in list(titles)[:6]})
