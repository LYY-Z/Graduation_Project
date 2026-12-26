#!/usr/bin/env python3
"""ro_synth.py <old-data results/ca dir> <fake root> <p0_sets.json> -- builds a FAKE evaluation tree (every file is a subsample of an old seed-1/2 file,
renamed to the new keys) so that the whole un-sealed code path can be exercised before un-sealing.  The numbers mean nothing."""
import os, sys, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
src, root, p0 = sys.argv[1:4]
os.environ.update(RO_ROOT=root, RO_CA=f"{root}/results/ca", RO_G35=f"{root}/tmp/g35")
import ro_lib as L
CA, G = f"{root}/results/ca", f"{root}/tmp/g35"
for d in (CA, f"{G}/evalq/out", f"{G}/b4_patch", f"{G}/readout"): os.makedirs(d, exist_ok=True)
FIELDS = ["surv", "up998", "tb_tevalfall", "cmd_orig"] + [f"p0_w{w}_{s}" for w in (0, 1, 2) for s in ("along", "cmd")]
base = {}
def get(net, b):
    if (net, b) not in base:
        k = {"LSC": "R18LSC10000", "MSYM": "R18MSYM10000", "PHC": "R18PHC9999"}[net]
        z = np.load(f"{src}/G1W_{k}_{b}.npz")
        d = {x: z[x][::5] for x in ["fmask"] + [f"dep_{f}" for f in FIELDS]}
        d.update({f"p0_w{w}_ab": z[f"p0_w{w}_ab"] for w in (0, 1, 2)})
        base[(net, b)] = d
    return base[(net, b)]
rng = np.random.default_rng(1)
def save(path, d, modes=("dep",), extra=None):
    o = {x: v for x, v in d.items() if not x.startswith("dep_")}
    for m in modes:
        for f in FIELDS:
            v = d["dep_" + f].copy()
            if f == "up998": v = v * (rng.random(len(v)) > 0.02)
            o[f"{m}_{f}"] = v
        if m == "det": o["det_cs_tclose"] = np.where(o["fmask"] > 0, 265, -1)
    o.update(extra or {})
    np.savez_compressed(path + ".npz", **o); open(path + ".json", "w").write("{}")
netof = lambda arm: {"MSYM": "MSYM", "PHC": "PHC", "AUG": "PHC", "MML": "PHC"}.get(arm, "LSC")
# validity log: plain seed 3 invalid, everything else valid; queue with the replacement
runs = {L.run_of(a, s) for (a, rp), seeds in L.PLAN.items() for s in seeds if s >= 3 or a not in L.NETS} | {"go2w_r18phc_s5"}
with open(f"{G}/VALIDITY_LOG.txt", "w") as f:
    for r in sorted(runs): f.write(f"2026-01-01T00:00:00 VERDICT {r} key=X none_class=0.0 => {'INVALID (ABS)' if r == 'go2w_r18phc_s3' else 'VALID'} | fake\n")
open(f"{G}/queue.txt", "w").write("".join(r + "|x\n" for r in sorted(runs)))
open(L.MARK, "w").write("FAKE marker for the synthetic test\n")
rows = L.build_manifest()
for r in {r["key"]: r for r in rows}.values():
    for b in L.BL: save(f"{CA}/G1W_{r['key']}_{b}", get(netof(r["arm"]), b))
main = [r for r in rows if r["arm"] in L.NETS and r["status"] == "ok"]
passlines = []
for r in main:
    k, a, rp = r["key"], r["arm"], r["rp"]
    if rp in (10000, 23499) and (a == "PHC" or (r["seed"] == 1 and rp == 10000)):
        for b in L.BL:
            d = dict(get(netof(a), b)); fm = d["fmask"]; d["fmask"] = fm[:, [4 * (i // 4) + (1, 0, 3, 2)[i % 4] for i in range(16)]]
            save(f"{G}/evalq/out/EQ_B3_{k}_{b}", d)
    if rp == 10000 and r["seed"] in (1, 2):
        for b in L.K13:
            pre = "EQ_B4P_MSYM" if a == "MSYM" else "EQ_B4"
            save(f"{G}/evalq/out/{pre}_{k}_{b}", get(netof(a), b), ("deto_2", "deto_5", "deto_10", "fa", "det"))
            for t in ("DROP", "SWAPleg", "SWAPmirror"):
                i = f"EQ_B4P_{t}_{k}_{b}"; save(f"{G}/evalq/out/{i}", get(netof(a), b), ("deto_0",)); passlines.append(f"PASS {i} ")
        for c in ("ONS1", "ONS500", "TLIM075", "TLIM150", "PAS00", "PAS0410", "CGRID"):
            for b in L.BL:
                d = get(netof(a), b); n = len(d["fmask"])
                ex = {"grid_cmd": np.array([(vx, vy) for vx in (-.5, 0, .5, 1) for vy in (-.5, 0, .5)])[(np.arange(n) // 7) % 12]} if c == "CGRID" else None
                save(f"{G}/evalq/out/EQ_B5_{c}_{k}_{b}", d, extra=ex)
    if rp in (10000, 23499):
        cl = json.load(open(p0, encoding="utf-8"))["classes"]
        for which, job, nb, bs in (("test", "test", 4, 61), ("heldout", "holdout", 3, 72)):
            sel = sorted((c for c in cl if c["set"] == which), key=lambda c: (c["k"], "+".join(map(str, c["rep"]))))
            for side in (["rep", "mirror"] if a == "PHC" else ["rep"]):
                for n in range(nb):
                    blk = sel[n * bs:(n + 1) * bs]; d = get(netof(a), "main1")
                    idx = rng.integers(0, len(d["fmask"]), 8 * len(blk)); dd = {x: (v if x.endswith("_ab") else v[idx]) for x, v in d.items()}
                    fm = np.zeros((len(idx), 16), dtype=dd["fmask"].dtype)
                    for j, c in enumerate(blk):
                        mem = c["rep"] if side == "rep" else [m for m in c["members"] if m != c["rep"]] or [c["rep"]]
                        fm[8 * j:8 * j + 8, mem if side == "rep" else mem[0]] = 1
                    dd["fmask"] = fm
                    save(f"{G}/evalq/out/EQ_B7_{job}_{side}_{k}_{n}", dd)
open(f"{G}/b4_patch/M2_REPORT.txt", "w").write("fake\n" + "\n".join(passlines) + "\n")
print("fake tree built:", len(os.listdir(CA)) // 2, "main files,", len(os.listdir(f"{G}/evalq/out")) // 2, "backlog files")
