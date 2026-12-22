"""Record one no-fault episode per network and render it (video + key-frame strip).
usage: python render.py --weights <dir> [--seed 1] [--env-id 3]"""
import argparse
import json
import os

import imageio
import mujoco
import numpy as np
from PIL import Image, ImageDraw

import sim
from policy import NETS, Policy

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--env-id", type=int, default=3)
    a = ap.parse_args()
    base = mujoco.MjModel.from_xml_path(os.path.join(HERE, "model", "go2w_train.xml"))
    out = os.path.join(HERE, "media")
    os.makedirs(out, exist_ok=True)
    meta = {}
    for net in NETS:
        # same robot (randomisation, command, start yaw) for every network
        e = sim.Env(base, 1, a.env_id, record=True)
        res = sim.rollout([e], Policy(net, os.path.join(a.weights, f"{net}_s{a.seed}.npz")))[0]
        traj = np.array(e.record)
        np.savez_compressed(os.path.join(out, f"traj_{net}.npz"), qpos=traj[::2].astype(np.float32), dt=0.04)
        r = mujoco.Renderer(e.m, 360, 640)
        cam = mujoco.MjvCamera()
        cam.type = mujoco.mjtCamera.mjCAMERA_TRACKING
        cam.trackbodyid = e.base
        cam.distance, cam.azimuth, cam.elevation = 2.2, 130, -18
        d = mujoco.MjData(e.m)
        frames, keys = [], []
        for t in range(0, 500, 2):                      # first 10 s at 25 fps
            d.qpos[:] = traj[t]
            mujoco.mj_forward(e.m, d)
            r.update_scene(d, cam)
            img = Image.fromarray(r.render())
            ImageDraw.Draw(img).text((8, 8), f"{net} seed {a.seed}  t={(t + 1) * 0.02:4.1f}s  "
                                             f"cmd vx={e.sc['cmd'][0]:+.2f} vy={e.sc['cmd'][1]:+.2f}", fill=(255, 255, 255))
            frames.append(np.asarray(img))
            if t % 100 == 40:
                keys.append(img.resize((320, 180)))
        r.close()
        imageio.mimwrite(os.path.join(out, f"healthy_{net}.mp4"), frames, fps=25, quality=5, macro_block_size=8)
        strip = Image.new("RGB", (320 * len(keys), 180))
        for i, k in enumerate(keys):
            strip.paste(k, (320 * i, 0))
        strip.save(os.path.join(out, f"healthy_{net}_frames.png"))
        meta[net] = res
    with open(os.path.join(out, "media.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    print(json.dumps(meta))


if __name__ == "__main__":
    main()
