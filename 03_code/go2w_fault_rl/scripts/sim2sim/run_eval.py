"""Parallel evaluation in MuJoCo, resumable.

  python run_eval.py --weights <dir> --net lsc --seed 1 --n 4000 --out results/x                    # no fault
  python run_eval.py ... --classes dev_classes.txt --n 100 --n-k1 500 --out ...                     # one fault set per line
  python run_eval.py ... --classes dev_classes.txt --only-k 2,3 --n 50 --friction dynamic --out ... # sensitivity arm

The class list is for the formal evaluation, which is run only after the plan (SIM2SIM_PLAN.md) has passed review.
Robot i of class c (c = line number of the class file) uses the scenario (scenario_seed, c * 100000 + i): the same for
every network. Results are written in blocks to <out>.shards/; rerunning the same command resumes. <out>.json is written
last and is never overwritten. Nothing about success is printed.
"""
import argparse
import hashlib
import json
import os
import sys
import time
from multiprocessing import Pool

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import mujoco  # noqa: E402
import numpy as np  # noqa: E402

from policy import Policy  # noqa: E402
from sim import DEFAULT_OPTS, Env, rollout  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
XML = os.path.join(HERE, "model", "go2w_train.xml")
BLOCK = 100          # robots per shard
_G = {}


def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def _init(net, weights, opts, scen_seed):
    _G["m"] = mujoco.MjModel.from_xml_path(XML)
    _G["p"] = Policy(net, weights)
    _G["o"] = opts
    _G["s"] = scen_seed


def _job(task):
    key, i, chunk = task
    envs = [Env(_G["m"], _G["s"], eid, dead, _G["o"]) for eid, dead in chunk]
    res = rollout(envs, _G["p"])
    for (eid, _), r in zip(chunk, res):
        r["env_id"] = eid
    return key, i, res


def parse_classes(path):
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.split("#")[0].strip()
        if line:
            out.append(tuple(int(x) for x in line.split("+")) if line != "none" else ())
    return out


def summarise(res):
    mean = lambda k, sel: float(np.mean([r[k] for r in sel])) if sel else float("nan")
    st = [r for r in res if r["upright_nocontact"]]
    mv = [r for r in st if r["cmd"] >= 0.2]
    return dict(n=len(res), success=mean("success", res), alive_end=mean("alive_end", res),
                upright_nocontact=mean("upright_nocontact", res),
                along_ratio=float(np.mean([r["along"] / r["cmd"] for r in mv])) if mv else float("nan"),
                verr_xy=mean("verr", st), cmd_mean=mean("cmd", res),
                yawrate_abs=float(np.mean([abs(r["wz"]) for r in st])) if st else float("nan"),
                diverged=int(sum(r["diverged"] for r in res)),
                warnings=[int(x) for x in np.sum([r["warnings"] for r in res], axis=0)])


