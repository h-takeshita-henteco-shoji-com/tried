"""声の説明(instruct)から声を設計し、1回の実行で wav を1本だけ生成する(#280)。参照音声は使わない。

使い方: python design_compare.py 設定.yaml [--seed 番号] [--dry-run]
  例: ~/.venvs/tried-audio/bin/python design_compare.py design_compare.yaml

設定の YAML には、パラメーターを1パターンだけ書く。
- output: 出力先のフォルダ
- name: ファイル名の頭に付ける名前
- model: qwen(Qwen3-TTS VoiceDesign)か voxcpm(VoxCPM2)。同じ名前の項目にある generate と load が使われる
- text: 合成するテキスト
- instruct: 声の説明。複数行は「|-」のブロックで書く。省略すると、説明なしで生成する
- seed: torch.manual_seed に渡す値。--seed を付けると、そちらを使う(run_seeds.sh が使う)
- qwen.generate、voxcpm.generate: 推論に渡す引数(サンプリングのパラメーターなど)
- qwen.load、voxcpm.load: モデルの読み込みに渡す引数
- min_free_memory_percent: 空きメモリがこの値(%)を下回っていたら、生成しない

出力は「name_モデル_seed番号_日時.wav」。同じ名前の .yaml に、使ったパラメーター(選んだモデルの分だけ)を残す。その .yaml を渡すと、同じ設定で生成し直せる。何度実行しても上書きしない。

Python の環境はモデルごとに違う。model に合わせて、プログラムが自分で環境を切り替えて動き直す(ENVIRONMENTS)。
"""

import argparse
import importlib.util
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import yaml


def qwen(config):
    import torch
    from qwen_tts import Qwen3TTSModel

    spec = config["qwen"]
    load = spec["load"]
    model = Qwen3TTSModel.from_pretrained(**{**load, "dtype": getattr(torch, load["dtype"])})
    torch.manual_seed(config["seed"])
    with torch.inference_mode():
        waves, rate = model.generate_voice_design(text=config["text"], instruct=config["instruct"], **spec["generate"])
    return waves[0], rate


def voxcpm(config):
    import torch
    from voxcpm import VoxCPM

    spec = config["voxcpm"]
    model = VoxCPM.from_pretrained(**spec["load"])
    torch.manual_seed(config["seed"])
    text = f"({config['instruct']}){config['text']}" if config["instruct"] else config["text"]
    return model.generate(text=text, **spec["generate"]), model.tts_model.sample_rate


MODELS = {"qwen": qwen, "voxcpm": voxcpm}
# モデル: (必要なパッケージ, そのパッケージがある Python を呼ぶコマンド)
ENVIRONMENTS = {
    "qwen": ("qwen_tts", [str(Path("~/.venvs/tried-audio/bin/python").expanduser())]),
    "voxcpm": ("voxcpm", ["uv", "run", "-q", "--managed-python", "--no-project", "--python", "3.12", "--with", "voxcpm", "--with", "torch==2.14.1", "--with", "torchaudio==2.11.1", "--with", "torchcodec==0.17.0", "--with", "soundfile", "--with", "pyyaml", "python"]),
}
NEEDED = {"output": str, "name": str, "model": str, "text": str, "seed": int, "min_free_memory_percent": int}


class Dumper(yaml.SafeDumper):
    """複数行の文字列を「|-」のブロックで書き出す"""


Dumper.add_representer(str, lambda dumper, text: dumper.represent_scalar("tag:yaml.org,2002:str", text, style="|" if "\n" in text else None))


def dump(config):
    return yaml.dump(config, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=10000)


def load_config(path):
    """設定を読み、model で選んだモデルの generate と load だけを取り出す"""
    try:
        config = yaml.safe_load(Path(path).read_text())
    except yaml.YAMLError as error:
        sys.exit(f"YAML として読めない: {error}")
    if not isinstance(config, dict):
        sys.exit("設定には「項目: 値」を並べて書く")
    config["instruct"] = config.get("instruct") or ""
    for key, kind in {**NEEDED, "instruct": str}.items():
        if key not in config:
            sys.exit(f"設定に {key} がない")
        if not isinstance(config[key], kind):
            sys.exit(f"{key} には {kind.__name__} を1つだけ書く")
    if unknown := config.keys() - NEEDED.keys() - {"instruct"} - MODELS.keys():
        sys.exit(f"設定に知らない項目がある: {', '.join(sorted(unknown))}")
    name = config["model"]
    if name not in MODELS:
        sys.exit(f"model は {' か '.join(MODELS)} にする")
    spec = config.get(name)
    if not isinstance(spec, dict) or spec.keys() != {"generate", "load"}:
        sys.exit(f"{name} の設定に generate と load を書く")
    order = ("output", "name", "model", "text", "instruct", "seed", "min_free_memory_percent")
    return {**{key: config[key] for key in order}, name: spec}


def free_memory():
    text = subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout
    return int(re.search(r"free percentage: (\d+)", text)[1])


def switch_environment(model):
    """今の Python にモデルのパッケージがなければ、ある環境で自分を動かし直す"""
    package, command = ENVIRONMENTS[model]
    if importlib.util.find_spec(package):
        return
    if os.environ.get("DESIGN_COMPARE_SWITCHED"):
        sys.exit(f"{package} が見つからない: {' '.join(command)}")
    os.environ["DESIGN_COMPARE_SWITCHED"] = "1"
    os.execvp(command[0], [*command, os.path.abspath(__file__), *sys.argv[1:]])


def main():
    parser = argparse.ArgumentParser(description="設定の YAML に書いた1パターンで、wav を1本だけ生成する")
    parser.add_argument("config")
    parser.add_argument("--seed", type=int, help="設定の seed の代わりに使う値")
    parser.add_argument("--dry-run", action="store_true", help="モデルを読み込まず、使うパラメーターだけを表示する")
    args = parser.parse_args()

    config = load_config(args.config)
    if args.seed is not None:
        config["seed"] = args.seed
    if not args.dry_run:
        switch_environment(config["model"])
    stem = f"{config['name']}_{config['model']}_seed{config['seed']}_{datetime.now():%Y%m%d-%H%M%S}"
    wav = Path(config["output"]).expanduser() / f"{stem}.wav"
    if args.dry_run:
        print(dump(config))
        print(f"出力: {wav}")
        return
    if (free := free_memory()) < config["min_free_memory_percent"]:
        sys.exit(f"空きメモリが{free}%なので生成しない(下限は{config['min_free_memory_percent']}%)")

    import soundfile as sf

    begin = time.time()
    wave, rate = MODELS[config["model"]](config)
    wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(wav, wave, rate)
    wav.with_suffix(".yaml").write_text(dump(config))
    print(f"{wav}\n{len(wave) / rate:.1f}秒の音声を {time.time() - begin:.0f}秒で生成(モデルの読み込みを含む)")


if __name__ == "__main__":
    main()
