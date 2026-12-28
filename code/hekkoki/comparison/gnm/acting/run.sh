#!/bin/sh
set -eu
: "${G:?Set G to the prepared GNM directory}" "${O:?Set O to a new absolute output directory}"
export D="${D:-$(mktemp -d)}" PYTHONPATH="$G:$PWD/../five"
mkdir -p "$D" "$O" "$G/five"
clang++ -std=c++17 -O3 -dynamiclib ../five/render.cpp -o "$G/five/draw.dylib"
cp prompt.txt "$O/"
"$G/env/bin/python" run.py
env -u PYTHONPATH G="$D" ../../../run comparison/gnm/five/intersections.py
"$G/env/bin/python" gallery.py
if test -f "$O/trial-1.json"; then
    "$G/env/bin/python" compare.py
    "$G/env/bin/python" evaluate.py
fi