def atomic(path, write, binary):
    tmp = path + ".tmp"
    with open(tmp, "wb" if binary else "w", **({} if binary else dict(encoding="utf-8"))) as f:
        write(f)
    os.replace(tmp, path)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--weights", required=True)
    ap.add_argument("--net", required=True, choices=("phc", "msym", "lsc"))
    ap.add_argument("--seed", type=int, default=1, help="training seed of the checkpoint")
    ap.add_argument("--scenario-seed", type=int, default=1)
    ap.add_argument("--n", type=int, default=1000, help="robots per class")
    ap.add_argument("--n-k1", type=int, help="robots per single-motor class (default: --n)")
    ap.add_argument("--classes", help="file with one fault set per line; omitted = no fault")
    ap.add_argument("--only-k", help="comma list: keep only classes with that many dead motors (line numbers unchanged)")
    ap.add_argument("--checkpoint", default="", help="name / md5 of the source checkpoint, recorded in the output")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 4) - 8))
    ap.add_argument("--chunk", type=int, default=10, help="robots per policy batch; 10 in every formal run")
    ap.add_argument("--friction", default=DEFAULT_OPTS["friction"], choices=("static", "dynamic"))
    ap.add_argument("--impratio", type=float, default=DEFAULT_OPTS["impratio"])
    ap.add_argument("--no-noise", action="store_true")
    ap.add_argument("--no-dr", action="store_true")
    ap.add_argument("--no-vlimit", action="store_true")
    a = ap.parse_args(argv)
    if os.path.exists(a.out + ".json"):
        sys.exit(f"refusing to overwrite {os.path.basename(a.out)}.json")
    opts = dict(friction=a.friction, impratio=a.impratio, noise=not a.no_noise, dr=not a.no_dr, vlimit=not a.no_vlimit)
    classes = parse_classes(a.classes) if a.classes else [()]
    only = [int(x) for x in a.only_k.split(",")] if a.only_k else None
    selected = [(c, dead) for c, dead in enumerate(classes) if only is None or len(dead) in only]
    blocks = {}                                           # (class, block) -> jobs, in output order
    for c, dead in selected:
        n = a.n_k1 if (a.n_k1 and len(dead) == 1) else a.n
        for i in range(n):
            blocks.setdefault((c, i // BLOCK), []).append((c * 100000 + i, dead))
    w = os.path.join(a.weights, f"{a.net}_s{a.seed}.npz")
    config = dict(net=a.net, train_seed=a.seed, scenario_seed=a.scenario_seed, n_per_class=a.n,
                  n_per_k1_class=a.n_k1 or a.n, chunk=a.chunk, block=BLOCK, only_k=only, opts=opts,
                  checkpoint=a.checkpoint, mujoco=mujoco.__version__, numpy=np.__version__,
                  md5=dict(weights=md5(w), xml=md5(XML), classes=md5(a.classes) if a.classes else None,
                           **{f: md5(os.path.join(HERE, f)) for f in ("sim.py", "policy.py", "run_eval.py")}))

    shards = a.out + ".shards"
    os.makedirs(shards, exist_ok=True)
    manifest = os.path.join(shards, "manifest.json")
    if os.path.exists(manifest):
        with open(manifest, encoding="utf-8") as f:
            if json.load(f) != json.loads(json.dumps(config)):
                sys.exit("shards were written with a different configuration or different file versions; not resuming")
    else:
        atomic(manifest, lambda f: json.dump(config, f, indent=1), False)
    shard = lambda key: os.path.join(shards, "c%04d_b%03d.npz" % key)
    tasks, left, parts = [], {}, {}
    for key, jobs in blocks.items():
        if os.path.exists(shard(key)):
            continue
        chunks = [jobs[i:i + a.chunk] for i in range(0, len(jobs), a.chunk)]
        left[key] = len(chunks)
        parts[key] = [None] * len(chunks)
        tasks += [(key, i, ch) for i, ch in enumerate(chunks)]
    t0 = time.time()
    print(f"{a.net} s{a.seed}: {len(blocks)} blocks, {len(left)} to run", flush=True)
    if tasks:
        done, step = 0, max(1, len(left) // 10)
        with Pool(min(a.workers, len(tasks)), _init, (a.net, w, opts, a.scenario_seed)) as pool:
            for key, i, res in pool.imap_unordered(_job, tasks, chunksize=1):
                parts[key][i] = res
                left[key] -= 1
                if left[key] == 0:
                    rows = [r for p in parts.pop(key) for r in p]
                    atomic(shard(key), lambda f: np.savez_compressed(f, **{k: np.array([r[k] for r in rows]) for k in rows[0]}), True)
                    done += 1
                    if done % step == 0:
                        print(f"  {done}/{len(left)} blocks, {time.time() - t0:.0f}s", flush=True)

    data = [dict(np.load(shard(key))) for key in blocks]
    arr = {k: np.concatenate([d[k] for d in data]) for k in data[0]}
    res = [{k: arr[k][i] for k in arr} for i in range(len(arr["env_id"]))]
    assert [int(r["env_id"]) for r in res] == [eid for jobs in blocks.values() for eid, _ in jobs]
    per = []
    for c, dead in selected:
        per.append(dict(index=c, dead=list(dead), **summarise([r for r in res if r["env_id"] // 100000 == c])))
    total = summarise(res)
    atomic(a.out + ".npz", lambda f: np.savez_compressed(f, **arr), True)
    atomic(a.out + ".json", lambda f: json.dump(dict(config, all=total, classes=per), f, indent=1), False)
    print(f"{a.net} s{a.seed}: done, {total['n']} episodes, {time.time() - t0:.0f}s this run, "
          f"diverged {total['diverged']}, warnings {total['warnings']}", flush=True)


if __name__ == "__main__":
    main()
