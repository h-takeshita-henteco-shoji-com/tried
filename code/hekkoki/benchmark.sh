#!/bin/sh
set -eu
cd "$(dirname "$0")"
cache="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
echo 'width,samples,render_seconds,peak_rss_bytes' > benchmark.csv
for width in 640 1280 1920; do
  for samples in 4 16; do
    /usr/bin/time -l ./run scene.py 28 --width "$width" --samples "$samples" > "$cache/bench.log" 2>&1
    awk -v w="$width" -v s="$samples" '/^Time: /{split($2,t,":");sec=t[1]*60+t[2]} /maximum resident set size/{print w","s","sec","$1}' "$cache/bench.log" >> benchmark.csv
  done
done
