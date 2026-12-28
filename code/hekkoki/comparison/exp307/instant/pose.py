"""Replay fitted parameters using InstantHMR's packaged body graph, no new photo."""

import ctypes, json, sys, subprocess, base64
from pathlib import Path
import numpy as np
import onnxruntime as ort
from scipy.spatial.transform import Rotation

work, out = map(Path, sys.argv[1:])
session = ort.InferenceSession(
    str(work / "mhr-body.onnx"), providers=["CPUExecutionProvider"]
)
draw = ctypes.CDLL(str(work / "draw.dylib")).draw
draw.argtypes = [ctypes.c_int] * 4 + [ctypes.c_void_p] * 4
draw.restype = None
size = 800


def render(v, center, height, angle):
    coords = Rotation.from_euler("y", angle, degrees=True).apply(v - center)
    pts = np.ascontiguousarray(
        coords * [1, 1, -1] * size / height + [size / 2, size / 2, 0], dtype="f"
    )
    pix = np.empty((size, size, 3), np.uint8)
    draw(
        size,
        size,
        len(pts),
        len(faces),
        pts.ctypes.data,
        faces.ctypes.data,
        colors.ctypes.data,
        pix.ctypes.data,
    )
    return pix.tobytes()


clips = [
    ("首を前に傾ける", [26, 29], [0.35, 0.25], [0, -1.5, -0.09], 0.51, 62),
    ("右肘を曲げる", [36], [1.60], [-0.20, -1.24, -0.15], 0.98, 22),
    ("右膝を曲げる", [53], [1.60], [0, -0.49, 0.05], 1.19, 65),
    (
        "右手の4本の指を曲げる",
        list(range(79, 91)),
        [1, 1.2, 0.6] * 4,
        [-0.451, -1, -0.15],
        0.255,
        35,
    ),
]
report = {}
for k in ["scan", "role"]:
    d = np.load(out / k / "03/E/prediction.npz")
    faces = np.ascontiguousarray(d["faces"], dtype="i")
    colors = np.tile(np.array([44, 143, 179], "f"), (len(faces), 1))
    base = d["mhr_params"]
    shape = d["shape_params"][None]
    result = []
    for n, (name, indices, values, c, h, yaw) in enumerate(clips):
        clip = work / f"act-{n}.mp4"
        if k == "role":
            proc = subprocess.Popen(
                [
                    "ffmpeg",
                    "-y",
                    "-loglevel",
                    "error",
                    "-f",
                    "rawvideo",
                    "-pix_fmt",
                    "rgb24",
                    "-s",
                    "800x800",
                    "-r",
                    "24",
                    "-i",
                    "-",
                    "-vf",
                    "scale=400:400:flags=lanczos",
                    "-pix_fmt",
                    "yuv420p",
                    "-c:v",
                    "libx264",
                    "-crf",
                    "16",
                    str(clip),
                ],
                stdin=subprocess.PIPE,
            )
        distances = []
        for i in range(49):
            t = (1 - np.cos(2 * np.pi * i / 48)) / 2
            p = base.copy()
            p[indices] = (1 - t) * base[indices] + t * np.array(values)
            j, v = session.run(
                ["joints_3d", "vertices"], dict(mhr_params=p[None], shape_params=shape)
            )
            assert np.isfinite(v).all()
            delta = np.linalg.norm(v[0] - d["vertices_local"], axis=1) * 1000
            distances.append(float(delta.max()))
            if i in [0, 48]:
                assert distances[-1] < 0.01
            if k == "role":
                proc.stdin.write(render(v[0], c, h, yaw))
        if k == "role":
            proc.stdin.close()
            assert proc.wait() == 0
        result.append(
            dict(
                name=name,
                indices=indices,
                target=values,
                max_displacement_mm=round(max(distances), 3),
                return_error_mm=distances[-1],
            )
        )
    report[k] = result
(out / "pose.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
html = """<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>推定した人体を動かす</title>
<style>body{max-width:920px;margin:2vh auto;background:#f6f5ef;color:#18353a;font:16px/1.5 system-ui;padding:0 14px}small{color:#176257;letter-spacing:.08em}h1{font-size:clamp(20px,3.5vw,29px);margin:4px 0}p{margin:6px 0 12px}main{display:grid;grid-template-columns:1fr 1fr;gap:12px}video{width:100%;display:block;max-height:33vh;background:#edf4f5}figure{margin:0;min-width:0}figcaption{background:#1b4446;color:white;padding:5px 10px;font-size:15px}button{font:inherit;background:#15665c;color:white;border:none;border-radius:6px;padding:7px 13px;margin-right:8px}footer{font-size:13px;margin:12px 0}nav{display:flex;align-items:center;margin-bottom:10px}input{flex:1;min-width:30px}</style>
<small>INSTANTHMR　 /　 関節の操作</small><h1>正面画から作った嫁の人体を動かす</h1><p>体形は固定し、指定した関節を曲げて元の姿勢に戻します。4つの動画は別々の試行です。</p>
<nav><button id="play">一時停止</button><button id="peak">曲げた姿勢</button><input aria-label="再生位置" id="time" type="range" min="0" max="2" step="0.01" value="0"></nav><main>"""
for i, (title, *_) in enumerate(clips):
    src = base64.b64encode((work / f"act-{i}.mp4").read_bytes()).decode()
    html += f'<figure><figcaption>{title}</figcaption><video muted autoplay playsinline loop src="data:video/mp4;base64,{src}"></video></figure>'
html += """</main><footer>InstantHMR medium-commercial / Meta MHR・SAM 3D Body由来のデータを使用。動きを確認するための模型です。重心や接地の補正はしていません。</footer>
<script>const vs=[...document.querySelectorAll('video')],btn=document.querySelector('#play'),slider=document.querySelector('#time');
function seek(t){vs.forEach(v=>{v.pause();v.currentTime=t});slider.value=t;btn.textContent='再生'}
btn.onclick=()=>{if(vs[0].paused){vs.forEach(v=>v.play());btn.textContent='一時停止'}else seek(vs[0].currentTime)};
document.querySelector('#peak').onclick=()=>seek(1);slider.oninput=()=>seek(+slider.value);
vs[0].ontimeupdate=()=>{if(!vs[0].paused)slider.value=vs[0].currentTime};</script></html>"""
(out / "pose.html").write_text(html)
