"""12-12 D1 / branch B readout (design §4, §6, §6.1; per-robot definitions = p0_metric.py, strict version).
Usage (from gram_innov): d1_metric.py <jobs_file> [--rd results/ca] [--boot 1000] [--out results/p0/d1_readout.json]
Reads every job line D1<W|N>_<KEY>_<block><j> of the jobs file. Per robot: cont = strict upright & W0 pass (thr 0.5) [decision
metric]; up = strict upright. Classes: pooled over all jobs of a model / condition by fault combination.
Decision classes (§4): k1, k2leg (two actuators, not both wheels), k2wheel (both wheels), k3, k4, fb (8+12), fa (4+8), and none.
  leg mean = mean of k1, k2leg, k3, k4, front (= mean of fb and fa).
Acceptance classes (master plan branch B, P0 big classes): none, k1, k2 (all two-actuator classes), k3, k4; class = mean over
  the dev-set classes (front b / a and the wheel pairs enter k2 with their pooled robots, each class weighs once).
Bootstrap: robots resampled within every (job, class) cell, the same indices for both models (paired: same job line = same
initial states / commands / draws under W_P0 seeding); 95 % percentile interval of the difference."""
import argparse
import json
import os
import re

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("jobs"); ap.add_argument("--rd", default="results/ca"); ap.add_argument("--boot", type=int, default=1000)
ap.add_argument("--out", default="")
ap.add_argument("--base", default="BBASE"); ap.add_argument("--delay", default="BDELAY")   # 12-12: e.g. BBASEX / BDELAYX (it 4500)
a = ap.parse_args()
J = [l.rstrip("\n").split("|") for l in open(a.jobs) if l.startswith("D1")]
rng = np.random.default_rng(0)


def mkey(z, m):
    for c in (m, m.replace(":", "_"), m.replace(":", "")):
        if c + "_surv" in z:
            return c
    raise KeyError(f"mode {m} not in npz: {[k for k in z.files if k.endswith('_surv')]}")


def load(key, cond, mode):
    """-> dict (block, combo) -> (cont bool array, up bool array), robots in npz order; checkpoints."""
    out, ck = {}, set()
    for p in J:
        m_ = re.fullmatch(rf"D1{cond}_{re.escape(key)}_([a-z0-9]+?)(\d+)(x[a-z])?", p[0])   # 12-12: xa / xb = same block, modes split
        if not m_:
            continue
        f = os.path.join(a.rd, p[0])
        if not os.path.exists(f + ".json"):
            continue
        z = np.load(f + ".npz")
        try:
            m = mkey(z, mode)
        except KeyError:
            continue   # this split line does not hold the mode
        ck.add(json.load(open(f + ".json"))["checkpoint"])
        groups = re.search(r"W_DMASK=grp:(\S*)", p[4]).group(1).split(";")
        cls = np.array([groups[g] if groups[g] else "none" for g in z["fgrp"]])
        up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
        if m + "_tb_tevalfall" in z:
            up &= z[m + "_tb_tevalfall"] < 0
        ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0])
        al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
        cont = up & ((cm < 0.2) | (al >= 0.5 * cm))
        for c in np.unique(cls):
            s = cls == c
            out[(m_.group(1) + m_.group(2), c)] = (cont[s], up[s])
    return out, sorted(ck)


def kind(c):
    if c == "none":
        return "none"
    a_ = [int(x) for x in c.split("+")]
    return f"k{len(a_)}"


def classes(cells):
    """combo -> list of (cell key) ; pooled per combo."""
    d = {}
    for (blk, c) in cells:
        d.setdefault(c, []).append((blk, c))
    return d


def stats(cells, idx=None, which=0):
    """per-combo mean of metric (0 cont, 1 up), pooled over cells; idx: dict cell -> resample indices."""
    pc = {}
    for c, ks in classes(cells).items():
        v = np.concatenate([cells[k][which][idx[k]] if idx is not None else cells[k][which] for k in ks])
        pc[c] = v.mean()
    def mean_of(f):
        v = [x for c, x in pc.items() if f(c)]
        return float(np.mean(v)) if v else float("nan")
    w = lambda c: c != "none" and len(c.split("+")) == 2 and min(int(x) for x in c.split("+")) >= 12
    D = {"none": mean_of(lambda c: c == "none"), "k1": mean_of(lambda c: kind(c) == "k1"),
         "k2leg": mean_of(lambda c: kind(c) == "k2" and not w(c)), "k2wheel": mean_of(w),
         "k3": mean_of(lambda c: kind(c) == "k3"), "k4": mean_of(lambda c: kind(c) == "k4"),
         "fb": pc.get("8+12", float("nan")), "fa": pc.get("4+8", float("nan")), "k2": mean_of(lambda c: kind(c) == "k2")}
    D["front"] = (D["fb"] + D["fa"]) / 2
    D["leg5"] = float(np.mean([D["k1"], D["k2leg"], D["k3"], D["k4"], D["front"]]))
    return D


