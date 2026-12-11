"""12-12 D1 (coordinator 02:35): reorder the not-yet-started lines of the D1 job file so decision-critical jobs run first.
Usage (from gram_innov): d1_reorder.py <jobs_file> <p0_sets.json> [--with-x]   -> rewrites <jobs_file> atomically (old copy .bak_<time>)
Started lines (result json exists, or lock dir present = running) stay first and unchanged. Each not-started W line is split into
two lines with the SAME block (ids <id>xa / <id>xb; d1_metric.py merges them). Splitting is exact because ca_eval.py reseeds
python / numpy / torch at the start of every mode (line ~756), so a mode's result does not depend on the other modes of the line.
Order:
 G1  PHS100 W xa = dep                         (branch-B acceptance reference)
 G2  BBASEX, BDELAYX W xa = dep,det            (acceptance, D1 (i)(ii), J5; only with --with-x = model_14497 exists)
 G3  BBASEX, BDELAYX W xb = deto:3,deto:5,deto:10, then their N lines (dep)   (--with-x)
     PHS100 W xb = det,deto:3,deto:5,deto:10, PHS100 N lines
     BBASE, BDELAY (it 3000, model_12998) all lines, unsplit (report only)
     D1D*_BDELAY (model_12000) diagnostic, unsplit"""
import os
import subprocess
import sys
import time

jf, sets = sys.argv[1], sys.argv[2]; withx = "--with-x" in sys.argv
RD = "results/ca"
lines = [l.rstrip("\n") for l in open(jf) if l.strip() and not l.startswith("#")]
started = lambda i: os.path.exists(f"{RD}/{i}.json") or os.path.isdir(f"{RD}/.lock/{i}")


def gen(key, ck, pre="D1"):
    o = subprocess.run([sys.executable, "scripts/cmap/d1_jobs.py", sets, key, ck, pre], capture_output=True, text=True, check=True).stdout
    return [l for l in o.splitlines() if l]


def split(l, ma, mb):
    f = l.split("|"); out = []
    for suf, m in (("xa", ma), ("xb", mb)):
        g = list(f); g[0] = f[0] + suf; g[6] = m; out.append("|".join(g))
    return out


ids = {l.split("|")[0] for l in lines}
P = gen("PHS100", "model_9999.pt")
first = [l for l in lines if started(l.split("|")[0])]
done_ids = {l.split("|")[0] for l in first}
# a split id counts as started too (re-run safety)
todo = lambda l: l.split("|")[0] not in done_ids and not started(l.split("|")[0])
g1, g2, g3x, g3 = [], [], [], []
for l in P:
    i = l.split("|")[0]
    if not todo(l):
        continue
    if i.startswith("D1W_"):
        a_, b_ = split(l, "dep", "det,deto:3,deto:5,deto:10")
        g1 += [a_] if todo(a_) else []; g3 += [b_] if todo(b_) else []
    else:
        g3 += [l]
if withx:
    XB = {k: gen(k, "model_14497.pt") for k in ("BBASEX", "BDELAYX")}
    for a_, b_ in zip(XB["BBASEX"], XB["BDELAYX"]):   # interleaved so both arms finish together
        for l in (a_, b_):
            if l.split("|")[0].startswith("D1W_"):
                x, y = split(l, "dep,det", "deto:3,deto:5,deto:10")
                g2 += [x] if todo(x) else []; g3x += [y] if todo(y) else []
    for k in ("BBASEX", "BDELAYX"):
        g3x += [l for l in XB[k] if l.split("|")[0].startswith("D1N_") and todo(l)]
rest = [l for l in gen("BBASE", "model_12998.pt") + gen("BDELAY", "model_12998.pt") if todo(l)] + \
       [l for l in gen("BDELAY", "model_12000.pt", "D1D") if todo(l)]
new = first + g1 + g2 + g3x + g3 + rest
assert len(set(l.split("|")[0] for l in new)) == len(new), "duplicate ids"
bak = f"{jf}.bak_{time.strftime('%H%M%S')}"; open(bak, "w").write(open(jf).read())
if "--dry" in sys.argv:
    print("\n".join(l.split("|")[0] + " " + l.split("|")[6] for l in new)); sys.exit(0)
tmp = jf + ".tmp"; open(tmp, "w").write("\n".join(new) + "\n"); os.replace(tmp, jf)
print(f"started {len(first)} | G1 {len(g1)} | G2 {len(g2)} | G3-x {len(g3x)} | G3-PHS100 {len(g3)} | rest {len(rest)} | total {len(new)} | backup {bak}")
