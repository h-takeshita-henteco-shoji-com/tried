#!/bin/bash
set -e
ffmpeg -v error -y -i story.mp4 -i scene02take1.mp4 -i ja.srt -filter_complex "[1:v]crop=1344:756,scale=1280:720,setsar=1,fps=24,tpad=start_mode=clone:start_duration=0.5,setpts=PTS-STARTPTS+45/TB[duo];[0:v][duo]overlay=eof_action=pass:repeatlast=0:enable='gte(t,45)*lt(t,57.5)'[out]" -map '[out]' -map 0:a -map 2:s -map_chapters 0 -c:v libx264 -threads 6 -preset veryfast -crf 16 -g 144 -pix_fmt yuv420p -c:a copy -c:s mov_text -metadata:s:s:0 language=jpn -disposition:s:0 default -movflags +faststart preview.mp4
# 音声と映像を再圧縮せず、章を元の10場にそろえる。
ffmpeg -v fatal -y -i preview.mp4 -i story.mp4 -map 0:v -map 0:a -map 0:s -map_chapters 1 -c copy -movflags +faststart preview-final.mp4
mv preview-final.mp4 preview.mp4
