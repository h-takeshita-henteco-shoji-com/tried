"""台本(henrobo-script.md)の台詞を、Irodori-TTS v5 Small でへんロボの声にする(#210)。

voice_lines.py(Qwen3-TTS)の代わり。台本の読み取り、読みの表、lines.json の形は voice_lines.py と同じ。
- #210 で Qwen3-TTS と同じ6文を比べ、ユーザーが Irodori のほうがよいと判断した
- 声: voice_lines.py と同じ参考音声(REF)を、そのまま話者の参考にする(14秒。モデルの推奨は30秒以上)
- 精度は bf16(ユーザーの指示)。作者は MPS での bf16 を禁じているので、このスクリプトの中だけで制限を外す
  (irodori_tts.devices._precision_requirement を差し替える。リポジトリは書き換えない)。音の質は聴いて確かめる
- 測った値(6文、16GBのMac): bf16 は音1秒あたり約0.4秒(fp32 は約0.6秒、Qwen3-TTS は約1.2秒)。
  メモリは bf16 でも fp32 と同じで、プロセス全体の最大は約11GB。ほかのアプリを閉じてから回す
- Irodori-TTS は、作った音に聞こえない透かし(合成音声の印)を入れる

- 書き出す wav は 24kHz・モノラル(Irodori の出力は 48kHz)。組み立てのスクリプトが、Qwen3-TTS と同じ形を前提にしているため

準備: README.md の「2. 声を作る」
使い方: python3 code/henrobo/voice_lines_irodori.py <台本.md> <出力フォルダ> [読みの表.tsv]
    どの Python で呼んでも、Irodori-TTS の venv で動き直す。場所は IRODORI_HOME で変えられる(既定は ~/src/Irodori-TTS)
作り直し: 崩れた行の wav を消し、IRODORI_SEED=2 などで seed を変えて回すと、消した行だけ作り直す
"""
import json
import os
import sys
import time

HOME = os.path.expanduser(os.environ.get("IRODORI_HOME", "~/src/Irodori-TTS"))
VENV = f"{HOME}/.venv"
if __name__ == "__main__" and os.path.realpath(sys.prefix) != os.path.realpath(VENV):
    if not os.path.exists(f"{VENV}/bin/python"):
        sys.exit(f"Irodori-TTS がありません: {HOME}\ncode/henrobo/README.md の「2. 声を作る」の準備を先に行ってください")
    os.execv(f"{VENV}/bin/python", [f"{VENV}/bin/python", os.path.abspath(__file__)] + sys.argv[1:])

import torch  # noqa: E402
import torchaudio  # noqa: E402

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), HOME]
from voice_lines import REF, SEED, apply_readings, load_readings, parse  # noqa: E402

import irodori_tts.devices as _devices  # noqa: E402
from irodori_tts.audio_io import save_wav  # noqa: E402
from irodori_tts.checkpoint import download_hf_checkpoint  # noqa: E402
from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey, SamplingRequest  # noqa: E402

SR = 24000  # build_video.py と同じ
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
            audio = r.audio.detach().float().cpu().reshape(-1, r.audio.shape[-1]).mean(0, keepdim=True)
            save_wav(path, torchaudio.functional.resample(audio, r.sample_rate, SR), SR)
            torch.mps.empty_cache()
            print(name, f"{r.audio.shape[-1] / r.sample_rate:.1f}s", f"{time.time() - t0:.0f}s gen", ln["ttsText"], flush=True)
    json.dump(scenes, open(f"{out}/lines.json", "w"), ensure_ascii=False, indent=1)
    print("lines", sum(len(s["lines"]) for s in scenes))


if __name__ == "__main__":
    main()
