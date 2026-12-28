#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
cache="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
mkdir -p "$cache/mpfb"
rev=d0a32e57a7f915cb2f2b95410e2117648c7bbb7e
curl -fsSL --retry 3 "https://codeload.github.com/makehumancommunity/mpfb2/tar.gz/$rev" -o "$cache/mpfb.tar.gz"
tar xzf "$cache/mpfb.tar.gz" --strip-components=1 -C "$cache/mpfb"
./run comparison/mpfb_body.py
