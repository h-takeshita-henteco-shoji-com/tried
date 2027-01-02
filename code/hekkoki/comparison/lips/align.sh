#!/bin/sh
# sh align.sh 音声のフォルダ 出力先 : MFA で、台詞の音ごとの時刻を求める。出力は 出力先/phones.json。
# B は MFA を入れたフォルダ(mfa-env と mfa-models)。モデルは japanese_mfa v3.0.0(CC BY 4.0)。
set -eu
B=${B:-$HOME/Library/Caches/tried/280}
IN=$1 O=$2
mkdir -p "$O/corpus"
export MFA_ROOT_DIR="$B/mfa-root" PATH="$B/mfa-env/bin:$PATH"
put() { cp "$IN/$1.wav" "$O/corpus/$1.wav"; printf '%s' "$2" > "$O/corpus/$1.lab"; }
if [ -f "$IN/lines.tsv" ]; then  # 「名前<TAB>台詞」の表があれば、それを使う(#281)
  while IFS="$(printf '\t')" read -r name text; do put "$name" "$text"; done < "$IN/lines.tsv"
else
  put sayo-2 'この、一番下の'
  put sayo-4 '実家じゃ、このくらいの柱を一本、折りました'
  put sayo-5 'おっかさん、柱につかまって'
fi
printf "beam: 100\nretry_beam: 400\n" > "$O/config.yaml"
mfa align --config_path "$O/config.yaml" --clean --single_speaker --output_format json "$O/corpus" "$B/mfa-models/japanese_mfa.dict" "$B/mfa-models/acoustic.zip" "$O/aligned"
python - "$O" <<'P'
import json, sys
from pathlib import Path
o = Path(sys.argv[1])
r = {}
for f in sorted((o / "aligned").glob("*.json")):
    d = json.loads(f.read_text())["tiers"]
    r[f.stem] = [[p, a, b] for a, b, p in d["phones"]["entries"] if p not in ("", "sil", "spn")]
    print(f.stem, " ".join(w for *_, w in d["words"]["entries"]))
    print("  ", " ".join(f"{p}{a:.2f}" for p, a, b in r[f.stem]), f"終{r[f.stem][-1][2]:.2f}")
(o / "phones.json").write_text(json.dumps(r, ensure_ascii=False))
P
