#!/usr/bin/env python3
"""m1d2_check.py -- corrected M1(d) (diagnosis 12-21 evening).  Block main1, W_TSERIES=1 (per-robot snapshots at steps 249, 499, ...; step 249 is the last step BEFORE the failure at step 250). 【运行前需自行设置：把占位符 /path/to/ws 换成自己的值】
BASE = no switch, deto:0 | MIR = W_FLAG_SWAP=mirror, deto:0 | MIR2 = a second identical MIR run.  Prints counts only.
 (i)  MIR vs MIR2: every array bit-identical  (rules out run-to-run non-determinism)
 (ii) BASE vs MIR: the 10 per-robot snapshot arrays at step 249 bit-identical for all robots (nothing differs before the failure); count of robots differing in any array of the common set
 (iii) BASE vs MIR: snapshots at the later steps (>= 499): number of robots that differ must be > 0
 (iv) BASE vs the old BASE (no TSERIES, EQM1_D_*_BASE_main1): the common arrays bit-identical (the extra W_TSERIES does not change the dynamics)"""
import os, sys, re, numpy as np
I = "/path/to/ws/gram_innov"; O = f"{I}/tmp/g35/evalq/out"; lines = []; allok = True; pend = 0
def P(s): lines.append(s); print(s)
NOISY = ("fail_fn", "foot_fz")   # contact-force diagnostics sampled at the failure step: differ in 1-4 robots between two IDENTICAL runs (GPU contact-force non-determinism, not outcome arrays); compared separately
def isnoisy(k): return any(k == x or k.endswith("_" + x) for x in NOISY)
def same(a, b): return a.shape == b.shape and a.dtype == b.dtype and a.tobytes() == b.tobytes()
def tsarrs(z): return {k[len("deto:0_"):]: z[k] for k in z.files if k.startswith("deto:0_ts_")}   # the snapshot arrays are stored under the raw mode name (with the colon)
def arrs(z, p): return {k[len(p) + 1:]: z[k] for k in z.files if k.startswith(p + "_") and not k[len(p) + 1:][:1].isdigit()}
for n in ("PHC", "LSC", "MSYM"):
    fs = {t: f"{O}/EQM1_D2_{n}_{t}_main1.npz" for t in ("BASE", "MIR", "MIR2")}
    if not all(os.path.exists(f) for f in fs.values()): P(f"{n}: not finished"); pend += 1; continue
    B, M, M2 = (np.load(fs[t]) for t in ("BASE", "MIR", "MIR2")); a, b, c = (arrs(z, "deto_0") for z in (B, M, M2))
    ta, tb_ = tsarrs(B), tsarrs(M); ts = sorted(ta)
    i_ok = M.files == M2.files and all(same(M[k], M2[k]) for k in M.files if not isnoisy(k))
    noisy_n = {k: int((M[k] != M2[k]).reshape(len(M[k]), -1).any(1).sum()) for k in M.files if isnoisy(k) and not same(M[k], M2[k])}
    ii = [k for k in ts if same(ta[k][:, 0], tb_[k][:, 0])]; ii_ok = len(ii) == len(ts) and len(ts) > 0
    nrob = ta["ts_disp"].shape[0]; later = np.zeros(nrob, bool)
    for k in ts: later |= (ta[k][:, 1:] != tb_[k][:, 1:]).reshape(nrob, -1).any(1)
    common = [k for k in a if k in b and a[k].shape[:1] == (nrob,) and not isnoisy(k)]; anyd = np.zeros(nrob, bool)
    for k in common: anyd |= (a[k] != b[k]).reshape(nrob, -1).any(1)
    iii_ok = int(later.sum()) > 0
    path = f"{O}/EQM1_D_{n}_BASE_main1.npz"; iv = None
    if os.path.exists(path):
        Z = np.load(path); o = arrs(Z, "deto_0"); cm = [k for k in o if k in a and not isnoisy(k)]; iv = (sum(same(o[k], a[k]) for k in cm), len(cm))
    ok = i_ok and ii_ok and iii_ok and (iv is None or iv[0] == iv[1]); allok &= ok
    P(f"{'PASS' if ok else 'FAIL'} {n}: (i) MIR vs MIR2 all arrays identical except the contact-force diagnostics: {i_ok} (those differ in robots: {noisy_n}) | (ii) step-249 snapshot arrays identical {len(ii)}/{len(ts)} (robots {nrob}) | (iii) robots with a differing later snapshot {int(later.sum())} of {nrob}; robots differing in any common array {int(anyd.sum())} | (iv) BASE+TSERIES vs old BASE common arrays identical {iv[0]}/{iv[1]}" if iv else f"{'PASS' if ok else 'FAIL'} {n}: (i) {i_ok} (ii) {len(ii)}/{len(ts)} (iii) {int(later.sum())}/{nrob}")
P(f"RESULT: {'all finished comparisons pass' if allok else 'AT LEAST ONE FAILED'}; pending {pend}")
open(f"{I}/tmp/g35/b4_patch/P2_M1D2_TESTS.txt", "w", newline="\n").write("\n".join(lines) + "\n")
