#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
export CACHE="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
export Q="$CACHE/nov-check" G="$CACHE/gnm-smoke"
project=(../../2026/12-26-*-01-3D人物の作り方を比較する/assets)
export O="$(cd "${project[0]}" && pwd)"
mkdir -p "$Q/398" "$O/398/seven"
"$CACHE/human/bin/python" comparison/exp398/expressions.py "$O" "$CACHE"
PYTHONPATH="$G:comparison/gnm/acting:comparison/gnm/five" "$G/env/bin/python" -c '
from primitives import *
np.save(Path(os.environ["Q"])/"398/Fblink.npy",(pose(e=presets["blink"])-v0)[:,[0,2,1]]*[.001,-.001,.001])'
PYTHONPATH="$G:comparison/gnm/acting:comparison/gnm/five" "$G/env/bin/python" comparison/exp398/refit_gnm.py face
PYTHONPATH="$G:comparison/exp405" "$G/env/bin/python" comparison/exp398/refit_gnm.py body "$O/405/L4/T-F/result.json"
rm -f "$Q/398/F2blink-before.npy"
PYTHONPATH="$G:comparison/exp405" "$G/env/bin/python" comparison/exp398/refit_gnm.py head "$O/face/models/body-with-face.npz" 1.08
./run comparison/exp398/render.py F2 E D F B2 A B1 C "$@"
./run comparison/exp398/render.py A B1 B2 C --refit "$@"
./run comparison/exp398/eyes.py
./run comparison/exp398/check_eyes.py
node comparison/exp398/pack.mjs "$Q/398" "$O"
