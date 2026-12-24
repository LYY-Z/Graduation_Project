"""Reading rule of SIM2SIM_PLAN.md (v2), applied to the formal MuJoCo results. Section numbers below are the plan's.

usage: python analyze.py <results dir> [--isaac isaac_h1.json] [--out report.json]
Unit tests (no data needed): python test_analyze.py

isaac_h1.json (filled in after the Isaac read-out is unsealed; never edited here):
  {"verdict": "更高|读不出差别|较低|未定", "source": "...",
   "sr": {"phc": {"1": {"0": .., "1": .., "2": .., "3": .., "4": ..}, ...}, "msym": {...}, "lsc": {...}}}
"""
import argparse
import itertools
import json
import os

import numpy as np

from sim import DEFAULT_OPTS

HERE = os.path.dirname(os.path.abspath(__file__))
NETS = ("phc", "msym", "lsc")
JUDGE_K = (2, 3)
BOUND_MIN, FLOOR, HEALTHY_MIN, HEALTHY_GAP, DIVERGED_MAX = 0.05, 0.10, 0.90, 0.05, 0.001
CLASS_COUNT = {1: 8, 2: 49, 3: 150, 4: 150}
HIGHER, NODIFF, LOWER, OPEN, UNREADABLE = "更高", "读不出差别", "较低", "未定", "读不出"


def sr_by_k(classes):
    """class-averaged success per number of dead motors."""
    out = {}
    for k in (1, 2, 3, 4):
        v = [c["success"] for c in classes if len(c["dead"]) == k]
        if v:
            out[k] = float(np.mean(v))
    return out


def validity(healthy):
    """§4.1. healthy[net][seed] = no-fault success. A model is valid if >= 0.90 and within 0.05 of the mean of the
    plain-network seeds that reach 0.90 (the model itself excluded from that mean)."""
    out = {}
    for n, per in healthy.items():
        out[n] = {}
        for s, h in per.items():
            ref = [v for t, v in healthy.get("phc", {}).items() if v >= HEALTHY_MIN and not (n == "phc" and t == s)]
            out[n][s] = bool(h >= HEALTHY_MIN and (not ref or abs(h - float(np.mean(ref))) <= HEALTHY_GAP + 1e-12))
    return out


def stats(sr, k):
    """§4.2. sr[net][seed][k]. Seed sets may differ between networks."""
    val = {n: [sr[n][s][k] for s in sorted(sr[n])] for n in NETS}
    mean = {n: float(np.mean(v)) for n, v in val.items()}
    dof = sum(len(v) - 1 for v in val.values())
    pooled = sum((len(v) - 1) * np.var(v, ddof=1) for v in val.values() if len(v) > 1) / dof if dof else 0.0
    h = max(BOUND_MIN, 2 * float(np.sqrt(pooled)))
    ctrl = "msym" if mean["msym"] >= mean["phc"] else "phc"
    b = mean["lsc"] - mean[ctrl]
    cross = [x - y for x, y in itertools.product(val["lsc"], val[ctrl])]
    return dict(mean=mean, per_seed={n: {s: sr[n][s][k] for s in sorted(sr[n])} for n in NETS}, control=ctrl, delta=b,
                bound=h, s=float(np.sqrt(pooled)), n_pairs=len(cross), pair_min=min(cross), pair_max=max(cross),
                leads=bool(b > h and min(cross) > 0), within=bool(abs(b) <= h), below=bool(b < -h),
                floor=bool(max(mean.values()) < FLOOR))


def four_class(per_k):
    """§4.3, the same definition for both simulators."""
    d = [per_k[k] for k in JUDGE_K]
    if all(x["leads"] for x in d):
        return HIGHER
    if any(x["below"] for x in d):
        return LOWER
    if all(x["within"] for x in d):
        return NODIFF
    return OPEN


def mujoco_column(sr, valid):
    """§4.4: validity -> floor -> four classes."""
    per_k = {k: stats(sr, k) for k in JUDGE_K}
    if not all(all(v.values()) for v in valid.values()) or set(valid) != set(NETS):
        return UNREADABLE, "有效性不满足", per_k
    floored = [k for k in JUDGE_K if per_k[k]["floor"]]
    if floored:
        return UNREADABLE, f"触底 k={floored}", per_k
    return four_class(per_k), "", per_k


def merge(isaac, mujoco, per_k):
    """§4.5 table."""
    if isaac not in (HIGHER, NODIFF, LOWER, OPEN):
        raise ValueError(f"unknown Isaac verdict {isaac!r}")
    if isaac in (NODIFF, OPEN):
        return "不作一致性判断"
    if isaac == mujoco:
        return "一致" if isaac == HIGHER else "一致（四腿共用较低）"
    if {isaac, mujoco} == {HIGHER, LOWER}:
        return "不一致"
    if isaac == HIGHER and mujoco == OPEN:
        lead = [k for k in JUDGE_K if per_k[k]["leads"]]
        if len(lead) == 1:
            return f"部分一致（k={lead[0]}）"
    return UNREADABLE


def collapse(sr, isaac_sr):
    """§4.6: numbers of dead motors at which the best network in MuJoCo is below half of the best in Isaac."""
    best = lambda t, k: max(float(np.mean([t[n][s][k] for s in t[n]])) for n in NETS)
    return [k for k in (1, 2, 3, 4) if best(sr, k) < 0.5 * best(isaac_sr, k)]


def diverged_share(results):
    """§4.7. results[net] = list of run dicts with all.diverged / all.n."""
    return {n: sum(r["all"]["diverged"] for r in v) / sum(r["all"]["n"] for r in v) for n, v in results.items()}


