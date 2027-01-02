#!/bin/sh
# きぬの頭を、さよと同じ手順で作る(#277)。使い方: sh kinu/build.sh [段階...](省くと、素材づくりの7つ)
# 見本は K/face/yome/hair/{front,oblique,side}.png、人物ごとの値は K/face/yome/hair.json に置く。
# フォルダの名前(yome、F2parts など)は、さよのプログラムの決まりに合わせている。
set -eu
cd "$(dirname "$0")/.."
C="$HOME/Library/Caches/tried/275-ai-21"   # さよの素材と環境
K="${K:-$HOME/Library/Caches/tried/277}"    # きぬの出力
CODE="${CODE:-F2kinu}" WHO="${WHO:-kinu}"   # 別の人物では、K、CODE、WHO を渡す(茂作は WHO=mosaku)
X="$K/age/final" here="$PWD"
export GNM_CACHE_DIR="$C/face/models" PYTHONDONTWRITEBYTECODE=1 G="$C/gnm-smoke" Q="$C/nov-check" CODE
gnm() { PYTHONPATH="kinu:face:face/family:hair:skin:exp405:exp398" "$C/face/env/bin/python" "$@" 2>&1 | grep -v "INFO\|WARNING\|absl"; }
S="$K/skin/gnm" R="$K/face/yome"
mkdir -p "$S" "$K/hair"
for step in ${*:-read paint body hair skin surface detail}; do
  echo "== $step"
  case $step in
    read) gnm face/detect.py "$R" ;;
    paint) gnm face/paint.py "$R" "$K/face/paint" 3 0.8 ;;
    body)
      gnm face/attach.py "$K/face/paint/shape.npy" -0.11316 "$C/face/F2.npz" "$K/face/$CODE-raw.npz" "$K/face/paint/extra.npz"
      gnm exp398/refit_gnm.py head "$K/face/$CODE-raw.npz" "${BLINK:-1.08}" "$CODE" ;;
    hair)
      gnm hair/design.py "$R" "$K/face/paint" "$K/hair/design.npz" check
      gnm hair/scalp.py "$K/hair/design.npz" "$K/face/paint/skin.png" "$K/hair/skin.png"
      cp "$K/face/paint/extra.npz" "$K/hair/extra.npz"; cp "$K/hair/design.npz" "$S/design.npz"
      SEED="${SEED:-4}" gnm hair/strands.py "$S/design.npz" "$R" "$S/shape" ;;
    skin)
      [ -f "$K/ref/angles-older-v1.png" ] && gnm kinu/blend.py "$R" "$K/ref/angles-older-v1.png"
      gnm skin/lashes.py "$K/face/paint" "$S/lashes.npz"
      AGE="${AGE-1}" EYES=1 gnm skin/textures.py gnm "$R" "$K/face/paint" "$S/design.npz" "$S/tex2"
      AGE="${AGE-1}" EYES=1 FINISH=1 FOLD=1 gnm skin/textures.py gnm "$R" "$K/face/paint" "$S/design.npz" "$S/tex3" ;;
    surface)
      gnm skin/surface.py "$R" "$K/face/paint" "$S/tex2" "$K/surface/maps"
      cp "$C/surface/maps/light.npy" "$K/surface/maps/light.npy" ;;  # 2人を同じ光で見比べるため、さよの光を使う
    detail) gnm skin/detail.py "$R" "$K/face/paint" "$S" "$K/surface/maps" "$K/detail/maps" ;;
    # ここから下は、しわを足した素材(kinu/age.py の出力。X)を使い、動かせる原本を作る
    master)
      gnm kinu/swap.py $WHO $WHO "$K/swap/$WHO-old"
      gnm kinu/age.py "$K/swap/$WHO-old" "$X" 0.12
      grep -q '"shaved"' "$R/hair.json" && gnm kinu/stubble.py "$X" "$R/hair.json"
      GAIN="${GAIN:-1.008,0.761,0.465}" "$here/../run" "$here/skin/save_master.py" gnm "$K/master/$WHO-gnm.blend" "$X/skin/gnm" "$X/hair/skin.png" "$X/surface/maps" "$X/detail/maps" 2>&1 | grep "MASTER\|Error" ;;
    act)
      gnm kimono/neck.py "$C/face/F2.npz" "$Q/398/$CODE.npz" "$C/shoulder/shape.npz" "$K/face/$WHO-neck.npz"
      EYES_AT=0.0266,-0.0882,1.4190,-0.0265,-0.0883,1.4188 "$here/../run" "$here/gaze/look.py" "$K/master/$WHO-gnm.blend" "$K/face/$WHO-neck.npz" "$C/shoulder/shape.npz" "$C/gaze/eyes.npz" "$K/master/$WHO-look.blend" 2>&1 | grep "LOOK\|Error"
      gnm talk/express.py "$K/master/$WHO-look.npz" "$K/master/express.npz" "$C/talk/express.npz"
      "$here/../run" "$here/talk/act.py" "$K/master/$WHO-look.blend" "$K/master/express.npz" "$K/master/$WHO-act.blend" 0.25 2>&1 | grep "ACT\|Error" ;;
  esac
done
