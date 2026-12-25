"""无字版三联回放：沿用 05_experiments/sim2sim_mujoco_2026-12-22/render_video.py 的模型、相机、标红与取帧，
只去掉烧录文字，每格取渲染帧中央 720x720 缩到 632x632（与成片对比段的画面尺寸相同），文字由 build_v16.py 叠加。
用法：python render_mujoco.py <traj.npz> <pick.json> <go2w_description_base.usd> <网格临时目录> <输出目录>
依赖：mujoco 4.2.0、usd-core、imageio、imageio-ffmpeg、Pillow。"""
import ctypes, os, sys

if os.name == "nt":                                               # Anaconda 自带的 VC 运行库较旧，先载入系统版本
    for n in ("vcruntime140", "vcruntime140_1", "msvcp140"):
        ctypes.WinDLL(os.environ["SystemRoot"] + "/System32/" + n + ".dll")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../05_experiments/sim2sim_mujoco_2026-12-22"))
import json                                                       # noqa: E402
import numpy as np                                                # noqa: E402
import imageio                                                    # noqa: E402
from PIL import Image                                             # noqa: E402
import render_video as R                                          # noqa: E402

_snap, _region = R.snapshot, R.shadow_region
NEED = {min(R.T1 - 1, R.T0 + int(round(j * 50 / 30))) for j in range(360)} | {260, R.T1 - 1}      # 成片 30 帧/秒实际用到的步
CACHE = os.path.join(sys.argv[5], "frames"); os.makedirs(CACHE, exist_ok=True)      # 逐帧落盘：省内存，中断后可续跑
_n = [-1]


def region(*a):
    _n[0] += 1; f = os.path.join(CACHE, "%04d.npy" % _n[0])
    need = R.T0 + _n[0] % (R.T1 - R.T0) in NEED and not os.path.exists(f)
    return _region(*a) if need else None


def snapshot(r, mask):                                            # 只渲染用到的步并立即裁剪缩小；画面不变
    f = os.path.join(CACHE, "%04d.npy" % _n[0])
    if mask is not None:
        np.save(f + ".tmp.npy", np.asarray(Image.fromarray(_snap(r, mask)[:, 280:1000]).resize((632, 632), Image.LANCZOS)))
        os.replace(f + ".tmp.npy", f)
    return np.load(f, mmap_mode="r") if os.path.exists(f) else None


R.shadow_region, R.snapshot = region, snapshot
R.panel = lambda fr, *a: Image.fromarray(np.array(fr))
_w = imageio.get_writer
R.imageio.get_writer = lambda p, **k: _w(p, **dict(k, ffmpeg_params=["-crf", "8", "-pix_fmt", "yuv420p"]))
P = json.load(open(sys.argv[2], encoding="utf-8"))
dead = R.parse_classes(os.path.join(R.HERE, "dev_classes.txt"))[P["class_index"]]
print("标红的连杆:", [R.LEGS[j % 4] + "_" + R.TYPES[j // 4] for j in dead], flush=True)
R.main()
