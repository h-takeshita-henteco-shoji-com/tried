"""python to_bones.py 出力先 動き.npz … : Kimodo の動き(text_motion.py の出力)を、mocap/track.py が読む形にする(#279)。Kimodo の環境で実行する。

track.py は CMU の骨の名前で読むので、対応する骨の名前に直す。単位は cm、向きは z が上、-y が正面。毎秒30コマのまま。
"""

import os
import sys
from pathlib import Path

import numpy as np

KIMODO = Path(os.environ["KIMODO"])  # git clone した kimodo の場所
sys.path.insert(0, str(KIMODO))
import torch
from kimodo.skeleton.definitions import SOMASkeleton77

BONES = {"hip": "Hips", "abdomen": "Spine1", "chest": "Chest", "neck": "Neck1", "head": "Head"}
for c, side in (("r", "Right"), ("l", "Left")):
    BONES |= {c + "Collar": side + "Shoulder", c + "Shldr": side + "Arm", c + "ForeArm": side + "ForeArm", c + "Hand": side + "Hand", c + "Thigh": side + "Leg", c + "Shin": side + "Shin", c + "Foot": side + "Foot"}
names = [a for a, _ in SOMASkeleton77.bone_order_names_with_parents]
pick = [names.index(k) for k in BONES.values()]
rest = torch.load(KIMODO / "kimodo/assets/skeletons/somaskel77/joints.p").squeeze().numpy()[pick]
Z = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])  # 上が y、正面が z → 上が z、正面が -y
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
for f in sys.argv[2:]:
    d = np.load(f)
    P, R = d["posed_joints"].reshape(-1, 77, 3)[:, pick], d["global_rot_mats"].reshape(-1, 77, 3, 3)[:, pick]
    np.savez(out / Path(f).name, names=list(BONES), rest=rest @ Z.T * 100, R=Z @ R @ Z.T, P=P @ Z.T * 100, fps=30)
    far = lambda k: np.linalg.norm(P[:, list(BONES).index(k)] - P[:, list(BONES).index("head")], axis=1)
    print(Path(f).stem, len(P), "コマ。右手と頭の距離cm", (far("rHand")[::10] * 100).round().astype(int).tolist(), "左手", (far("lHand")[::10] * 100).round().astype(int).tolist())
