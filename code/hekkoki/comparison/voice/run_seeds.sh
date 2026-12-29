#!/bin/bash
# 設定の YAML はそのままに、seed 0〜9 で1本ずつ、合計10本を生成する(#280)。
#   ./run_seeds.sh 設定.yaml            10本を生成する
#   ./run_seeds.sh 設定.yaml --dry-run  生成せず、最初の seed の設定と、10本の出力先を表示する
#   SEEDS="3 7 12" ./run_seeds.sh 設定.yaml  seed を選ぶ
# 1本でも失敗したら(空きメモリが足りないときなど)、そこで止まる。
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
python=~/.venvs/tried-audio/bin/python
[ $# -ge 1 ] || { sed -n '2,6s/^# //p' "$0"; exit 1; }
config=$1; shift
first=1
for seed in ${SEEDS:-0 1 2 3 4 5 6 7 8 9}; do
  if [ "${1:-}" = --dry-run ]; then
    if [ $first = 1 ]; then "$python" "$here/design_compare.py" "$config" --seed "$seed" --dry-run; first=0
    else "$python" "$here/design_compare.py" "$config" --seed "$seed" --dry-run | tail -1; fi
  else
    "$python" "$here/design_compare.py" "$config" --seed "$seed"
  fi
done
