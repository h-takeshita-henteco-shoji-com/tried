"""台本(henrobo-script.md)の台詞を、Irodori-TTS v5 Small でへんロボの声にする(#210)。

voice_lines.py(Qwen3-TTS)の代わり。台本の読み取り、読みの表、lines.json の形は voice_lines.py と同じ。
- #210 で Qwen3-TTS と同じ6文を比べ、ユーザーが Irodori のほうがよいと判断した
- 声: voice_lines.py と同じ参考音声(REF)を、そのまま話者の参考にする(14秒。モデルの推奨は30秒以上)
- 精度は bf16(ユーザーの指示)。作者は MPS での bf16 を禁じているので、このスクリプトの中だけで制限を外す
  (irodori_tts.devices._precision_requirement を差し替える。リポジトリは書き換えない)。音の質は聴いて確かめる
- 測った値(6文、16GBのMac): bf16 は音1秒あたり約0.4秒(fp32 は約0.6秒、Qwen3-TTS は約1.2秒)。
  メモリは bf16 でも fp32 と同じで、プロセス全体の最大は約11GB。ほかのアプリを閉じてから回す
- Irodori-TTS は、作った音に聞こえない透かし(合成音声の印)を入れる

準備: git clone https://github.com/Aratako/Irodori-TTS ~/src/Irodori-TTS && cd ~/src/Irodori-TTS && uv sync --extra cpu
作り直し: 崩れた行の wav を消し、IRODORI_SEED=2 などで seed を変えて回すと、消した行だけ作り直す
使い方: cd ~/src/Irodori-TTS && PYTHONPATH=$PWD .venv/bin/python <このファイル> <台本.md> <出力フォルダ> [読みの表.tsv]
"""
import json
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from voice_lines import REF, SEED, apply_readings, load_readings, parse  # noqa: E402

import irodori_tts.devices as _devices  # noqa: E402
from irodori_tts.audio_io import save_wav  # noqa: E402
from irodori_tts.checkpoint import download_hf_checkpoint  # noqa: E402
from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey, SamplingRequest  # noqa: E402

CHECKPOINT = "Aratako/Irodori-TTS-v5-Small"
DURATION_SCALE = float(os.environ.get("IRODORI_DURATION", "0.8"))  # 1より小さいと速く話す。#210 でユーザーが0.8に決めた
_devices._precision_requirement = lambda mode, device: None  # MPS で bf16 を使うため


def main():
    script, out = sys.argv[1], sys.argv[2]
    readings = load_readings(sys.argv[3] if len(sys.argv) > 3 else None)
    os.makedirs(out, exist_ok=True)
    scenes = parse(script)
    rt = InferenceRuntime.from_key(RuntimeKey(checkpoint=download_hf_checkpoint(CHECKPOINT),
                                              model_device="mps", codec_device="mps",
                                              model_precision="bf16"))
    for sc in scenes:
        for i, ln in enumerate(sc["lines"]):
            name = f"s{sc['no']:02d}_{i:02d}.wav"
            path = f"{out}/{name}"
            ln["file"] = name
            ln["ttsText"] = apply_readings(ln["text"], readings)
            if os.path.exists(path):
                continue
            t0 = time.time()
            r = rt.synthesize(SamplingRequest(text=ln["ttsText"], ref_wav=REF[0], seed=int(os.environ.get("IRODORI_SEED", SEED)),
                                              duration_scale=DURATION_SCALE))
            save_wav(path, r.audio, r.sample_rate)
            torch.mps.empty_cache()
            print(name, f"{r.audio.shape[-1] / r.sample_rate:.1f}s", f"{time.time() - t0:.0f}s gen", ln["ttsText"], flush=True)
    json.dump(scenes, open(f"{out}/lines.json", "w"), ensure_ascii=False, indent=1)
    print("lines", sum(len(s["lines"]) for s in scenes))


if __name__ == "__main__":
    main()
