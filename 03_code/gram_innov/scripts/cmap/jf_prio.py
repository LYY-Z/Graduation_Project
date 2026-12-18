"""12-13 15:4x coordinator eval order (user acceptance tonight; scheduling only):
 0 13-R rest (keys P13R0 / P13R1, SUPW2_ lines)   1 13-B c1 (key P13B1)   2 N26 (G15W_ teacher lines, keys N26M / N26C / N26MX / N26CX)
 3 15-A batch-1 controls (G15AW_<p>_P1C1-4, p in batch1)   4 batch-1 specialists (G15AW_<p>_A15*, p in batch1)
 5 PAV rest (BLN_PAV100_*, restored from the parked BLN file)   6 15-A rest (other G15AW_ lines)   7 everything else (old order).
Pending lines (no results/ca/<id>.json) are stably sorted by this class; done lines keep their place in front. Atomic replace.
Run under the jobs-file lock ($JF.vrlock). Usage (from gram_innov): jf_prio.py [--restore-pav]"""
import json, os, re, sys
JF = "scripts/cmap/ca_jobs_d1c.txt"; PK = "scripts/cmap/ca_jobs_bln_parked.txt"
L = [l for l in open(JF).read().splitlines() if l.strip()]
if "--restore-pav" in sys.argv:
    have = {l.split("|")[0] for l in L}
    P = open(PK).read().splitlines(); pav = [l for l in P if l.startswith("BLN_PAV100_") and l.split("|")[0] not in have]
    L += pav; open(PK + ".tmp", "w").write("\n".join(l for l in P if not l.startswith("BLN_PAV100_")) + "\n"); os.replace(PK + ".tmp", PK)
    print("restored", len(pav), "BLN_PAV100 lines from the parked file")
B1 = [c.replace("+", "p") for c in json.load(open("results/p0/g15_list.json"))["batch1"]]
def cls(l):
    f = l.split("|"); i, k = f[0], (f[2] if len(f) > 2 else "")
    # 12-14 01:3x coordinator order: early gate R18LS / R18LSC (1000, 2500) -> 19-B (P19BS2/3) -> 检验一 (T1*) -> 19-A -> rest
    if i.startswith("P1TW_") and k == "R18LSC2500": return 9   # 12-14 18:4x coordinator: descriptive tc for R18LSC model_2500, last of all
    if k in ("R18LS1000", "R18LS2500", "R18LSC1000", "R18LSC2500", "R18LS5000", "R18LSC5000"): return -4   # 12-14 05:0x coordinator: the 5000 pair before T1U
    if k.startswith("P19BS"): return -3
    if k.startswith(("T1C", "T1U", "T1R")): return -2
    if k.startswith("P19A"): return -1
    if k in ("P13R0", "P13R1") or i.startswith("SUPW2_"): return 0
    if k == "P13B1" or re.match(r"^S1CW\d+_s2_S1Cs2$", i): return 1   # 20:5x: the 5 missing c1 from-base points (never queued) with 13-B c1
    if i.startswith("G15W_") or k.startswith(("N26", "N90")): return 2   # 21:3x: N90 arm lines (dev + teacher combos) with N26 priority
    m = re.match(r"^G15AW_([0-9p]+)_(.*)$", i)
    if m and m.group(1) in B1: return 3 if re.match(r"P1C[1-4]$", m.group(2)) else 4
    if i.startswith("BLN_PAV100_"): return 5
    if m: return 6
    if i.startswith("BLN_"): return 8   # 21:3x coordinator: restored BLN lines last
    if re.match(r"^R18(AUG|MML|YU|PANC)2500$", k): return 8   # 12-14 14:2x coordinator: g24seg 2500 reads after every arm's final-checkpoint read
    if re.match(r"^DX(M|C|M1|U)(15[05]00|24[05]00)$", k): return 8   # 12-14 rev: base R18LSCX23499 points 24000 / 24500, DXU   # 12-14 coordinator: 定心 500 / 1000-it side readings after every literature readout
    return 7
done = [l for l in L if os.path.exists(f"results/ca/{l.split('|')[0]}.json")]
pend = [l for l in L if not os.path.exists(f"results/ca/{l.split('|')[0]}.json")]
new = done + sorted(pend, key=cls)
if new != L:
    open(JF + ".prio_tmp", "w").write("\n".join(new) + "\n"); os.replace(JF + ".prio_tmp", JF)
    c = [cls(l) for l in pend]; print("reordered pending:", {k: c.count(k) for k in range(-4, 10)})
