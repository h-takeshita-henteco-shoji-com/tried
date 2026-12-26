#!/bin/sh
set -eu
cd "$(dirname "$0")"
cache="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
mkdir -p "$cache"
ffmpeg -loglevel error -y -i pilot.webm -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -movflags +faststart "$cache/へっこき嫁さ・庭あり.mp4"
ffmpeg -loglevel error -y -i pilot.webm -vf "select='eq(n,10)+eq(n,28)+eq(n,54)+eq(n,83)',scale=480:270,tile=2x2:padding=4:color=white" -frames:v 1 preview.jpg
open -a "QuickTime Player" "$cache/へっこき嫁さ・庭あり.mp4"
