from pathlib import Path as P
import subprocess as sp,json,re,html
def probe(f):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',f]))
def digest(f,k):
 return sp.check_output(['ffmpeg','-v','error','-i',f,'-map','0:'+k,'-c','copy','-f','hash','-'])
src='../final/feature.mp4'
dest='upload.mp4'
for k in 'va':assert digest(src,k)==digest(dest,k)
v,a=probe(dest)['streams']
assert v['width']==1280 and v['height']==720 and int(v['nb_frames'])==14880 and float(a['duration'])==620
for f in ['thumbnail.jpg','alternate.jpg']:
 im=probe(f)['streams'][0];assert (im['width'],im['height'])==(3840,2160)
subs=P('ja.srt').read_text()
assert subs==P('../final/ja.srt').read_text() and subs.count('-->')==141
title=P('title.txt').read_text().strip()
description=P('description.txt').read_text().strip()
assert len(title)<=100 and len(description)<=5000 and '三越' not in title+description
ts=[int(m)*60+int(s) for m,s in re.findall(r'^(\d+):(\d+) ',description,re.M)]
assert ts==[int(float(c['start_time'])) for c in probe(src)['chapters']]
assert all(b-a>=10 for a,b in zip(ts,ts[1:]+[620]))
print('OK',len(title),len(description),ts)
page="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>値切らなくていい店｜YouTube 投稿準備</title>
<style>
*{box-sizing:border-box}body{background:#0c212b;color:#fff5df;margin:0;font:16px/1.75 system-ui}main{max-width:1080px;margin:auto;padding:36px 4% 64px}h1,h2{font-family:YuMincho,serif;font-weight:500}h1{font-size:clamp(28px,5vw,44px);margin:8px 0 20px}h2{margin:0;font-size:23px}small,summary{color:#eaba70}a{color:#ace0e7;text-underline-offset:4px}nav,header{display:flex;flex-wrap:wrap;gap:16px;align-items:center}header{justify-content:space-between;margin:32px 0 12px}nav{border-block:1px solid #47606a;padding:15px 0}section{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:30px}img{width:100%;height:auto;display:block;margin-bottom:6px}button,.go{font:inherit;cursor:pointer;background:#eac585;color:#102633;border:none;padding:6px 14px;border-radius:5px;text-decoration:none}textarea{width:100%;font:inherit;line-height:1.6;background:#122f3b;color:#fcf8ee;padding:15px;border:1px solid #43606a;border-radius:6px;resize:vertical}li{margin-bottom:10px}summary{cursor:pointer}@media(max-width:620px){section{grid-template-columns:1fr}main{padding-top:20px}}
</style><main><small>YouTube 投稿準備　／　10分20秒　・　日本語</small><h1>値切らなくていい店</h1>
<nav><a class="go" href="https://studio.youtube.com/" target="_blank" rel="noopener">YouTube Studio を開く</a><a href="upload.mp4">投稿用動画を確認</a><a href="ja.srt" download>日本語字幕</a><a href="../final/index.html">完成版を再生</a></nav>
<section><div><a href="thumbnail.jpg"><img src="thumbnail.jpg" alt="三井高利の物語　値切らなくていい店">推奨案　作品名を大きく見せる</a></div><div><a href="alternate.jpg"><img src="alternate.jpg" alt="同じ布なのに値が違う？">別案　値段の違いを問いかける</a></div></section>"""
for k,name,body,n in [('title','タイトル',title,2),('description','概要欄とチャプター',description,13)]:
 page+=f'<header><h2>{name}</h2><button data-id="{k}">コピー</button></header><textarea aria-label="{name}" id="{k}" rows="{n}">{html.escape(body)}</textarea>'
page+="""<header><h2>投稿時の確認</h2></header><ol>
<li>「作成」から動画をアップロードし、同じフォルダの <b>upload.mp4</b> を選びます。音声と映像は完成版と同じです。</li>
<li>タイトルと概要欄を貼り付け、<b>thumbnail.jpg</b> を指定します。<a href="https://support.google.com/youtube/answer/72431?hl=ja">サムネイルの設定</a></li>
<li>実在した人物を写実的に描き、創作した台詞を話すため、<b>「AI の使用」は「はい」</b>を選びます。<a href="https://support.google.com/youtube/answer/14328491?hl=ja">開示の対象</a></li>
<li>動画の言語は日本語です。一般向けの歴史ドラマとして、視聴者層は「子ども向けではありません」を想定しています。子どもを主な対象に制作した場合は設定を見直してください。<a href="https://support.google.com/youtube/answer/9528076?hl=ja">視聴者層の判断</a></li>
<li>字幕の追加で日本語を選び、<b>ja.srt</b> をタイムコード付きで読み込みます。<a href="https://support.google.com/youtube/answer/2734698?hl=ja">字幕の形式</a></li>
<li>公開前に、0分01秒台の最初の字幕、4分39秒の姉妹、10分のクレジットを確認します。<a href="https://support.google.com/youtube/answer/9884579?hl=ja">チャプターの設定</a></li>
</ol><p>動画と字幕は別ファイルです。音声だけの確認用動画や旧版はこのフォルダに含めていません。</p></main>
<script>for(const b of document.querySelectorAll('button'))b.onclick=async()=>{let el=document.getElementById(b.dataset.id);el.focus();el.select();let ok=false;try{await navigator.clipboard.writeText(el.value);ok=true}catch(e){ok=document.execCommand('copy')}b.textContent=ok?'コピーしました':'選択中に⌘C';setTimeout(()=>b.textContent='コピー',2200)}</script></html>"""
P('index.html').write_text(page)
