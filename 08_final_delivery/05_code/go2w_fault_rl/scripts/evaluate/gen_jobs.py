#!/usr/bin/env python3
"""gen_jobs.py -- build backlog eval job lines (tmp/g35/evalq format: id|ca|model|ne|envs|args|modes|prio|tag) for the g35 closing plan
(thesis_closing_experiments_2026-12-21 v3.1, B3 / B4 / B5), starting from the REAL historical dev-set lines of the same model in
scripts/cmap/ca_jobs_d1c.txt (so env block, robot counts and checkpoint are exactly those of the existing readings).
Usage: gen_jobs.py <oldlines.txt> <outdir> : writes smoke.txt b3.txt b4.txt b5.txt
       (oldlines = the G1W_<KEY>_<block> lines of the keys in MODELS, one per block)
Self-test: python3 gen_jobs.py --selftest
"""
import re, sys, os
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
def mir(c):
    return "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
BLOCKS = ["fa0", "fb0", "k10", "main0", "main1", "main2", "main3", "main4", "w20"]
K13 = ["fa0", "fb0", "k10", "main0", "main1", "main2", "w20"]           # blocks with k1..k3 classes (main3/main4 are k4 only)
# main read points of seeds 1, 2 (plan 3.5): PHC 9999 for the 10000-iteration runs, MSYM/LSC model_10000, 23499 of the long runs
M10 = {"LSC": ["R18LSC10000", "R18LSCS210000"], "MSYM": ["R18MSYM10000", "R18MSYMS210000"], "PHC": ["R18PHC9999", "R18PHCS29999"]}
B3_KEYS = ["R18PHC9999", "R18PHCS29999", "R18PHCL23499", "R18LSC10000", "R18MSYM10000"]   # PHC all existing seeds (10000 + 23499) + one LSC / MSYM symmetry check
B5_KEYS = M10["LSC"] + M10["MSYM"] + M10["PHC"]
B4_KEYS = M10["LSC"] + M10["PHC"]                                          # MSYM needs the (phase 2) patch
B5_COND = {   # tag -> env replacement (applied to the historical env block)
    "ONS1": {"W_ONSET": "1"}, "ONS500": {"W_ONSET": "500"}, "TLIM075": {"W_TLIM": "0.75"}, "TLIM150": {"W_TLIM": "1.5"},
    "PAS00": {"W_P0_PASSIVE": "0,0"}, "PAS0410": {"W_P0_PASSIVE": "0.4,1.0"},
    "CGRID": {"W_CMDGRID": "1", "W_GRID_VX": "-0.5,0,0.5,1.0", "W_GRID_VY": "-0.5,0,0.5"}}
B4_MODES = "deto:2,deto:5,deto:10,fa,det"      # existing modes (d = 2, 5, 10 steps; false alarm at onset; CUSUM detector closed loop)
B4_EXTRA = {"W_DET_FA": "250,251"}             # FalseAlarm t_lo = t_hi - 1 = onset (plan B4 cond. 5)

def load(path):
    d = {}
    for l in open(path, encoding="utf8", newline=""):
        l = l.rstrip("\r\n")
        if not l or l.startswith("#"): continue
        f = l.split("|"); m = re.match(r"G1W_(.+)_(fa0|fb0|k10|main\d|w20)$", f[0]); assert m, f[0]
        d[(m.group(1), m.group(2))] = f
    return d
def setenv(envs, kv):
    toks = envs.split(" "); keys = set(kv)
    out = [t for t in toks if t.split("=")[0] not in keys]
    return " ".join(out + [f"{k}={v}" for k, v in kv.items()])
def mirror_mask(envs):
    m = re.search(r"W_DMASK=grp:(\S*)", envs); assert m
    cs = m.group(1).split(";"); new = [mir(c) if c else "" for c in cs]
    return envs.replace(m.group(0), "W_DMASK=grp:" + ";".join(new)), sum(1 for c in cs if c and mir(c) != c), sum(1 for c in cs if c and mir(c) == c)
