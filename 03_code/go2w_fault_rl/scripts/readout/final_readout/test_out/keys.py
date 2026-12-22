import glob, os, re, numpy as np
# key NAMES only, of historical (pre-G35, old-model) evaluation files that used the det / deto / fa modes
found = {}
for f in sorted(glob.glob("scripts/cmap/ca_jobs*.txt")):
    for l in open(f, errors="replace"):
        p = l.rstrip("\n").split("|")
        if len(p) < 7 or "R18" in p[2] or p[0].startswith("EQ"): continue
        for m in p[6].split(","):
            kind = "det" if m == "det" else "deto" if m.startswith("deto:") else "fa" if m == "fa" else None
            if kind and kind not in found and os.path.exists(f"results/ca/{p[0]}.npz"): found[kind] = (p[0], m)
for kind, (i, m) in found.items():
    z = np.load(f"results/ca/{i}.npz"); pre = m.replace(":", "_")
    need = [f"{pre}_{x}" for x in ["surv", "up998", "tb_tevalfall", "cmd_orig"] + [f"p0_w{w}_{s}" for w in (0, 1, 2) for s in ("along", "cmd")]] + [f"p0_w{w}_ab" for w in (0, 1, 2)] + ["fmask"]
    if kind == "det": need.append("det_det_tflag")
    print(kind, i, m, "missing:", [k for k in need if k not in z.files])
print("kinds found:", sorted(found))
