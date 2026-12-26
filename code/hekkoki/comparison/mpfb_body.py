"""MPFB 2.0.18 で同じ設定を二度試す。"""

import os
import sys
from pathlib import Path

import bpy
import numpy as np

cache = Path(os.environ["CACHE"])
sys.path.insert(0, str(cache / "mpfb/src"))
bpy.utils.extension_path_user = lambda package, **kwargs: str(cache / "mpfb-user")
(cache / "mpfb-user").mkdir(exist_ok=True)

import addon_utils

if addon_utils.enable("mpfb", default_set=True) is None:
    raise RuntimeError("MPFB failed")
from mpfb.entities.objectproperties import HumanObjectProperties
from mpfb.services.humanservice import HumanService
from mpfb.services.targetservice import TargetService


def create(weight):
    human = HumanService.create_human()
    for key, value in {
        "gender": 0.0,
        "age": 0.5,
        "asian": 1.0,
        "caucasian": 0.0,
        "african": 0.0,
        "weight": weight,
        "muscle": 0.5,
        "height": 0.5,
    }.items():
        HumanObjectProperties.set_value(key, value, entity_reference=human)
    TargetService.reapply_macro_details(human)
    bpy.context.view_layer.update()
    mesh = human.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v = np.array([tuple(x.co) for x in mesh.vertices])
    print("bounds", v.shape, v.min(0), v.max(0), v[0])
    return v


a = create(0.85)
b = create(0.85)
np.testing.assert_array_equal(a, b)
np.save(cache / "body.npy", a)
np.save(cache / "light.npy", create(0.5))
addon_utils.disable("mpfb",default_set=True)
light = np.load(cache / "light.npy")
movement = np.linalg.norm(a - light, axis=1) * 1000
print(
    "changed",
    np.count_nonzero(movement > 0.01),
    "max mm",
    movement.max(),
    "head mm",
    movement[light[:, 2] > 1.32].max(),
)
