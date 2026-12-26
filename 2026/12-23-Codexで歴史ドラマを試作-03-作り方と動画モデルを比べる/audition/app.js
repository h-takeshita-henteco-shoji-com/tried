const $=s=>document.querySelector(s),player=new Audio(),ref=$('#pair audio'),storage='echigoya-voices-268-1';
let selected={},memo={},idx=0,current='',queue=[],canSave=true;
try{const stored=JSON.parse(localStorage.getItem(storage)||'{}');selected=stored.selected||{};memo=stored.memo||{}}catch{canSave=false}
const count=roles.reduce((n,r)=>n+Object.keys(r.clips).length,0);
function info(){
 $('#status').textContent=count+'本の音声　／　'+(canSave?'選択とメモはこのブラウザに自動保存します。':'選択を残すには配役表を保存してください。')+' 波形を押すと途中から聴けます。';
}
function persist(){try{localStorage.setItem(storage,JSON.stringify({selected,memo}))}catch{canSave=false}info()}
function sync(){
 const n=Object.keys(selected).length;
 $('#counter').textContent=n+' / '+roles.length+' 役 選択済み';
 $('#cast').disabled=!n;$('#clear').disabled=!selected[idx];
 document.querySelectorAll('nav button').forEach((b,i)=>{
 b.classList.toggle('sel',idx===i); b.querySelector('em').textContent=selected[i]||'';
 $('#role').options[i].textContent=roles[i].name+(selected[i]?'　·　'+selected[i]:'');
 });
 document.querySelectorAll('article').forEach(a=>{
 const v=a.dataset.voice,yes=selected[idx]===v,chosen=a.querySelector('.pick');
 a.classList.toggle('chosen',yes);chosen.textContent=yes?'✓ 選択中':'選ぶ';chosen.setAttribute('aria-pressed',yes);
 });
 const conflicts=roles.filter((r,i)=>i!==idx&&selected[idx]&&selected[idx]===selected[i]).map(r=>r.name);
 $('#warning').textContent=conflicts.length?'同じ声を選んだ役　'+conflicts.join('、'):'';
}
function draw(){
 document.querySelectorAll('article').forEach(a=>{
 const active=a.dataset.voice===current&&!player.paused;
 a.classList.toggle('active',active);
 a.querySelector('.play b').textContent=active?'Ⅱ':'▶';
 const wave=a.querySelector('svg');
 if(wave)wave.querySelector('rect').setAttribute('width',a.dataset.voice===current&&player.duration?player.currentTime/player.duration*400:0);
 });
 $('#meter').textContent=current?current+'　'+player.currentTime.toFixed(1)+' 秒':'';
}
function stop(){player.pause();ref.pause();current='';queue=[];draw()}
function play(i,v,at=0){
 if(idx!==i)show(i,true);
 ref.pause();current=v;
 player.src=roles[i].clips[v].file;player.currentTime=at;
 player.play().catch(e=>{if(e.name!=='AbortError')$('#warning').textContent='再生できませんでした。音声ファイルをご確認ください。'});
 draw()
}
function advance(){
 if(queue.length){const [i,v]=queue.shift();play(i,v)}
 else if($('#loop').checked&&current)play(idx,current);else stop();
}
function start(items){stop();queue=items;advance()}
function show(i,follow=false){
 if(!follow)stop();idx=i;const r=roles[i];
 $('#name').textContent=i===5?'三井高利':r.name;
 $('#model').textContent='第'+Number(r.scene)+'場　／　'+(i===14?'Eleven v4':'Eleven v3 Dialogue');
 $('blockquote').textContent='「'+r.text+'」';$('#note').textContent=r.note;
 $('#memo').value=memo[i]||'';$('#role').value=i;
 $('#position').textContent=(i+1)+' / '+roles.length;
 $('#prev').disabled=!i;$('#next').disabled=i===roles.length-1;
 $('#pair').hidden=i>1;$('#pair').style.display=i>1?'none':'flex';
 $('#list').replaceChildren();
 r.voices.forEach(v=>{
 const clip=r.clips[v],a=document.createElement('article');a.dataset.voice=v;
 a.innerHTML='<button class="play"><b>▶</b>'+v+'</button><div class="graph"></div><span>'+(clip?clip.duration.toFixed(1)+'秒':'未生成')+'</span><button class="pick">選ぶ</button>';
 $('#list').append(a);
 if(!clip){a.querySelectorAll('button').forEach(b=>b.disabled=true);return}
 const path=clip.bars.map((h,k)=>'M'+(k*4+2)+' '+(50-h/2)+'v'+h).join(' ');
 a.querySelector('.graph').innerHTML='<svg class="wave" viewBox="0 0 400 100" preserveAspectRatio="none" aria-hidden="true"><defs><clipPath id="mask'+v+'"><rect height="100" width="0"/></clipPath></defs><path d="'+path+'" stroke="#7897a2" stroke-width="2.5"/><path d="'+path+'" stroke="#f4c983" stroke-width="2.5" clip-path="url(#mask'+v+')"/></svg>';
 if(clip.prior){let p=document.createElement('small');p.textContent=clip.prior;a.append(p)}
 a.querySelector('.play').onclick=()=>{queue=[];if(current!==v)play(i,v);else if(player.paused)player.play();else player.pause()};
 a.querySelector('svg').onclick=e=>{const box=e.currentTarget.getBoundingClientRect();queue=[];play(i,v,clip.duration*(e.clientX-box.left)/box.width)};
 a.querySelector('.pick').onclick=()=>{if(selected[i]===v)delete selected[i];else selected[i]=v;persist();sync()}
 });
 $('#playall').disabled=!Object.keys(r.clips).length;sync();draw()
}
roles.forEach((r,i)=>{
 if([0,5,9,14].includes(i)){const t=document.createElement('small');t.textContent=({0:'第2場　呉服店と母娘',5:'越後屋の人々',9:'町の人々',14:'ナレーション'})[i];$('nav').append(t)}
 const b=document.createElement('button');b.innerHTML='<span>'+String(i+1).padStart(2,'0')+'</span>'+r.name+'<em></em>';b.onclick=()=>show(i);$('nav').append(b);
 $('#role').add(new Option(r.name,i))
});
$('#role').onchange=e=>show(+e.target.value);
$('#playall').onclick=()=>start(roles[idx].voices.filter(v=>roles[idx].clips[v]).map(v=>[idx,v]));
$('#cast').onclick=()=>start(roles.flatMap((r,i)=>selected[i]&&r.clips[selected[i]]?[[i,selected[i]]]:[]));
$('#stop').onclick=stop;$('#prev').onclick=()=>show(idx-1);$('#next').onclick=()=>show(idx+1);
$('#memo').oninput=e=>{memo[idx]=e.target.value;persist()};
$('#clear').onclick=()=>{delete selected[idx];persist();sync()};
$('#save').onclick=()=>{
 const lines=[['役','声','モデル','メモ'],...roles.map((r,i)=>[r.name,selected[i]||'保留',i===14?'Eleven v4':'Eleven v3 Dialogue',memo[i]||''])];
 const csv=lines.map(row=>row.map(x=>'"'+x.replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"').join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF',csv],{type:'text/csv;charset=utf-8'}));a.download='越後屋の配役.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)
};
player.onended=advance;player.onplay=player.onpause=player.ontimeupdate=draw;
ref.onplay=()=>{player.pause();current='';queue=[];draw()};
info();show(0)
