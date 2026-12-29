#!/bin/sh
set -eu
cd "$(dirname "$0")"
cache="$HOME/Library/Caches/tried/275-$(basename "$(cd ../..;pwd)")"
mkdir -p materials "$cache"
test -x "$cache/venv"/bin/python || uv venv --python 3.11 "$cache/venv"
uv pip install --python "$cache/venv"/bin/python bpy==4.5.18 numpy==1.26.4 pillow==13.0.0 pyopenjtalk-plus==0.4.1.post11
url=https://raw.githubusercontent.com/makehumancommunity/makehuman/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data
fetch() {
  curl --retry 3 -fsSL "$url/$1" -o "materials/$2.part"
  grep -q 'released as CC0' "materials/$2.part"
  mv "materials/$2.part" "materials/$2"
}
fetch 3dobjs/base.obj base.obj
for age in young old; do fetch targets/macrodetails/asian-female-$age.target $age.target; done
for part in eye-left-closure eye-right-closure mouth-open mouth-corner-puller; do
  fetch targets/expression/units/asian/$part.target $part.target
done
shasum -a 256 -c sources.sha256