def mk(id_, f, envs, modes, prio, tag, ne=None):
    return "|".join([id_, "ca", f[2], str(ne or f[3]), envs, f[5], modes, str(prio), tag])
def build(old, outdir):
    smoke, b3, b4, b5 = [], [], [], []
    # ---- smoke (smallest block fa0: one class, 4000 robots, ~90 s each)
    s = lambda k: old[(k, "fa0")]
    f = s("R18PHC9999")
    smoke.append(mk("EQS_ID_R18PHC9999_fa0", f, f[4], "dep", 5, "SMOKE_identity"))           # same line as the historical one -> must reproduce bitwise
    e, _, _ = mirror_mask(f[4]); smoke.append(mk("EQS_B3_R18PHC9999_fa0", f, e, "dep", 5, "SMOKE_B3"))
    for k in ("R18LSC10000", "R18PHC9999"):
        f = s(k)
        smoke.append(mk(f"EQS_D0_{k}_fa0", f, f[4], "deto:0", 5, "SMOKE_B4_d0"))              # d = 0 must reproduce dep bitwise
        smoke.append(mk(f"EQS_B4_{k}_fa0", f, setenv(f[4], B4_EXTRA), B4_MODES, 5, "SMOKE_B4"))
    f = s("R18LSC10000")
    for c, kv in B5_COND.items():
        smoke.append(mk(f"EQS_B5_{c}_R18LSC10000_fa0", f, setenv(f[4], kv), "dep", 5, "SMOKE_B5"))
    # ---- B3: mirrored combination of every non-self-mirror dev class, all 9 blocks
    for k in B3_KEYS:
        for b in BLOCKS:
            f = old[(k, b)]; e, nm, ns = mirror_mask(f[4]); b3.append(mk(f"EQ_B3_{k}_{b}", f, e, "dep", 20, "B3"))
    # ---- B4 existing modes: blocks with k1..k3, LSC and PHC seeds 1, 2 (10000 / 9999)
    for k in B4_KEYS:
        for b in K13:
            f = old[(k, b)]; b4.append(mk(f"EQ_B4_{k}_{b}", f, setenv(f[4], B4_EXTRA), B4_MODES, 30, "B4"))
    # ---- B5: condition-major, 6 models x 9 blocks
    for c, kv in B5_COND.items():
        for k in B5_KEYS:
            for b in BLOCKS:
                f = old[(k, b)]; b5.append(mk(f"EQ_B5_{c}_{k}_{b}", f, setenv(f[4], kv), "dep", 40, "B5"))
    os.makedirs(outdir, exist_ok=True)
    for n, L in (("smoke", smoke), ("b3", b3), ("b4", b4), ("b5", b5)):
        with open(os.path.join(outdir, n + ".txt"), "w", encoding="utf8", newline="\n") as fh: fh.write("\n".join(L) + "\n")
        print(n, len(L))
def selftest():
    assert mir("0") == "1" and mir("2") == "3" and mir("0+1") == "0+1" and mir("4+8") == "5+9" and mir("3+4+6+11") == "2+5+7+10"
    assert mir(mir("1+6+13")) == "1+6+13"
    e = "A=1 W_ONSET=250 W_P0_PASSIVE=0.2,0.5 W_X=2"
    assert setenv(e, {"W_ONSET": "1"}) == "A=1 W_P0_PASSIVE=0.2,0.5 W_X=2 W_ONSET=1"
    me, nm, ns = mirror_mask("A=1 W_DMASK=grp:;0;0+1;4+8 B=2"); assert me == "A=1 W_DMASK=grp:;1;0+1;5+9 B=2" and (nm, ns) == (2, 1), (me, nm, ns)
    print("selftest ok")
if __name__ == "__main__":
    if sys.argv[1] == "--selftest": selftest()
    else: build(load(sys.argv[1]), sys.argv[2])
