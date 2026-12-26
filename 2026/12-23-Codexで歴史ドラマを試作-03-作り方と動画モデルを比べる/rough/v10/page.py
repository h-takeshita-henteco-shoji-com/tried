from pathlib import Path as P
import re
old=P('index-v9.html')
s=old.read_text().replace('feature-v9.mp4','feature.mp4')
old.write_text(s.replace('feature.mp4','feature-v9.mp4'))
s=s.replace('第7稿の試写','第10版の試写').replace('第7稿　／　全10場の試写版　改訂9版　・　10分','第10版　／　全10場　・　10分')
s=s.replace('環境音・効果音あり','音楽と環境音あり').replace('id="sound" aria-pressed="true"','id="sound" title="押すと音声を切り替えます"')
s=s.replace('<button data-at="407.5">','<button data-at="367">6:07　清吉の心配</button> <button data-at="379">6:19　大変な評判</button> <button data-at="407.5">').replace('<button data-at="509.375">8:29　布を裁つ音','<button data-at="488">8:08　三人のやりとり</button> <button data-at="512.5">8:33　布を裁つ音')
s=re.sub('<p>全10場.*?</p>','<p>音声ボタンを押すと、音楽と環境音あり、環境音あり、台詞と語りのみの順で切り替わります。再生位置は変わりません。</p>',s)
s=re.sub('<footer>.*?</footer>','<footer><a href="highlights.mp4">▶ 変更点を見る（1分46秒）</a><a href="feature.mp4" download>本編を保存</a><a href="ambient.mp4">音楽なし</a><a href="voice.mp4">台詞と語りのみ</a><a href="ja.srt" download>字幕を保存</a><a href="../index-v9.html">第9版と比較</a><a href="../../production.html">制作の流れ</a></footer>',s)
s=s.replace('sound.onclick=()=>{',"""const choices=['feature.mp4','ambient.mp4','voice.mp4'],labels=['音楽と環境音あり','環境音あり','台詞と語りのみ'];
let mode=0;
sound.onclick=()=>{
 mode=(mode+1)%3;""").replace(",on=sound.getAttribute('aria-pressed')!=='true'","")
s=re.sub("   sound.setAttribute.*?\n   sound.textContent=.*?;","   sound.textContent=labels[mode];",s).replace("v.src=on?'feature.mp4':'voice-v9.mp4';","v.src=choices[mode];")
P('v10/index.html').write_text(s)
if P('v10/feature.mp4').exists():
 P('index.html').write_text(s.replace('<title>','<base href="v10/"><title>'))
