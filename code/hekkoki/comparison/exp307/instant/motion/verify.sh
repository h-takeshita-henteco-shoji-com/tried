set -eu
"$P" verify.py
env -u PYTHONPATH G="$T" O="$B" ../../../../run comparison/gnm/five/intersections.py > "$T/checklog"
