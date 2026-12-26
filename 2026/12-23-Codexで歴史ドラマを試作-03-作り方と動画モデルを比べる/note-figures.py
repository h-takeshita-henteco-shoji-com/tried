"""noteの図を、制作に使った映像と設計図から書き出す。"""
from playwright.sync_api import sync_playwright
from pathlib import Path as P
import sys
base=P(__file__).resolve().parent
css="""*{box-sizing:border-box}body{margin:0;width:1024px;color:#143643;background:#f6f4ed;font-family:'Hiragino Sans',sans-serif}article{padding:40px 44px 42px}h1{margin:0 0 26px;font:600 42px 'Hiragino Mincho ProN';letter-spacing:.02em}small{font-size:20px;letter-spacing:.14em;color:#94602b;display:block;margin-bottom:10px}section{display:grid;grid-template-columns:1fr 1fr;gap:18px}b{font-weight:600}figure{margin:0;background:#102e3c;color:white}video,img{width:100%;display:block}figcaption{font-size:24px;line-height:1.45;padding:12px 18px}footer{font-size:23px;line-height:1.65;margin-top:23px}em{color:#f1ce8a;font-style:normal}aside{margin:10px 0;padding:18px 21px;font-size:26px;background:white;display:flex;align-items:center;border-left:6px solid #307474;gap:16px}aside b{flex:0 0 284px}aside span{color:#8d5f21;font-size:23px}header{background:#133540;color:#fff;padding:18px;font-size:26px;text-align:center}i{display:block;text-align:center;font-style:normal;color:#926022;font-size:31px;line-height:1.3}.bar{display:flex;gap:3px;margin:18px 0 0}.bar div{background:#0f6062;color:white;font-size:23px;text-align:center;padding:15px 0;line-height:1.6}.bar div:nth-child(even){background:#864531}p{font-size:25px;margin:12px 0}"""
def vid(f,t,txt):
 return f'<figure><video muted src="{f}" data-t="{t}"></video><figcaption>{txt}</figcaption></figure>'
def grid(*a):return '<section>'+''.join(a)+'</section>'
def row(n,b,t):return f'<aside><span>{n}</span><b>{b}</b>{t}</aside>'
def chart(name,k,title,body,tail):
 html=f'<base href="{base.as_uri()}/"><style>{css}</style><article><small>値切らなくていい店　／　{int(k):02}</small><h1>{title}</h1>{body}<footer>{tail}</footer></article>'
 p.set_content(html)
 p.evaluate("""async()=>{await document.fonts.ready;await Promise.all([...document.querySelectorAll('video')].map(v=>new Promise(resolve=>{v.onseeked=resolve;v.currentTime=+v.dataset.t})));await Promise.all([...document.images].map(i=>i.decode()))}""")
 p.locator('article').screenshot(path=str(base/f'assets/note-{name}.png'))
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome',headless=True)
 p=b.new_page(viewport={'width':1024,'height':1500},device_scale_factor=1.25)
 p.goto((base/"rough/final/sources.html").as_uri());p.set_default_timeout(7000)
 chart('steps',1,'10分のドラマをどう作ったか',''.join(row(j,x,y) for j,x,y in [('01','史料を調べる','出来事と、創作する場面を分ける'),('02','脚本と絵コンテを書く','10場面に分け、台詞と構図を決める'),('03','顔と声を決める','人物の見本と、台詞の試聴用音声を作る'),('04','音声と静止画を並べる','全編の長さと場面の切り替えを確かめる'),('05','短い映像を作る','動作を付け、話す人の口を声に合わせる'),('06','編集して見直す','字幕や音を重ね、不自然な箇所を作り直す')]),'試作では何度も前の工程に戻りました。図は今回の経験をもとに、次に作るときの順序で並べたものです。')
 chart('tools',2,'私とCodex、生成AIの役割','<header>私　　脚本や構図を決め、結果を見て修正を頼む</header><i>↕</i><header>Codex　　処理を繰り返すためのプログラムを書く</header><i>↓</i>'+grid('<figure><figcaption><em>手元のパソコン</em><p>Pythonで台詞や時刻を管理する。FFmpegで映像と音を切り出し、つなぐ。</p></figcaption></figure>','<figure><figcaption><em>fal.aiを通じて使ったAI</em><p>画像、音声、映像を生成する。話している人の口を台詞に合わせる。</p></figcaption></figure>')+'<i>↓</i><header>試写用の動画と、複数の候補を見比べる画面</header>','私は試写画面で比べ、採用する映像と、作り直す箇所を決めました。')
 chart('cloth',3,'同じ指示で反物を持ち上げてもらった',grid(*[vid('cloth/assets/'+n+'.mp4',3.6,label) for n,label in [('B','Wan 3.0'),('H','Kling V4'),('E','Grok Imagine 1.5'),('A','MiniMax Hailuo 2.3')]]),'各映像の3.6秒付近。反物の幅、手の位置、顔の見え方を比べました。')
 chart('turns',4,'12秒の会話を、話す人ごとに分ける','<img src="rough/audit9/pilot/pair.png"><div class="bar">'+''.join(f'<div style="flex:{n}">{name}<br>{n}コマ</div>' for n,name in [(108,'左・高利'),(56,'右・清吉'),(50,'左・高利'),(74,'右・清吉')])+'</div>','1秒に24コマ。高利の2区間と清吉の2区間をそれぞれつなぎ、声と口の動きを合わせた後、元の時刻に戻しました。')
 chart('emotion',5,'清吉の表情が変わるまで',grid(*[vid('rough/audit9/pilot/emotion/C.mp4',t,l) for t,l in [(2,'高利「何か悪いことをしたか？」'),(5.4,'清吉「滅相もございません」'),(7.6,'高利「客は喜んでおるか？」'),(10.7,'清吉「大変な評判でございます」')]]),'同じ二人を映したまま、左の高利が話す間も、右の清吉の表情を見せました。')
 b.close()
