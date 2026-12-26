"""台本と録音から、試聴用の音声と映像編集用の時刻表を作る。
~/.venvs/tried-audio/bin/python henrobo_audio.py
第14稿は henrobo_audio.py --v14 で 268/v14 に出力する。
第5稿は henrobo_audio.py --v5 で 268/v5 に出力する。
通常の作業先は ~/henrobo-video/268。voice に各行の録音、直下に章の切り替え音を置く。
"""
import json
import re
import subprocess
import argparse
from pathlib import Path

import numpy as np
import soundfile as sf

DAY = Path(__file__).resolve().parent
WORK = Path.home() / "henrobo-video/268"
SCRIPT = DAY / "henrobo-script.md"
CHIMES = (4, 7, 11, 16)
TITLE = "AIを使って動画を作る方法を整理した"
SR = 24000


def extract(path, start=0, end=None):
    args = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", str(path)]
    if end is not None:
        args += ["-t", str(end - start)]
    raw = subprocess.check_output(args + ["-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"])
    return np.frombuffer(raw, np.float32)


def build():
    scenes = json.loads((WORK / "voice/lines.json").read_text())
    by_no = {sc["no"]: sc for sc in scenes}
    events, chapters = [], []
    pos = 0
    mix = WORK / "narration.wav"

    def gap(duration):
        nonlocal pos
        n = round(duration * SR)
        track.write(np.zeros(n, dtype=np.float32))
        pos += n

    def add(kind, label, audio, target=-20, **extra):
        nonlocal pos
        assert len(audio) and np.isfinite(audio).all(), label
        rms = np.sqrt(np.mean(audio ** 2))
        gain = min(0.88 / max(1e-6, np.max(np.abs(audio))), 10 ** (target / 20) / max(rms, 1e-6))
        track.write(audio * gain)
        events.append(dict(scene=no, start=pos / SR, end=(pos+len(audio))/SR,
                           kind=kind, text=label, **extra))
        pos += len(audio)

    with sf.SoundFile(mix, "w", SR, 1, subtype="PCM_16") as track:
        for line in SCRIPT.read_text().splitlines():
            heading = re.match(r"^## (\d+)\. (.*)", line)
            if heading:
                if chapters:
                    assert index == len(lines)
                    gap(0.8)
                no = int(heading[1])
                lines = by_no[no]["lines"]
                chapters.append((pos, heading[2]))
                index, inserted = 0, False
                gap(0.6)
                if no in CHIMES:
                    add("chime", "章の切り替え", extract(WORK / "シーン切り替え1.mp3"), -25)
                    gap(0.45)
            elif line.startswith("> "):
                item = lines[index]
                assert line.split("へんロボ: ", 1)[1] == item["text"]
                if index or inserted:
                    gap(0.4 if inserted else 2.25 if item["pauseBefore"] else 0.75)
                x, rate = sf.read(WORK / "voice" / item["file"])
                assert rate == SR and x.ndim == 1
                add("speech", item["text"], x, file=item["file"], glint=item["glint"])
                inserted = False
                index += 1
            elif line.startswith("["):
                label, path, *ranges = line[1:-1].split("｜")
                gap(0.4)
                start, end = map(float, ranges[0].split("–")) if ranges else (0, None)
                if path.startswith("rough/audit9/pilot/"):
                    start = round(24 * start) / 24
                silent = label.startswith("比較")
                x = np.zeros(round((end-start)*SR)) if silent else extract(DAY/path, start, end)
                if end is not None:
                    assert abs(len(x) / SR - (end-start)) < 0.04
                add("comparison" if silent else "sample", label, x, file=path, offset=start)
                inserted = True
        assert index == len(lines)
        gap(0.8)
    assert sum(e["kind"] == "speech" for e in events) == sum(len(sc["lines"]) for sc in scenes)
    (WORK / "timeline.json").write_text(json.dumps(events, ensure_ascii=False, indent=2))
    meta = WORK / "chapters.txt"
    with meta.open("w") as f:
        print(";FFMETADATA1", f"title={TITLE}", "artist=へんロボ", sep="\n", file=f)
        for (start, title), (end, _) in zip(chapters, chapters[1:]+[(pos, "")]):
            print("[CHAPTER]", f"TIMEBASE=1/{SR}", f"START={start}", f"END={end}", f"title={title}", sep="\n", file=f)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mix, "-i", meta, "-map_metadata", "1",
                    "-map_chapters", "1", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart",
                    WORK / "henrobo-268.m4a"], check=True)
    print(len(events), "events", round(pos/SR, 2), "seconds")


