import json, os, glob, re, sys
import numpy as np
os.chdir("/data3/robotic_dog/lyy_ws/gram_innov")
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
def load(f, m):
    z = np.load(f + ".npz"); j = json.load(open(f + ".json"))
    if m + "_surv" not in z.files: return None
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z.files: up &= z[m + "_tb_tevalfall"] < 0
    grp = j["cmap_env"].get("W_DMASK", "")
    groups = grp[4:].split(";") if grp.startswith("grp:") else None
    fg = np.asarray(z["fgrp"]) if "fgrp" in z.files else None
    cls = np.array([groups[x] if groups[x] else "none" for x in fg]) if groups is not None and fg is not None else None
    r = dict(up=up, cls=cls, verr=z[m + "_vel_err"], werr=z[m + "_werr"], cmdv=z[m + "_cmd"], vel=z[m + "_vel"], speed=z[m + "_speed"], ck=j["checkpoint"])
    if m + "_p0_w0_along" in z.files:
        ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0])
        al, cm = z[m + "_p0_w0_along"] / Lw, z[m + "_p0_w0_cmd"] / Lw
        r.update(al=al, cm=cm, cont=up & ((cm < 0.2) | (al >= 0.5 * cm)), cwz=z[m + "_p0_w0_cwz"] / Lw, wz=z[m + "_p0_w0_wz"] / Lw)
    return r
def agg(files, m):
    P = {}
    for f in files:
        if not os.path.exists(f + ".npz"): return None, f
        r = load(f, m)
        if r is None: return None, f + " (no mode " + m + ")"
        for c in np.unique(r["cls"]):
            s = r["cls"] == c
            P.setdefault(kind(c), {}).setdefault(c, []).append({k: (v[s] if isinstance(v, np.ndarray) and v.shape[:1] == s.shape else v) for k, v in r.items()})
    return P, None
def cat(lst, k): return np.concatenate([d[k] for d in lst])
def table(name, files, m):
    P, err = agg(files, m)
    if P is None: print(f"{name} [{m}]: missing {err}"); return None
    out = {}
    for K in ("none", "k1", "k2", "k3", "k4"):
        if K not in P: continue
        # class-equal weighting within big class (as p1_a3d_read dev()): mean of per-combination means
        cm_ = lambda key, sel=None: float(np.mean([np.mean(cat(l, key)[cat(l, "up")] if sel == "up" else cat(l, key)) for l in P[K].values() if (sel != "up" or cat(l, "up").any())]))
        row = dict(n=int(sum(len(cat(l, "up")) for l in P[K].values())), up=cm_("up"))
        if "cont" in P[K][next(iter(P[K]))][0]:
            row["cont"] = cm_("cont")
            # among upright robots: along, |cmd|, stay-in-place fraction (|cmd|>=0.2 and along < 0.1 |cmd|)
            def stay(l):
                u = cat(l, "up"); c = cat(l, "cm")[u]; a = cat(l, "al")[u]; s = c >= 0.2
                return np.mean(a[s] < 0.1 * c[s]) if s.any() else np.nan
            def ratio(l):
                u = cat(l, "up"); c = cat(l, "cm")[u]; a = cat(l, "al")[u]; s = c >= 0.2
                return np.mean(a[s] / c[s]) if s.any() else np.nan
            row["cmd_up"] = cm_("cm", "up"); row["along_up"] = cm_("al", "up")
            row["along/cmd_up"] = float(np.nanmean([ratio(l) for l in P[K].values()]))
            row["stay_up"] = float(np.nanmean([stay(l) for l in P[K].values()]))
            row["wz_up"] = cm_("wz", "up"); row["cwz_up"] = cm_("cwz", "up")
        row["verr_up"] = cm_("verr", "up"); row["werr_up"] = cm_("werr", "up"); row["speed_up"] = cm_("speed", "up")
        out[K] = row
    print(f"== {name} [{m}] ckpt {os.path.basename(P['none'][next(iter(P['none']))][0]['ck']) if 'none' in P else '?'}")
    for K, row in out.items():
        print("  " + K.ljust(5) + " ".join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}" for k, v in row.items()))
    return out
mode = sys.argv[1]
if mode == "trk":
    S = {}
    for name, pre, ms in [("BRJAX G1W", "results/ca/G1W_BRJAX_{}", ["dep"]), ("RJAm100 BLW", "results/ca/BLW_RJAm100_{}", ["dep", "full"]),
                          ("RJAm100 BLWm", "results/ca/BLWm_RJAm100_{}", ["dep", "full"]), ("RJAm100 BLN", "results/ca/BLN_RJAm100_{}", ["dep", "full"]),
                          ("BPLC G1W", "results/ca/G1W_BPLC_{}", ["dep"]), ("BBASEX D1W", "results/ca/D1W_BBASEX_{}xa", ["dep"]),
                          ("RJMm100 BLW", "results/ca/BLW_RJMm100_{}", ["dep", "full"]), ("PHS100 BLW", "results/ca/BLW_PHS100_{}", ["dep", "full"])]:
        for m in ms:
            table(name, [pre.format(b) for b in BL], m)
    for f in ["S3_RJAm100", "S3t0_RJAm100", "B2_RJAm100", "B2t0_RJAm100", "RJAm100_D720a", "RJAm100_D720b", "VAL_S3_RJAm100"]:
        table(f, ["results/ca/" + f], "full")
elif mode == "e2":
    for name, pre in [("BBASEX D1W", "results/ca/D1W_BBASEX_{}xa"), ("P1G03S2 G1W", "results/ca/G1W_P1G03S2_{}"), ("P1G03S3 G1W", "results/ca/G1W_P1G03S3_{}"),
                      ("P1G03S4 G1W", "results/ca/G1W_P1G03S4_{}"), ("BPLC G1W", "results/ca/G1W_BPLC_{}"),
                      ("PHS100 BLW", "results/ca/BLW_PHS100_{}"), ("PHP100 BLW", "results/ca/BLW_PHP100_{}"), ("PAV100 BLW", "results/ca/BLW_PAV100_{}"),
                      ("PLR100 BLW", "results/ca/BLW_PLR100_{}"), ("PAN50 BLW", "results/ca/BLW_PAN50_{}"), ("RJAm100 BLW", "results/ca/BLW_RJAm100_{}"),
                      ("RJMm100 BLW", "results/ca/BLW_RJMm100_{}"), ("MAS5k BLW", "results/ca/BLW_MAS5k_{}"), ("MML5k BLW", "results/ca/BLW_MML5k_{}"), ("TCHw15 BLW", "results/ca/BLW_TCHw15_{}")]:
        files = [pre.format(b) for b in BL]
        modes = sorted({k.split("_")[0] for f in files if os.path.exists(f + ".npz") for k in np.load(f + ".npz").files if k.endswith("_surv")})
        print(f"## {name}: modes present in npz: {modes}")
        o = {m: table(name, files, m) for m in ("dep", "full") if m in modes}
        if o.get("dep") and o.get("full"):
            print("  full - dep (cont): " + " ".join(f"{K} {o['full'][K]['cont'] - o['dep'][K]['cont']:+.3f}" for K in o["dep"]))
