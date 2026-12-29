#!/bin/sh
set -eu
dest="$D/gemini-4-neon-high"
mkdir "$dest"
prompt=$(cat prompt.txt)
shasum -a 256 prompt.txt > "$dest/hash"
cd "$(mktemp -d)"
date +%s > "$dest/start"
unset GEMINI_API_KEY GOOGLE_API_KEY
result=0
agy --no-server --sandbox --disable-slash-commands --model gemini-4-neon-high --print-timeout 180s --output-format json -p "$prompt" >"$dest/stdout" 2>"$dest/stderr" || result=$?
date +%s > "$dest/end"
echo "$result" > "$dest/status"
exit "$result"
