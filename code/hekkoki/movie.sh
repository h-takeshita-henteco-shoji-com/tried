#!/bin/sh
set -eu
cd "$(dirname "$0")"
cache="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
./run voice.py
./run scene.py
ffmpeg -loglevel error -y -framerate 12 -i "$cache/renders/%03d.png" -i materials/voice.wav -frames:v 96 -c:v libvpx-vp9 -crf 21 -b:v 0 -pix_fmt yuv420p -c:a libopus -metadata 'comment=HTS Voice Mei, MMDAgent Project Team, Nagoya Institute of Technology (2009-2013), CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ (synthesized, pitch adjusted)' pilot.webm
