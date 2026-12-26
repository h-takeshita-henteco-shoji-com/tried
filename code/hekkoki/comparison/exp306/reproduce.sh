#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
export CACHE="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
exp="$CACHE/exp306"
mkdir -p "$exp" "$CACHE/mpfb-user"
set -- ../../2026/12-26-*-01-3D人物の作り方を比較する
test "$#" -eq 1 && test -f "$1/log.md"
out="$1/assets/306"
test -x "$CACHE/human/bin/python" || {
    uv venv --python 3.12 "$CACHE/human"
    uv pip install --python "$CACHE/human/bin/python" mhr==1.2.2 torch==2.16.0 numpy==2.5.5
}
test -f "$CACHE/assets/lod1.npz" || "$CACHE/human/bin/mhr-download-assets" --lod 1 --dest "$CACHE"
(cd "$CACHE" && shasum -a 256 -c - <<'HASH'
58edb549bda280c0f42a991b5d7f623cf5193c95afc524b252bf0c546de276b7  assets/rig.npz
c49cbd7cb05938c9c650b8f52a267769b23eb3a901c4eba272a66336eedebef4  assets/lod1.npz
HASH
)
shasum -a 256 -c sources.sha256
for run in 1 2; do ./run comparison/exp306/build.py "$run"; done
for name in fit lips; do "$CACHE/human/bin/python" "comparison/exp306/$name.py"; done
for scene in make original marks Speak Reach retry plate turn; do
    echo "Rendering $scene"
    ./run comparison/exp306/studio.py "$scene" > "$exp/$scene.log" 2>&1 || { tail "$exp/$scene.log"; exit 1; }
done
ffmpeg -loglevel error -y -framerate 24 -i "$exp/turn/%03d.png" -frames:v 144 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$out/turn.mp4"
cp "$CACHE/assets/LICENSE.txt" "$out/source/MHR-LICENSE.txt"
cp "$exp/human.yome.json" "$out/source/"
cp "$exp/Speak.blend" "$exp/Reach.blend" "$out/source/"
./run comparison/exp306/check.py
