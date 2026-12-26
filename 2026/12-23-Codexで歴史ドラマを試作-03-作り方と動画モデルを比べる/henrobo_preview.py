"""第1場の試写。音声は ~/henrobo-video/268/voice にある先頭6本を使う。
~/.venvs/tried-audio/bin/python henrobo_preview.py
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(DAY.parents[1] / "code/henrobo"))
import build_video as video
from voice_lines import parse, load_readings, apply_readings

ROOT = Path.home() / "henrobo-video/268"
WORK = ROOT / "pilot"
SOURCE = DAY / "rough/audit9/pilot/pair.mp4"


def opening():
    scene = parse(DAY / "henrobo-script.md")[0]
    readings = load_readings(DAY / "tts-readings.tsv")
    assert len(scene['lines']) == 6
    for i, line in enumerate(scene["lines"]):
        name = f"s01_{i:02}.wav"
        line.update(file=name, ttsText=apply_readings(line["text"], readings))
        target = WORK / name
        if not target.exists():
            target.symlink_to(ROOT / "voice" / name)
    (WORK / "lines.json").write_text(json.dumps([scene], ensure_ascii=False))
    return scene


def labels():
    for key in ['both', 'left', 'right']:
        im = Image.new("RGBA", (video.CW, video.CH))
        draw = ImageDraw.Draw(im)
        for x, name, side in [(376, '高利', 'left'), (1180, '清吉', 'right')]:
            active = side == key
            fill = '#ffdc8a' if active else '#192230eb'
            ink = '#182431' if active else '#fff4de'
            draw.rounded_rectangle((x-95,744,x+95,824),radius=18,fill=fill)
            draw.text((x,780),name,anchor='mm',font=video.font(48),fill=ink)
        im.save(WORK / (key + ".png"))


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    video.WORK = str(WORK)
    scene = opening()
    labels()
    # 元の24コマのうち、3番目の台詞が始まる164コマ目から最後まで。
    offset = 164 / 24
    video.run(['-ss', str(offset), '-i', str(SOURCE), '-vn', '-ac', '1',
               '-ar', str(video.SR), '-t', str(12-offset), str(WORK/'original.wav')])
    clips = []
    pos = video.HEAD
    for i, line in enumerate(scene["lines"]):
        if i == 3:
            original = video.load(WORK/'original.wav')
            start = round((pos + 0.4)*video.FPS)/video.FPS
            clips.append((start, original, '', False, True))
            pos = start + len(original)/video.SR + 0.4
        elif i:
            pos += video.GAP_LINE
        wav = video.load(WORK / line["file"])
        clips.append((pos,wav,line['text'],False,False))
        pos += len(wav)/video.SR
    total = pos + video.TAIL
    # 説明中は原画を表示。再生後は、清吉が質問している瞬間を静止して見せる。
    video.run(['-ss', '7.93', '-i', str(SOURCE), '-frames:v', '1', str(WORK/'wrong.png')])
    graph = (f"[0:v]fps=30,scale=1500:858,pad=1500:926:0:0:color=0x1e2430,"
             f"tpad=start_mode=clone:start={round(start*30)}:stop_mode=clone:stop_duration={total}[base];")
    # 再生前はナレーションで指定した人だけ強調し、再生中は両者を同じ色にする。
    spans = [(0,clips[1][0]), (clips[1][0],clips[2][0]), (clips[2][0],start),
             (start,clips[4][0]), (clips[4][0],clips[5][0]), (clips[5][0],total)]
    args = ['-ss',str(offset),'-i',str(SOURCE)]
    args += ['-i', str(SOURCE.with_suffix('.png')), '-i', str(WORK/'wrong.png')]
    graph += (f"[1:v]scale=1500:858[still];[base][still]overlay=enable='lt(t,{start})'[pre];"
              f"[2:v]scale=1500:858[wrong];[pre][wrong]overlay=enable='gte(t,{clips[4][0]})*lt(t,{clips[5][0]})'[marked];")
    prev = 'marked'
    for j,(key,(a,b)) in enumerate(zip(['both','left','right','both','right','both'],spans),3):
        args += ['-i',str(WORK/(key+'.png'))]
        graph += f"[{prev}][{j}:v]overlay=enable='gte(t,{a})*lt(t,{b})'[p{j}];"
        prev = f'p{j}'
    body = str(WORK/'content.mp4')
    video.run(args + ['-filter_complex',graph+f'[{prev}]format=yuv420p[v]', '-map','[v]',
                      '-frames:v',str(round(total*30)), '-c:v','h264_videotoolbox','-b:v','12M',body])
    video.layers(clips,total)
    video.compose(body,total,str(ROOT/'preview-1.mp4'))
    print([(round(t,3),round(len(x)/video.SR,3),s) for t,x,s,_,_ in clips], total)


if __name__ == '__main__':
    main()
