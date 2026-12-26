"""Create the native MPFB source and numerical comparison bodies."""

import os, sys
from pathlib import Path
import bpy, addon_utils
import numpy as np

cache = Path(os.environ["CACHE"])
root = cache / "exp306"
root.mkdir(exist_ok=True)
sys.path.insert(0, str(cache / "mpfb/src"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.utils.extension_path_user = lambda package, **kwargs: str(cache / "mpfb-user")
if addon_utils.enable("mpfb", default_set=True) is None:
    raise RuntimeError("MPFB")
from mpfb.entities.objectproperties import HumanObjectProperties
from mpfb.services.humanservice import HumanService
from mpfb.services.targetservice import TargetService

values = dict(
    gender=0.0,
    age=0.5,
    asian=1.0,
    caucasian=0.0,
    african=0.0,
    weight=0.85,
    muscle=0.5,
    height=0.5,
)
human = HumanService.create_human()
for k, x in values.items():
    HumanObjectProperties.set_value(k, x, entity_reference=human)
TargetService.reapply_macro_details(human)
bpy.context.view_layer.update()
mesh = human.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
v = np.array([tuple(x.co) for x in mesh.vertices])
assert len(v) == 13380
np.save(root / ("B" + sys.argv[-1] + ".npy"), v)
if sys.argv[-1] == "1":
    HumanService.add_builtin_rig(human, "default")
    HumanService.serialize_to_json_file(human, str(root / "human.yome.json"))
    bpy.ops.wm.save_as_mainfile(filepath=str(root / "native.blend"), compress=True)
else:
    np.testing.assert_array_equal(v, np.load(root / "B1.npy"))
addon_utils.disable("mpfb", default_set=True)
# macOS bpy 4.5.18 crashes in __cxa_finalize_ranges after MPFB unload.
# This process has only one job. Leave final memory reclamation to the OS.
np.testing.assert_array_equal(v, np.load(root / ("B" + sys.argv[-1] + ".npy")))
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)
