from pathlib import Path as P
import re,sys
s=P('../v10/index.html').read_text().replace('第10版','第11版').replace('1分46秒','約1分32秒').replace('../index-v9.html','../v10/index.html').replace('第9版と比較','第10版を開く')
s=s.replace('<button data-at="89.75">','<button data-at="67">1:07　言い出せないおきぬ</button> <button data-at="89.75">').replace('<button data-at="323">','<button data-at="214">3:34　儲けはどうする</button> <button data-at="279">4:39　姉妹の驚き</button> <button data-at="310.5">5:11　商人のぼやき</button> <button data-at="323">')
s=s.replace('<button id="sound"','<button id="compare" aria-pressed="false">第10版と比べる</button> <button id="sound"')
s=s.replace('音声ボタンを押すと、','「第10版と比べる」で、同じ位置の旧版を再生できます。音声ボタンを押すと、')
s=s.replace('let mode=0;',"""const compare=document.querySelector('#compare');
let mode=0,previous=false;
compare.onclick=()=>{previous=!previous;swap()};
""").replace('mode=(mode+1)%3;',"""mode=(mode+1)%3;swap()
};
function swap(){""").replace('sound.disabled=true;', 'compare.disabled=sound.disabled=true;').replace('sound.disabled=false;',"""compare.disabled=sound.disabled=false;
   compare.setAttribute('aria-pressed',String(previous));
   compare.textContent=previous?'第11版に戻る':'第10版と比べる';
   document.querySelector('header small').textContent=(previous?'第10版（比較中）':'第11版')+'　／　全10場　・　10分';""").replace('v.src=choices[mode];',"v.src=(previous?'../v10/':'')+choices[mode];")
from state import complete
if complete:s=s.replace('<footer>','<footer><a href="latest.mp4">▶ 姉妹と接客の二場面（35秒）</a>')
if not complete:s=s.replace("約1分32秒","約57秒").replace("第11版","第11版・先行試写").replace("先行試写の試写","先行試写").replace("「第10版と比べる」で","今回は冒頭、高利と清吉、商人の3場面を変更しました。「第10版と比べる」で").replace("4:39　姉妹の驚き","4:39　姉妹（旧版）").replace("7:51　値段の相談","7:51　値段の相談（旧版）")
P('index.html').write_text(s)
if 'publish-local' in sys.argv:
 P('../index.html').write_text(s.replace('<title>','<base href="v11/"><title>'))
