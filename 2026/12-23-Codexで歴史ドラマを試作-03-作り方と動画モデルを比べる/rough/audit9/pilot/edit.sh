#!/bin/sh
set -eu
# 24コマ毎秒。元の構図を切らず、上下または左右の余白で合わせる。
ffmpeg -y -v error -i pair.mp4 -i current.mp4 -i dialogue.wav -filter_complex "[0:v]setsar=1[wide];[1:v]scale=1344:756,pad=1344:768:0:6,setsar=1[solo];[wide][solo]overlay=enable='between(n,164,212)'[out]" -map '[out]' -map 2:a -c:v libx264 -crf 15 -pix_fmt yuv420p -c:a aac -b:a 192k -t 12 -movflags +faststart mixed.mp4