def review():
    """章・台詞単位で試聴できるローカルページ。映像は既存素材の引用箇所だけを同期する。"""
    events = json.loads((WORK / "timeline.json").read_text())
    titles = re.findall(r"^## [0-9]+\. (.*)", SCRIPT.read_text(), re.M)
    for event in events:
        if "offset" in event:
            event["movies"] = [(DAY / f).as_uri() for f in event["file"].split(",") if f.endswith(".mp4")]
    html = """<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>へんロボ｜音声試聴</title>
<style>
*{box-sizing:border-box}body{margin:0;font:16px/1.7 system-ui;background:#f7f5ee;color:#163744}
main{display:grid;grid-template-columns:minmax(380px,55%) 1fr;height:100dvh}
section{padding:3vw;background:#112f39;color:#fff9e8;display:flex;flex-direction:column;justify-content:center}
h1{font-size:clamp(18px,2vw,30px);margin:.4em 0 1em}small,time{color:#ffc672}
aside{overflow:auto;padding:1em}h2{font-size:17px;margin:1.7em 0 .5em}
button,select{font:inherit;text-align:left;padding:9px;cursor:pointer;color:inherit;border:none;background:none;border-radius:6px}
button{display:block;width:100%;font-size:15px}button:hover{background:#e9e6db}button.on{background:#fce0ac}
select{background:#23525e;width:100%}audio{width:100%;margin:16px 0}
time{color:#985126;font:13px monospace;margin-right:12px}
#stage{aspect-ratio:16/9;display:grid;align-items:center;justify-items:center;background:#0b222a;border-radius:8px;margin-top:18px;overflow:hidden}
#stage.multi{grid-template-columns:1fr 1fr}video{width:100%;min-height:0;max-height:100%;object-fit:contain}
#stage.multi{grid-template-rows:1fr 1fr}
.tile{position:relative;width:100%;height:100%;min-height:0}
.tile video{height:100%}
.tile span{position:absolute;left:0;top:0;font-size:clamp(10px,1vw,15px);background:#112f39dd;padding:1px 5px}
#message{padding:6%;font-size:clamp(19px,2.1vw,34px);text-align:center}
@media(max-width:800px){main{display:flex;flex-direction:column}section{padding:12px}h1{margin:0}#stage{max-height:30dvh;aspect-ratio:auto;height:28dvh}audio{margin:8px 0 0}small{font-size:11px}}
</style><main><section><small>へんロボ　／　音声試聴用　・　映像は比較と本編の抜粋のみ</small>
<h1>PAGE_TITLE</h1><select aria-label="場面"></select>
<div id="stage"></div><audio controls src="henrobo-268.m4a"></audio>
<small>場面を選ぶか、台詞を押すと、そこから再生します。</small></section><aside></aside></main>
<script>
const events=EVENTS, names=TITLES, audio=document.querySelector('audio'),list=document.querySelector('aside'),stage=document.querySelector('#stage'),sel=document.querySelector('select');
const items=[], starts=[];
let current=-1;
function jump(t){audio.currentTime=t;audio.play()}
for(let [i,e] of events.entries()){
 if(starts[e.scene]===undefined){
 starts[e.scene]=e.start;const title=e.scene+'　'+names[e.scene-1];sel.add(new Option(title,e.start));
 let h=document.createElement('h2');h.textContent=title;list.append(h)}
 let b=document.createElement('button'), t=document.createElement('time');
 t.textContent=Math.floor(e.start/60)+':'+String(Math.floor(e.start%60)).padStart(2,'0');b.append(t,e.text);
 b.onclick=()=>jump(e.start);items.push(b);list.append(b)}
sel.onchange=()=>jump(+sel.value);
function sync(){
 let now=audio.currentTime, i=Math.max(0,events.findLastIndex(e=>e.start<=now+0.001)), e=events[i];
 if(current!==i){
 items[current]?.classList.remove('on');current=i;sel.selectedIndex=e.scene-1;
 let b=items[i];b.classList.add('on');list.scrollTop=b.offsetTop-list.offsetTop-list.clientHeight*.38;
 stage.replaceChildren();stage.className=e.movies?.length>1?'multi':'';
 if(e.movies?.length){for(let url of e.movies){
 const v=document.createElement('video');v.muted=true;v.playsInline=true;v.src=url;v.currentTime=e.offset;
 if(e.movies.length===4&&e.text.includes('左上から')){
 const box=document.createElement('div'),label=document.createElement('span');box.className='tile';
 label.textContent=e.text.split('左上から')[1].split('、')[stage.children.length];
 box.append(v,label);stage.append(box)}else stage.append(v)}}
 else{let d=document.createElement('div');d.id='message';d.textContent=e.text;stage.append(d)}}
 for(let v of stage.querySelectorAll('video')){
 const t=e.offset+Math.max(0,Math.min(e.end,now)-e.start);
 if(v.readyState>=1&&!v.seeking&&Math.abs(v.currentTime-t)>.12)v.currentTime=t;
 v.playbackRate=audio.playbackRate;
 if(audio.paused||now>=e.end)v.pause();else if(v.paused)v.play().catch(()=>{})}}
setInterval(sync,60);sync();
</script></html>"""
    (WORK / "review.html").write_text(html.replace("PAGE_TITLE", TITLE).replace("EVENTS", json.dumps(events,ensure_ascii=False))
                                     .replace("TITLES",json.dumps(titles,ensure_ascii=False)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    versions = parser.add_mutually_exclusive_group()
    versions.add_argument("--v14", action="store_true", help="第14稿と専用の録音を使う")
    versions.add_argument("--v5", action="store_true", help="第5稿と専用の録音を使う")
    args = parser.parse_args()
    if args.v14:
        WORK = WORK / "v14"
        SCRIPT = WORK / "record.md"
        approved = (DAY / "henrobo-script-v14.md").read_text()
        TITLE = approved.splitlines()[0].removeprefix("# ")
        CHIMES = (4, 7, 10)
        # 録音用には句点で行を分けた。台詞は承認稿と照合する。
        def spoken(source):
            return "".join(line.split("へんロボ: ", 1)[1]
                           for line in source.splitlines() if line.startswith("> "))
        assert spoken(approved) == spoken(SCRIPT.read_text())
    elif args.v5:
        WORK = WORK / "v5"
        SCRIPT = DAY / "henrobo-script-v5.md"
    build()
    review()
