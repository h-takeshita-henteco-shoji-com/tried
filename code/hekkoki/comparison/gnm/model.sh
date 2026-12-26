set -eu
export O="$O/model" GNM_MODEL=1
mkdir -p "$O"
cp "$O/../metrics.json" "$O/../GNM-LICENSE.txt" "$O/"
./run comparison/gnm/mannequin.py
./run comparison/gnm/motion.py
node comparison/gnm/gallery.mjs
