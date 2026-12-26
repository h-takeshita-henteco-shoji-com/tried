from pathlib import Path as P
import re,sys,html
sys.path.insert(0,'../../code/note')
from article_to_note_html import convert
raw=P('article.md').read_text()
title,body=convert(raw)
for kind,pat in [('FIG',r'^!\[(.*?)\]\((.*?)\)$'),('AUDIO',r'^\[音声: (.*?)\]\((.*?)\)$')]:
 for i,(caption,f) in enumerate(re.findall(pat,raw,re.M),1):
  assert P(f).is_file()
  media=f'<img loading="lazy" alt="{caption}" src="{f}">' if kind=='FIG' else f'<audio controls preload="metadata" src="{f}"></audio>'
  body=body.replace(f'[[{kind}{i}]]',media+'<small>'+caption+'</small>')
assert '[[' not in body
head="""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AIを使って動画を作る方法を整理した</title>
<style>body{background:#fefdfa;margin:auto;color:#192e33;max-width:720px;padding:44px 6% 100px;font:17px/1.93 system-ui;overflow-wrap:anywhere}h1,h2,h3{line-height:1.5}h1{font-size:clamp(26px,4vw,37px)}h2{margin-top:2.6em;font-size:1.46em}h3{margin-top:2em}p{margin:1.35em 0}a{color:#11665d;text-underline-offset:4px}img,audio{width:100%;display:block;margin-top:2em}small{display:block;color:#58686b;margin:.65em 0 2.3em;line-height:1.6}blockquote{border-left:4px solid #bb9864;margin:24px 0;padding-left:1.3em}pre{padding:1em;background:#eaf0f0;white-space:pre-wrap}summary{cursor:pointer}footer{border-top:1px solid #adbdbe;padding-top:1.5em}</style><small>note 記事案　／　未公開</small>"""
P('article.html').write_text(head+'<h1>'+title+'</h1>'+body+'''<script>document.querySelectorAll('audio').forEach(a=>a.addEventListener('play',()=>document.querySelectorAll('audio').forEach(b=>{if(b!==a)b.pause()})));</script>'''+'<footer>執筆用の資料　<a href="rough/audit9/pilot/emotion/split.py">切り出しのコード</a>　<a href="rough/audit9/pilot/emotion/join.py">合成のコード</a>　<a href="rough/final/index.html">完成版</a></footer></html>')
print(len(raw),len(re.sub(r'\(https?://[^)]*\)|^!.*$|^\[音声.*$','',raw,flags=re.M)),body.count('<img'),body.count('<audio'))
