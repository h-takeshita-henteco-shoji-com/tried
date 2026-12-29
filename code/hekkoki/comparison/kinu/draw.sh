#!/bin/sh
# sh kinu/draw.sh 素材のフォルダ 体の名前 倍率 出力先 見る向き... : 仕上げの段階F4で描く
set -eu
X="$1" CODE="$2" GAIN="$3" O="$4"; shift 4
export CODE GAIN PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.."
mkdir -p "$O"
../run comparison/skin/draw_detail.py "$X/skin/gnm" "$X/hair/skin.png" "$X/surface/maps" "$X/detail/maps" "$O" F4 "$@" > "$O/log.txt" 2>&1 || { tail -8 "$O/log.txt"; exit 1; }
grep "^TIME {'F4" "$O/log.txt"
