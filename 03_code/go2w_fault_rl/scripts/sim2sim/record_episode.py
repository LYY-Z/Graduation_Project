"""Re-run the chunk of one formal episode with the frozen evaluation code and keep its trajectory (for the videos).
usage (on the machine that produced the formal results): python record_episode.py <weights_dir> <pick.json> <out.npz>
Every one of the 10 episodes of the chunk must reproduce the formal result bit for bit."""
import json
import os
import sys

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import mujoco  # noqa: E402
import numpy as np  # noqa: E402

import sim  # noqa: E402
from policy import Policy  # noqa: E402
from run_eval import XML, parse_classes  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
weights, pick, out = sys.argv[1:4]
with open(pick, encoding="utf-8") as f:
    P = json.load(f)
c, i = P["class_index"], P["robot"]
dead = parse_classes(os.path.join(HERE, "dev_classes.txt"))[c]
m = mujoco.MjModel.from_xml_path(XML)
first = i // 10 * 10
data = {}
for net, seed in P["models"].items():
    envs = [sim.Env(m, 1, c * 100000 + j, dead) for j in range(first, first + 10)]
    target = envs[i - first]
    log = dict(qpos=[], vel=[], alive=[])
    step = target.step

    def recording_step(a, target=target, step=step, log=log):     # rollout itself is unchanged
        step(a)
        v_b = target._base_state()[1]
        log["qpos"].append(target.d.qpos.copy())
        log["vel"].append(v_b[:2].copy())
        log["alive"].append(target.alive)

    target.step = recording_step
    res = sim.rollout(envs, Policy(net, os.path.join(weights, f"{net}_s{seed}.npz")))
    z = np.load(os.path.join(HERE, "results", "formal", f"{net}_s{seed}_dev.npz"))
    for j, r in zip(range(first, first + 10), res):
        row = int(np.nonzero(z["env_id"] == c * 100000 + j)[0][0])
        for k in r:
            assert np.array_equal(np.asarray(r[k]), z[k][row]), (net, j, k, r[k], z[k][row])
    for k, v in log.items():
        data[f"{net}_{k}"] = np.array(v)
    data[f"{net}_cmd"] = target.cmd[:2].copy()
    print(net, "chunk reproduces the formal result; steps", len(log["qpos"]), "success", res[i - first]["success"])
np.savez_compressed(out, **data)
