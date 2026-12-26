set -eu
export PYTHONPATH="$G"
mkdir -p "$G/five" "$O"
clang++ -std=c++17 -O3 -dynamiclib render.cpp -o "$G/five/draw.dylib"
"$G/env/bin/python" tests.py "$@"
env -u PYTHONPATH ../../../run comparison/gnm/five/intersections.py
"$G/env/bin/python" tests.py inspect
node gallery.mjs
