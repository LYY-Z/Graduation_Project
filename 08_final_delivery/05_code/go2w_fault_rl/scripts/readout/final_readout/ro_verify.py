#!/usr/bin/env python3
"""ro_verify.py -- verification on the old (seed 1/2) data only.
usage: ro_verify.py <out dir of 'ro_readout.py --old-only --seeds 1,2'> <ref_table5-1.md (thesis ch5 or a copy of its table)> [b1_all.json of closing_reanalysis] [out_b1 RESULTS b1]
Checks: (1) the 30 numbers of the main comparison table equal thesis table 5-1 at 3 decimals; (2) every old read point equals closing_reanalysis/out/b1_all.json
(S, D0.3, D0.5, D0.7, exempt 0.1/0.3) to 1e-12; (3) the two-seed difference / bound / pairs equal the thesis text (+0.083, +0.113, 0.050, 8/8 positive)."""
import os, sys, csv, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ro_lib as L
out, ref = sys.argv[1], sys.argv[2]
rd = lambda n: list(csv.reader(open(f"{out}/{n}.csv", encoding="utf-8-sig")))
ok = True
# (1) table 5-1
txt = open(ref, encoding="utf-8").read()
block = txt[txt.index("{#tbl:c5-capmap}"):]
tab = {}
for l in block.splitlines()[1:]:
    c = [x.strip() for x in l.strip().strip("|").split("|")]
    if len(c) == 7 and c[1] in ("1", "2") and re.match(r"0\.\d{3}$", c[2]):
        tab[({"普通网络": "普通网络", "对称普通网络": "普通加对称", "四腿共用网络": "四腿共用"}[c[0]], c[1])] = c[2:]
    if len(tab) == 6:
        break
got = {(r[0], r[2]): [f"{float(x):.3f}" for x in r[6:11]] for r in rd("T01_main10000_values")[1:] if r[2] in ("1", "2")}
n = sum(a == b for k in tab for a, b in zip(tab[k], got.get(k, [""] * 5)))
print(f"(1) main table vs thesis table 5-1: {n}/30 identical at 3 decimals"); ok &= n == 30 and len(tab) == 6
for k in sorted(tab):
    print("    ", k[0], "seed", k[1], " ".join(got[k]), "|", " ".join(tab[k]), "OK" if got[k] == tab[k] else "DIFF")
# (2) b1_all.json
if len(sys.argv) > 3:
    ref2 = json.load(open(sys.argv[3], encoding="utf-8"))
    name = {"LSC": "LSC", "MSYM": "MSYM", "PHC": "PHC", "MSYML": "MSYM", "PHCL": "PHC"}
    nv = bad = 0; keys = set()
    for v in ref2.values():
        key = v["key"]; keys.add(key)
        r = L.Reading()
        for b in L.BL:
            r.add(L.GATE.load(f"{L.CA}/G1W_{key}_{b}.npz", key, None), "dep")
        r.done()
        for m, m2 in (("S", "S"), ("D0.3", "D0.3"), ("D0.5", "D0.5"), ("D0.7", "D0.7"), ("Dex0.1", "Dex0.1"), ("Dex0.3", "Dex0.3")):
            a = r.kvals(m)
            for k in L.KS:
                nv += 1; bad += abs(a[k] - v[m2][k]) > 1e-12
    print(f"(2) read points vs closing_reanalysis b1_all.json: {len(keys)} keys, {nv} values, {bad} differ (tolerance 1e-12)"); ok &= bad == 0
# (3) two-seed judgement
c = {r[2]: r for r in rd("T02_main10000_compare")[1:]}
s = [f"{float(c['k2'][7]):+.3f}", f"{float(c['k3'][7]):+.3f}", f"{float(c['k2'][9]):.3f}", f"{float(c['k3'][9]):.3f}", c["k2"][10], c["k3"][10], f"{float(c['k2'][8]):.4f}", f"{float(c['k3'][8]):.4f}", c["k2"][17]]
exp = ["+0.083", "+0.113", "0.050", "0.050", "4/4", "4/4", "0.0183", "0.0244", "更高"]
print("(3) two-seed b(k2,k3) / h / positive pairs / s / category:", " ".join(s), "-> identical to thesis 5.3.1" if s == exp else f"EXPECTED {exp}"); ok &= s == exp
print("    pairs k2:", c["k2"][11], "| k3:", c["k3"][11])
print("VERIFY", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
