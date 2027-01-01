#!/bin/sh
# sh move_movie.sh 動作のフォルダ 着物.npz 出力.mp4 : 正面、斜め、横、後ろの4方向を描き、2段2列の映像にする。C はキャッシュ。SIDE=90 で、横を右から見る向きにする
set -eu
SIDE="${SIDE:--90}"
here="$(cd "$(dirname "$0")" && pwd)"
W="$1" O="$1/out"
rm -rf "$O"
for yaw in 0 -35 $SIDE 180; do
  KNOT=1 GPU=1 "$C/venv/bin/python" "$here/draw.py" "$C/talk/yome-act.blend" "$W/body.npy" "$W" "$2" collar "$O" move "$yaw" > "$W/draw.log" 2>&1 || { tail -5 "$W/draw.log"; exit 1; }
done
ffmpeg -v error -y -r 24 -i "$O/v0-%03d.png" -r 24 -i "$O/v-35-%03d.png" -r 24 -i "$O/v$SIDE-%03d.png" -r 24 -i "$O/v180-%03d.png" \
  -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[a][b]vstack" -c:v libx264 -crf 18 -pix_fmt yuv420p "$3"
