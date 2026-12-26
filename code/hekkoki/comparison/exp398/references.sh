#!/bin/bash
# Run from assets/398/references/fit, using the full-HD video as the first argument.
set -eu
frame(){
 ffmpeg -loglevel error -y -ss "$2" -i "$1" -an -frames:v 1 -vf "crop=$4" -q:v 1 "$3.jpg"
}
frame "$1" 120.67 front 840:840:918:0
frame "$1" 120.33 blink 840:840:940:0
frame "$1" 90.90 oblique 814:814:490:0
frame "$1" 146.65 side 780:780:466:0
frame "$1" 43.50 body 960:1080:330:0
frame "$1" 44.50 rest 960:1080:330:0
frame "$1" 51.00 profile 600:600:490:0
