"""python official.py 見本のフォルダ 出力先 : GNM Prediction に付属する仕上げ処理を、初期設定のまま使う。"""

import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import numpy as np
from gnm.prediction.fitter import collection, first_order_fitter, forward, parameters, sample_data_loader
from gnm.prediction.fitter.losses import face_losses
from gnm.prediction.fitter.processors import box, gmr as gmr_p, intrinsics, landmark_weights, landmarks as lm_p, pipeline, pnp_initializer
from gnm.prediction.fitter.scenarios import collection_builder, presets, scenario
from gnm.prediction.models import catalog
from gnm.prediction.predictors import gmr, landmarks
from gnm.prediction.predictors.detectors import iterative_detector
from gnm.shape import gnm_jax, gnm_numpy

from head import HEAD, g

ref, out = Path(sys.argv[1]), Path(sys.argv[2])
kw = dict(version=gnm_numpy.GNMMajorVersion.V4, variant=gnm_numpy.GNMVariant.HEAD)
lm = landmarks.LandmarkModel.from_remote(**kw, preset=catalog.LandmarkModelPreset.VIT_LARGE)
net = gmr.GMRModel.from_remote(**kw, preset=catalog.GMRModelPreset.VIT_LARGE, signature="inference_with_camera_to_image")
gj = gnm_jax.GNM.from_gnm(g)
for key in ("front", "front_side"):
    t = time.time()
    views = key.split("_")
    with tempfile.TemporaryDirectory() as d:
        for v in views:
            shutil.copy(ref / "hair" / (v + ".png"), Path(d) / (v + ".png"))
        one = len(views) == 1
        kind = scenario.Scenario.SINGLE_PERSON_IMAGE if one else scenario.Scenario.SINGLE_PERSON_IMAGES
        s = sample_data_loader.load_sample(str(Path(d) / "front.png") if one else d)
        b = collection_builder.CollectionBuilder.from_scenario(kind, gnm_np=g, image_processor=s.image_processor)
        det = iterative_detector.IterativeDetector(model=lm)
        run = pipeline.ProcessorPipeline(processors=(
            b.processors[0], box.IndependentImageBoxProcessor(detector=det), lm_p.DenseLandmarksProcessor(model=lm, refinement_steps=0),
            *b.processors[1:], landmark_weights.OutOfFrameWeightsProcessor(), intrinsics.IntrinsicsFromImageSizeProcessor(),
            gmr_p.GMRProcessor(model=net, gnm_np=g), pnp_initializer.GNMPnPInitializer(gnm_np=g),
            first_order_fitter.FirstOrderFitter(
                stages=presets.single_image_preset() if one else presets.same_person_preset(),
                forward_fn=lambda parameters, collection: forward.landmark_fitting_forward(gnm_jnp=gj, parameters=parameters, collection=collection),
                losses=face_losses.build_face_loss(gnm_np=g), verbose=False),
        ))
        _, p = run.process(collection.Collection(), parameters.FittingParameters())
    z = np.asarray(getattr(p.gnm.identity, "value", p.gnm.identity), float).reshape(-1, 253)
    print(key, "scenario", s.scenario, "identity", z.shape, "差", np.abs(z - z[0]).max(), flush=True)
    folder = out / f"official-{key}"
    folder.mkdir()
    np.save(folder / "shape.npy", z[0][HEAD])
    info = {"used": views, "seconds": round(time.time() - t, 1), "over_2sd": int((abs(z[0][HEAD]) > 2).sum())}
    (folder / "result.json").write_text(json.dumps(info))
    print(folder.name, info, flush=True)
