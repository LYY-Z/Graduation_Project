#!/usr/bin/env python3
"""m1_check.py (code_review_b4 M1) -- bitwise comparisons of finished simulation test outputs; prints COUNTS only (identical / differing arrays, differing robots), never a success rate. 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
Usage (gram_innov):  python tmp/g35/b4_patch/m1_check.py   -> prints + writes tmp/g35/b4_patch/P2_SIM_TESTS.txt"""
import os, sys, re, numpy as np, time
I = "/path/to/ws/gram_innov"; os.chdir(I); O = f"{I}/tmp/g35/evalq/out"; R = "results/ca"
def ld(p): return np.load(p) if os.path.exists(p) else None
def pref(z, p): return sorted(k for k in z.files if k.startswith(p + "_") and not re.match(p + r"_\d", k[len(p):]) or k.startswith(p + "_") and p.endswith(("0",)) is False and False)
def modearrs(z, p):
    """arrays of mode prefix p (p = dep | deto_0 | deto_100000 ...): key = p + '_' + name, name must not start with a digit (deto_1 vs deto_100000)"""
    return {k[len(p) + 1:]: z[k] for k in z.files if k.startswith(p + "_") and not k[len(p) + 1:][:1].isdigit()}
def indep(z, modes): return {k: z[k] for k in z.files if not any(k.startswith(m + "_") for m in modes)}
def same(a, b): return a.shape == b.shape and a.dtype == b.dtype and (a.tobytes() == b.tobytes())
def cmp_modes(za, pa, zb, pb):
    A, B = modearrs(za, pa), modearrs(zb, pb); common = sorted(set(A) & set(B))
    ident = sum(same(A[k], B[k]) for k in common); diff = [k for k in common if not same(A[k], B[k])]
    robots = 0
    if diff:
        n = za["fmask"].shape[0]; m = np.zeros(n, bool)
        for k in diff:
            if A[k].shape[:1] == (n,): d = (A[k] != B[k]).reshape(n, -1).any(1) if A[k].shape == B[k].shape else np.ones(n, bool); m |= d
        robots = int(m.sum())
    return len(A), len(B), len(common), ident, diff, robots
def cmp_indep(za, ma, zb, mb):
    A, B = indep(za, ma), indep(zb, mb); c = sorted(set(A) & set(B)); return len(c), sum(same(A[k], B[k]) for k in c)
lines = [f"P2_SIM_TESTS  {time.strftime('%Y-%m-%dT%H:%M:%S%z')}  (counts only; produced by m1_check.py; no success rate computed or printed)"]; allok = True; missing = []
def line(s): lines.append(s); print(s)
def need(*ps):
    z = [ld(p) for p in ps]
    if any(x is None for x in z): missing.append([p for p, x in zip(ps, z) if x is None]); return None
    return z
NETS = {"PHC": "R18PHC9999", "LSC": "R18LSC10000", "MSYM": "R18MSYM10000"}
line("(a) switches off, copy tree vs existing output (mode dep, block fa0): all per-robot mode arrays and the mode-independent arrays must be identical")
for n, k in NETS.items():
    z = need(f"{R}/G1W_{k}_fa0.npz", f"{O}/EQP2_OFF_{n}_fa0.npz")
    if not z: continue
    na, nb, nc, ident, diff, rob = cmp_modes(z[0], "dep", z[1], "dep"); ni, ii = cmp_indep(z[0], ["dep"], z[1], ["dep"]); ok = (ident == nc == na == nb and ni == ii); allok &= ok
    line(f"  {'PASS' if ok else 'FAIL'} {n}: mode arrays {ident}/{nc} identical (old {na}, new {nb}), mode-independent arrays {ii}/{ni} identical, differing robots {rob}")
line("(b) MSYM, new path deto:0 (needs W_P0_MAVG_DEP=1) vs the existing dep output, block fa0")
z = need(f"{R}/G1W_{NETS['MSYM']}_fa0.npz", f"{O}/EQP2_D0_MSYM_fa0.npz")
if z:
    na, nb, nc, ident, diff, rob = cmp_modes(z[0], "dep", z[1], "deto_0"); ni, ii = cmp_indep(z[0], ["dep"], z[1], ["deto_0"]); ok = (ident == nc == na and ni == ii)   # the detector modes store extra arrays (new > old); allok &= ok
    line(f"  {'PASS' if ok else 'FAIL'} MSYM: mode arrays {ident}/{nc} identical (old {na}, new {nb}), mode-independent arrays {ii}/{ni} identical, differing robots {rob}")
line("(c) end to end 'the edited flag reaches the policy': block k10 (k=1), W_FLAG_DROP=1 + deto:0  vs  no switch + deto:100000 (flag never arrives): must be bit-identical")
for n in NETS:
    z = need(f"{O}/EQM1_C_{n}_FAR_k10.npz", f"{O}/EQM1_C_{n}_DROP_k10.npz")
    if not z: continue
    na, nb, nc, ident, diff, rob = cmp_modes(z[0], "deto_100000", z[1], "deto_0"); ni, ii = cmp_indep(z[0], ["deto_100000"], z[1], ["deto_0"]); ok = (ident == nc == na == nb and ni == ii and nc > 0); allok &= ok
    line(f"  {'PASS' if ok else 'FAIL'} {n}: mode arrays {ident}/{nc} identical (A {na}, B {nb}), mode-independent {ii}/{ni} identical, differing robots {rob}")
line("(d) block main1: W_FLAG_SWAP=mirror + deto:0 vs no switch + deto:0: differing robots must be > 0 and the pre-failure arrays (up250; tfall of robots that fell before step 250) bit-identical")
for n in NETS:
    z = need(f"{O}/EQM1_D_{n}_BASE_main1.npz", f"{O}/EQM1_D_{n}_MIR_main1.npz")
    if not z: continue
    na, nb, nc, ident, diff, rob = cmp_modes(z[0], "deto_0", z[1], "deto_0")
    A, B = modearrs(z[0], "deto_0"), modearrs(z[1], "deto_0")
    pre = same(A["up250"], B["up250"]) if "up250" in A else None
    tf = A["tfall"] if "tfall" in A else None
    early = (tf < 250) if tf is not None else None
    pre2 = (same(A["tfall"][early], B["tfall"][early]) and int(((B["tfall"] < 250) != early).sum()) == 0) if tf is not None else None
    ok = (rob > 0 and pre is True and pre2 is True); allok &= ok
    line(f"  {'PASS' if ok else 'FAIL'} {n}: robots with any differing per-robot array {rob}, mode arrays identical {ident}/{nc}, up250 identical {pre}, tfall<250 robots identical {pre2} (robots with tfall<250: {int(early.sum()) if early is not None else '?'})")
if missing: line(f"not finished yet: {sum(len(m) for m in missing)} output files missing, e.g. {os.path.basename(missing[0][0])}")
line(f"RESULT: {'all finished comparisons pass' if allok else 'AT LEAST ONE COMPARISON FAILED'}; pending={bool(missing)}")
open(f"{I}/tmp/g35/b4_patch/P2_SIM_TESTS.txt", "w", newline="\n").write("\n".join(lines) + "\n")
sys.exit(0 if allok and not missing else (3 if not allok else 2))
