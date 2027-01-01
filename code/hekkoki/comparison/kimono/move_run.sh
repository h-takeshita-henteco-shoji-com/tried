#!/bin/sh
# sh move_run.sh 動作の名前 [cloth.py の設定=値 …] : 体の動き、着物の計算、測定、確認用の絵までを続けて行う。環境変数 C、K、A、G は README を参照
set -eu
cd "$(dirname "$0")"
n="$1" W="$K/$1"; shift
mkdir -p "$W"
"$C/face/env/bin/python" move.py "$n" "$A/405/L4/T-F/result.json" "$C/gaze/yome-look.npz" "$W" "$A/gnm/metrics.json" 2>&1 | grep "コマ\|cm"
"$C/venv/bin/python" cloth.py "$W/body.npy" "$W" "$W/tied.npz" out=0.010 skin=0.006 length=1.253 slack=0.025 cinch=1 mitten=1 quality=30 collision=12 "$@" > "$W/cloth.log" 2>&1 || { tail -5 "$W/cloth.log"; exit 1; }
rm -f "${W:?}"/tied.*.pc2
"$C/venv/bin/python" move_check.py "$W" "$W/tied.npz" "$W/check.json"
f=$("$C/venv/bin/python" -c "import json,sys;print(','.join(str(x) for x in json.load(open(sys.argv[1]))['scenes'].values()))" "$W/frames.json")
"$C/venv/bin/python" peek.py "$W" "$W/peek.png" "$f" 0,-90,180 "$W/tied.npz" > /dev/null 2>&1
