#!/usr/bin/env python3
"""extract.py -- small extraction files from eval npz (plan v3.1 section 10, "抽取字段清单写死"). 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Fields (per mode prefix p, 'dep' for the usual reading): fmask fgrp p0_w{0,1,2}_ab | p_surv p_up998 p_tb_tevalfall p_fall_link p_cmd
  p_p0_w{0,1,2}_{along,cmd,wz,cwz,n}
Usage (from gram_innov, project python):
  extract.py old            extract the 9 dev blocks of the 9 seed-1/2 main read points (UN-SEALED data) to tmp/g35/extract/old/<KEY>/ and VERIFY
                            that the dev-set reading computed from the extracted files equals the reading computed from the raw files (bitwise, per robot).
  extract.py evalq          extract all finished backlog evals (tmp/g35/evalq/out/*.npz; mode prefixes taken from jobs.txt) to tmp/g35/extract/evalq/<id>.npz
  extract.py new            extract all dev/tc blocks of NEW read points (keys R18*S3*, R18*S4*, R18A1*, R18LSC{FX,NB,KP}*) to tmp/g35/extract/new/ (arrays are only copied;
                            no success rate is computed from sealed data)
  extract.py check <file>   list the keys and shapes of an extracted file
All outputs get an MD5SUMS manifest.  Files are written atomically (tmp name + rename); existing up-to-date files are skipped.
"""
import os, re, sys, glob, hashlib
import numpy as np
I = "/path/to/ws/gram_innov"; os.chdir(I); X = f"{I}/tmp/g35/extract"
BL = ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]
OLD = ["R18PHC9999", "R18PHCS29999", "R18PHCL23499", "R18MSYM10000", "R18MSYMS210000", "R18MSYML23499", "R18LSC10000", "R18LSCS210000", "R18LSCS223499"]
def fields(p):
    f = [f"{p}_{s}" for s in ("surv", "up998", "tb_tevalfall", "fall_link", "cmd")]
    f += [f"{p}_p0_w{w}_{s}" for w in (0, 1, 2) for s in ("along", "cmd", "wz", "cwz", "n")]
    return f
COMMON = ["fmask", "fgrp", "p0_w0_ab", "p0_w1_ab", "p0_w2_ab"]
def extract_file(src, dst, prefixes):
    z = np.load(src); keys = list(COMMON)
    for p in prefixes: keys += fields(p)
    out = {k: z[k] for k in keys if k in z.files}; miss = [k for k in keys if k not in z.files]
    tmp = dst + ".tmp.npz"; os.makedirs(os.path.dirname(dst), exist_ok=True); np.savez_compressed(tmp, **out); os.replace(tmp, dst)
    return miss
def manifest(d):
    os.makedirs(d, exist_ok=True); ls = sorted(f for f in glob.glob(d + "/**/*.npz", recursive=True))
    with open(d + "/MD5SUMS", "w") as fh:
        for f in ls: fh.write(f"{hashlib.md5(open(f, 'rb').read()).hexdigest()}  {os.path.relpath(f, d)}\n")
    return len(ls)
def rob_arrays(z, m="dep"):
    """the reading of scripts/cmap/g29_read.rob, from any npz-like mapping that has the extracted fields"""
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])
def dev_from(K, loader):
    """same pooling as g29_read.dev(K) with a pluggable loader(block) -> mapping"""
    T = {l.split("|")[0][11:-2]: l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")}; pc = {}; oks = {}
    for b in BL:
        ok, g = rob_arrays(loader(b)); oks[b] = ok
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl): pc.setdefault(c, []).append(ok[cl == c])
    pc = {c: np.concatenate(v).mean() for c, v in pc.items()}
    kind = lambda c: "none" if c == "none" else f"k{len(c.split('+'))}"
    return {k: float(np.mean([x for c, x in pc.items() if kind(c) == k])) for k in ("none", "k1", "k2", "k3", "k4")}, oks
def cmd_old():
    sys.path.insert(0, f"{I}/scripts/cmap"); import g29_read
    bad = 0
    for K in OLD:
        for b in BL: extract_file(f"results/ca/G1W_{K}_{b}.npz", f"{X}/old/{K}/G1W_{K}_{b}.npz", ["dep"])
        raw = lambda b: np.load(f"results/ca/G1W_{K}_{b}.npz"); ext = lambda b: np.load(f"{X}/old/{K}/G1W_{K}_{b}.npz")
        d_raw, ok_raw = dev_from(K, raw); d_ext, ok_ext = dev_from(K, ext); d_g29 = g29_read.dev(K)
        same_per_robot = all(np.array_equal(ok_raw[b], ok_ext[b]) for b in BL)
        same = (d_raw == d_ext) and (d_ext == d_g29) and same_per_robot
        print(f"{K:16s} extracted==raw per robot: {same_per_robot}; dev reading extracted == raw == g29_read.dev (exact float equality): {same}")
        bad += (not same)
    n = manifest(f"{X}/old"); print("files", n, "MISMATCHES", bad); sys.exit(1 if bad else 0)
def cmd_evalq():
    jobs = {}
    for l in open(f"{I}/tmp/g35/evalq/jobs.txt"):
        f = l.rstrip("\n").split("|")
        if len(f) >= 7: jobs[f[0]] = f
    n = 0
    for npz in sorted(glob.glob(f"{I}/tmp/g35/evalq/out/*.npz")):
        id_ = os.path.basename(npz)[:-4]; dst = f"{X}/evalq/{id_}.npz"; f = jobs.get(id_)
        if f is None or not os.path.exists(npz[:-4] + ".json"): continue
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(npz): continue
        pre = [m.replace(":", "_") for m in f[6].split(",")]   # mode deto:2 -> key prefix deto_2
        keys = np.load(npz).files; pre = [p for p in pre if any(k.startswith(p + "_surv") for k in keys)] or pre
        miss = extract_file(npz, dst, pre); n += 1
        if miss: print("missing fields", id_, miss[:5], "...")
    print("extracted", n, "new; manifest files", manifest(f"{X}/evalq"))
def cmd_new():
    n = 0
    for npz in sorted(glob.glob("results/ca/G1W_R18*.npz")):
        b = os.path.basename(npz)
        if not re.match(r"G1W_R18(PHC|MSYM|LSC)S[34]|G1W_R18A1|G1W_R18LSC(FX|NB|KP)", b): continue
        dst = f"{X}/new/{b}"
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(npz): continue
        if not os.path.exists(npz[:-4] + ".json") or os.path.isdir(f"results/ca/.lock/{b[:-4]}"): continue
        extract_file(npz, dst, ["dep"]); n += 1
    print("extracted", n, "new; manifest files", manifest(f"{X}/new"))
if __name__ == "__main__":
    a = sys.argv[1]
    if a == "old": cmd_old()
    elif a == "evalq": cmd_evalq()
    elif a == "new": cmd_new()
    elif a == "check":
        z = np.load(sys.argv[2]); [print(k, z[k].shape, z[k].dtype) for k in z.files]