def check_run(run, model, stage, ref):
    """§5: refuse files that were not produced by the frozen settings."""
    name = f"{model['net']}_s{model['seed']}_{stage}"
    opts = dict(DEFAULT_OPTS, friction="dynamic") if stage == "dyn" else dict(DEFAULT_OPTS)
    assert run["net"] == model["net"] and run["train_seed"] == model["seed"], name + ": wrong model"
    assert run["opts"] == opts, name + ": settings differ"
    assert run["scenario_seed"] == 1 and run["chunk"] == 10, name + ": scenario seed / chunk"
    assert run["md5"]["weights"] == model["npz_md5"], name + ": weights md5"
    for f in ("xml", "sim.py", "policy.py", "run_eval.py"):
        ref.setdefault(f, run["md5"][f])
        assert run["md5"][f] == ref[f], name + f": {f} differs between runs"
    if stage == "healthy":
        assert [c["dead"] for c in run["classes"]] == [[]] and run["classes"][0]["n"] == 4000, name + ": healthy set"
        return
    ref.setdefault("classes", run["md5"]["classes"])
    assert run["md5"]["classes"] == ref["classes"], name + ": class file differs"
    ks = JUDGE_K if stage == "dyn" else (1, 2, 3, 4)
    count = {k: sum(len(c["dead"]) == k for c in run["classes"]) for k in (1, 2, 3, 4)}
    assert count == {k: (CLASS_COUNT[k] if k in ks else 0) for k in (1, 2, 3, 4)}, name + ": class counts"
    for c in run["classes"]:
        want = 50 if stage == "dyn" else (500 if len(c["dead"]) == 1 else 100)
        assert c["n"] == want, name + ": episodes per class"


def report(sr, healthy, dyn=None, isaac=None, diverged=None):
    """sr / dyn[net][seed][k], healthy[net][seed]; isaac = the parsed isaac_h1.json or None."""
    valid = validity(healthy)
    column, why, per_k = mujoco_column(sr, valid)
    rep = dict(valid=valid, mujoco=dict(verdict=column, reason=why, per_k=per_k), seeds={n: sorted(sr[n]) for n in NETS})
    if diverged is not None:
        rep["diverged_share"] = diverged
        rep["diverged_hold"] = [n for n, v in diverged.items() if v > DIVERGED_MAX]
    first = {n: {s: v for s, v in sr[n].items() if s in (1, 2)} for n in NETS}
    if all(first.values()):                                      # §4.8 descriptive only
        rep["seeds_1_2_only"] = dict(verdict=four_class({k: stats(first, k) for k in JUDGE_K}),
                                     per_k={k: stats(first, k) for k in JUDGE_K})
    if dyn is not None:                                          # §4.9 reported, never changes the verdict
        col, reason, pk = mujoco_column(dyn, valid)
        rep["dynamic_friction_arm"] = dict(verdict=col, reason=reason, per_k=pk, differs_from_main=col != column)
    table = []
    for k in (0, 1, 2, 3, 4):
        for n in NETS:
            mj = {s: (healthy[n][s] if k == 0 else sr[n][s][k]) for s in sorted(sr[n])}
            row = dict(k=k, net=n, mujoco=float(np.mean(list(mj.values()))), mujoco_seeds=mj)
            if isaac:
                row["isaac_seeds"] = {s: v[k] for s, v in sorted(isaac["sr"][n].items())}
                row["isaac"] = float(np.mean(list(row["isaac_seeds"].values())))
                row["diff"] = row["mujoco"] - row["isaac"]
                row["ratio"] = row["mujoco"] / row["isaac"] if row["isaac"] else None
            table.append(row)
    rep["table"] = table
    if isaac:
        ipk = {k: stats(isaac["sr"], k) for k in JUDGE_K}
        assert rep["seeds"] == {n: sorted(isaac["sr"][n]) for n in NETS}, "Isaac and MuJoCo seed sets differ"
        assert four_class(ipk) == isaac["verdict"], "Isaac verdict does not follow from the Isaac numbers given"
        rep["isaac"] = dict(verdict=isaac["verdict"], per_k=ipk)
        rep["large_degradation_k"] = collapse(sr, isaac["sr"])
        rep["overall"] = merge(isaac["verdict"], column, per_k)
    else:
        rep["overall"] = "待 Isaac 结论"
    return rep


def load(path, models):
    """reads models.json cells from the results dir; every included model must be there."""
    sr, healthy, dyn = ({n: {} for n in NETS} for _ in range(3))
    runs, ref = {n: [] for n in NETS}, {}
    for m in models:
        for stage in ("healthy", "dev", "dyn"):
            with open(os.path.join(path, f"{m['net']}_s{m['seed']}_{stage}.json"), encoding="utf-8") as f:
                run = json.load(f)
            check_run(run, m, stage, ref)
            runs[m["net"]].append(run)
            if stage == "healthy":
                healthy[m["net"]][m["seed"]] = run["all"]["success"]
            else:
                (sr if stage == "dev" else dyn)[m["net"]][m["seed"]] = sr_by_k(run["classes"])
    return sr, healthy, dyn, diverged_share(runs)


def read_isaac(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    d["sr"] = {n: {int(s): {int(k): v for k, v in per.items()} for s, per in t.items()} for n, t in d["sr"].items()}
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--isaac")
    ap.add_argument("--out")
    a = ap.parse_args()
    with open(os.path.join(HERE, "models.json"), encoding="utf-8") as f:
        models = json.load(f)["models"]
    sr, healthy, dyn, share = load(a.dir, models)
    text = json.dumps(report(sr, healthy, dyn, read_isaac(a.isaac) if a.isaac else None, share),
                      ensure_ascii=False, indent=1)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main()