def diff(A, B, which=0):
    """A - B (paired cells), point + 95 % bootstrap interval for every class."""
    ks = sorted(set(A) & set(B))
    assert all(len(A[k][0]) == len(B[k][0]) for k in ks), "unpaired cells"
    a0, b0 = stats({k: A[k] for k in ks}, None, which), stats({k: B[k] for k in ks}, None, which)
    bs = []
    for _ in range(a.boot):
        idx = {k: rng.integers(0, len(A[k][0]), len(A[k][0])) for k in ks}
        sa, sb = stats({k: A[k] for k in ks}, idx, which), stats({k: B[k] for k in ks}, idx, which)
        bs.append({c: sa[c] - sb[c] for c in sa})
    return {c: {"a": a0[c], "b": b0[c], "d": a0[c] - b0[c], "lo": float(np.percentile([x[c] for x in bs], 2.5)),
                "hi": float(np.percentile([x[c] for x in bs], 97.5))} for c in a0}


R, CK = {}, {}
for key in (a.base, a.delay, "PHS100"):
    for cond, modes in (("W", ("dep", "det", "deto:3", "deto:5", "deto:10")), ("N", ("dep",))):
        for m in modes:
            try:
                r_, c_ = load(key, cond, m)
                if not r_:
                    print("missing", key, cond, m, "(no finished job holds this mode)"); continue
                R[(key, cond, m)], CK[(key, cond, m)] = r_, c_
            except (FileNotFoundError, KeyError) as ex:
                print("missing", key, cond, m, ex)
out = {"checkpoints": {"|".join(k): v for k, v in CK.items()}, "robots": {}}
for k, cells in R.items():
    out["robots"]["|".join(k)] = {c: int(sum(len(cells[x][0]) for x in ks)) for c, ks in classes(cells).items() if c in ("none", "8+12", "4+8")} | \
        {"total": int(sum(len(v[0]) for v in cells.values()))}
    out.setdefault("abs", {})["|".join(k)] = {"cont": stats(cells, None, 0), "up": stats(cells, None, 1)}
cmp = {
    "accept_BBASE_vs_PHS100_W_dep": (("BBASE", "W", "dep"), ("PHS100", "W", "dep")),
    "accept_BDELAY_vs_PHS100_W_dep": (("BDELAY", "W", "dep"), ("PHS100", "W", "dep")),
    "accept_BBASE_vs_PHS100_N_dep": (("BBASE", "N", "dep"), ("PHS100", "N", "dep")),
    "i_BDELAYdet_vs_BBASEdep": (("BDELAY", "W", "det"), ("BBASE", "W", "dep")),
    "i_BDELAY_det_minus_dep": (("BDELAY", "W", "det"), ("BDELAY", "W", "dep")),
    "i_BBASE_det_minus_dep": (("BBASE", "W", "det"), ("BBASE", "W", "dep")),
    "ii_BDELAY_vs_BBASE_dep": (("BDELAY", "W", "dep"), ("BBASE", "W", "dep")),
    "iii_BBASEdet_vs_PHS100det": (("BBASE", "W", "det"), ("PHS100", "W", "det")),
}
for d_ in (3, 5, 10):
    cmp[f"delay{d_}_BDELAY_vs_BBASE"] = (("BDELAY", "W", f"deto:{d_}"), ("BBASE", "W", f"deto:{d_}"))
out["cmp"] = {}
KM = {"BBASE": a.base, "BDELAY": a.delay, "PHS100": "PHS100"}
cmp = {n: ((KM[x[0]],) + x[1:], (KM[y[0]],) + y[1:]) for n, (x, y) in cmp.items()}
out["keys"] = KM
for name, (x, y) in cmp.items():
    if x in R and y in R:
        out["cmp"][name] = {"cont": diff(R[x], R[y], 0), "up": diff(R[x], R[y], 1)}
        print(name, {c: f"{v['d']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]" for c, v in out["cmp"][name]["cont"].items()})
if a.out:
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(out, open(a.out, "w"), indent=1, default=float)
