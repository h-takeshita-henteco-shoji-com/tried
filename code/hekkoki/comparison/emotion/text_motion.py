"""python text_motion.py 出力先 文章.json : 文章から、体の動きを作る(#279)。Kimodo(NVIDIA)を使う。CPUで、7秒の動きが約20秒。

文章.json は [{"name", "prompts", "frames"(毎秒30コマ), "multi"(続けてつなぐか), "seeds"}]。同じフォルダに kimodo(git clone)と qwen(文章の読み取り部分)を置く。
"""

import sys,time,os,json
sys.path[:0]=[os.path.join(os.path.dirname(os.path.abspath(__file__)),d) for d in ("kimodo","qwen")]
import torch,numpy as np
from kimodo.model.load_model import load_model
from kimodo_qwen_encoder import QwenKimodoEncoder
out=sys.argv[1]; jobs=json.load(open(sys.argv[2])); os.makedirs(out,exist_ok=True)
t=time.time(); enc=QwenKimodoEncoder.from_pretrained(os.path.join(os.path.dirname(os.path.abspath(__file__)),"qwen"),device="cpu",dtype="float32")
model=load_model("Kimodo-SOMA-RP-v1.2",device="cpu",text_encoder=enc); print("読み込み",round(time.time()-t),"秒",flush=True)
for j in jobs:
    for s in j.get("seeds",[0,1,2]):
        torch.manual_seed(s); np.random.seed(s); t=time.time()
        m=model(prompts=j["prompts"],num_frames=j["frames"],num_denoising_steps=j.get("steps",50),multi_prompt=j.get("multi",False),num_samples=1 if j.get("multi") else None,progress_bar=lambda x,**k:x)
        m={k:(v.detach().cpu().numpy() if torch.is_tensor(v) else v) for k,v in m.items()}
        np.savez(f"{out}/{j['name']}-{s}.npz",**{k:v for k,v in m.items() if isinstance(v,np.ndarray)})
        print(j["name"],s,{k:v.shape for k,v in m.items() if isinstance(v,np.ndarray)} if s==0 else "",round(time.time()-t),"秒",flush=True)
