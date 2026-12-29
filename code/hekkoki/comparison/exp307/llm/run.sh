set -eu
cd "$(dirname "$0")/../../.."
e=comparison/exp307
for subject in role scan; do
 for m in $2;do
  d="$L/$1/$subject/03/$m"
  mkdir -p "$d"
  if [ "$m" = I ];then
   PYTHONPATH="$G" "$G/env/bin/python" "$e/llm/body.py" "$subject" "$3" "$d"
  fi
  ./run "$e/llm/build.py" "$d" "$3"
  ./run "$e/views.py" "$d"
 done
done
