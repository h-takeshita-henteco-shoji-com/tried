"""python read_fbx.py 出力先 動作.fbx … : 動作データ(CMU の FBX 変換版)から、コマごとの骨の向きと位置を取り出す(#284)。Blender環境で実行する。

出力: 動作ごとに npz。names(骨の名前)、rest(T字の姿勢での骨の根元の位置 cm)、R(コマ, 骨, 3, 3。T字の姿勢からの回転)、P(コマ, 骨, 3。骨の根元の位置 cm)、tip(同じく先端)、fps
向きは、z が上、-y が正面、x が動く人の左。さよの体と同じ。
"""

import sys
from pathlib import Path

import bpy
import numpy as np

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
for f in sys.argv[2:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(Path(f).resolve()), ignore_leaf_bones=False)
    o = next(x for x in bpy.data.objects if x.type == "ARMATURE")
    s = bpy.context.scene
    a, b = (int(x) for x in o.animation_data.action.frame_range)
    bones = list(o.pose.bones)
    world = np.array(o.matrix_world)
    rest = np.array([world @ np.array(x.bone.matrix_local) for x in bones])
    R, P, tip = [], [], []
    for t in range(a, b + 1):
        s.frame_set(t)
        m = np.array([world @ np.array(x.matrix) for x in bones])
        R.append(m[:, :3, :3] @ np.linalg.inv(rest[:, :3, :3]))
        P.append(m[:, :3, 3])
        tip.append([list(o.matrix_world @ x.tail) for x in bones])
    np.savez(out / (Path(f).stem + ".npz"), names=[x.name for x in bones], rest=rest[:, :3, 3], R=np.array(R), P=np.array(P), tip=np.array(tip), fps=s.render.fps)
    print(Path(f).stem, len(R), "コマ")
