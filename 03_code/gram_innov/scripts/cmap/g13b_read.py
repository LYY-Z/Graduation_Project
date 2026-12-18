"""12-13 plan item 13-B readout (rules fixed before the results: item 13 text + 审稿后改定 B1 / B2 + 复审). Single seed; numbers + literal readings.
All scores: strict cont on the mirror-pair line of the target combination (own + mirror merged, 2000 robots, W cell, dep, same robots).
Per chain: B = new base BBASEX on the target; target T = the from-base 1500-it specialist (+1499); gap = T - B.
 chain curve: zero round = start model (G13B0W_c<i>_<start>), then model_16000 ... 16495 (+4 ... +499 its; G13B<ck>W_c<i>_P13B<i>).
 from-base curve: c1 go2w_s1c_s2 every 50 (S1CW<ck>_s2_S1Cs2, +3 ... +499); c2 P1Sf model_15000 / 15500 (+503 / +1003, G13BF<ck>W_f_P1Sf);
 c3 / c4 S3C2p3p6p11 model_15000 / 15500 (G13BF<ck>W_s3_S3C2p3p6p11).
 (B1) zero round >= B + 0.5 gap -> evidence for lever 甲 (the neighbour already covers it), not counted for lever 乙.
 (B2) earliest checkpoint such that it AND the next checkpoint are >= B + 0.9 gap; offset <= +300 -> "便宜 ≥ 5 倍"; at +499 still
      < B + 0.5 gap and chain(+499) - from-base(~+500) <= 0.05 -> "不便宜"; else as is, with the multiple 1500 / offset when 90 % is reached.
 Summary: >= 2 chains (not counted under B1) "便宜 ≥ 5 倍" -> "存在便宜的链"; <= 1 -> "不成立或不普遍". Multiples are relative to the 1500-it
 specialist; there is no "start from a non-neighbouring specialist" control, so speed-ups are not attributed to neighbourhood.
Usage (from gram_innov): g13b_read.py [--out results/p0/g13b_read.json]"""
import json, os, sys
import numpy as np
MIS = []


def sc(jid, ck):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): MIS.append(jid); return None
    c = json.load(open(f + ".json"))["checkpoint"]; assert c.endswith(ck), (jid, c)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return float((up & ((cm < 0.2) | (al >= 0.5 * cm))).mean())


CK = list(range(16000, 16500, 50)) + [16495]
CH = {"c1": dict(start=("S3C0p1p4", "model_15996.pt"), tgt="0+1+4+14", B=("P15W_0p1p4p14_BBASEX", "model_14497.pt"), T=("P15W_0p1p4p14_P15S2", "model_15996.pt"),
                 fb={c - 14497: (f"S1CW{c}_s2_S1Cs2", f"model_{c}.pt") for c in list(range(14500, 15000, 50)) + [14996]}),
      "c2": dict(start=("P1SaFL", "model_15996.pt"), tgt="4+8+11", B=("P1GW_f_BBASEX", "model_14497.pt"), T=("P1GW_f_P1Sf", "model_15996.pt"),
                 fb={503: ("G13BF15000W_f_P1Sf", "model_15000.pt"), 1003: ("G13BF15500W_f_P1Sf", "model_15500.pt")}),
      "c3": dict(start=("P1Sg", "model_15996.pt"), tgt="2+3+6+11", B=("S3W_2p3p6p11_BBASEX", "model_14497.pt"), T=("S3W_2p3p6p11_S3C2p3p6p11", "model_15996.pt"),
                 fb={503: ("G13BF15000W_s3_S3C2p3p6p11", "model_15000.pt"), 1003: ("G13BF15500W_s3_S3C2p3p6p11", "model_15500.pt")}),
      "c4": dict(start=("P1G03S2", "model_15996.pt"), tgt="2+3+6+11", B=("S3W_2p3p6p11_BBASEX", "model_14497.pt"), T=("S3W_2p3p6p11_S3C2p3p6p11", "model_15996.pt"),
                 fb={503: ("G13BF15000W_s3_S3C2p3p6p11", "model_15000.pt"), 1003: ("G13BF15500W_s3_S3C2p3p6p11", "model_15500.pt")})}
R = {}
for c, d in CH.items():
    i = c[1]
    e = dict(target=d["tgt"], start=d["start"][0], B=sc(*d["B"]), T=sc(*d["T"]), zero=sc(f"G13B0W_{c}_{d['start'][0]}", d["start"][1]),
             curve={x - 15996: sc(f"G13B{x}W_{c}_P13B{i}", f"model_{x}.pt") for x in CK},
             frombase={o: sc(*v) for o, v in d["fb"].items()})
    if None in (e["B"], e["T"], e["zero"]) or None in e["curve"].values() or None in e["frombase"].values():
        R[c] = dict(e, status="incomplete"); continue
    gap = e["T"] - e["B"]; h90, h50 = e["B"] + 0.9 * gap, e["B"] + 0.5 * gap
    e.update(gap=gap, lever_jia=e["zero"] >= h50)
    offs = sorted(e["curve"]); reach = None
    for a, b in zip(offs, offs[1:]):
        if e["curve"][a] >= h90 and e["curve"][b] >= h90: reach = a; break
    fb500 = e["frombase"].get(503, e["frombase"].get(499))
    last = e["curve"][offs[-1]]
    if reach is not None and reach <= 300: rd = "便宜 ≥ 5 倍"
    elif last < h50 and (last - fb500) <= 0.05: rd = "不便宜"
    else: rd = "其间" + (f"，倍数 {1500 / reach:.1f}" if reach else "，+499 内未连续两点达 90 %")
    e.update(reach90_offset=reach, multiple=(1500 / reach if reach else None), chain_minus_frombase_500=last - fb500, reading=rd)
    R[c] = e
    print(f"{c} {e['start']} -> {e['target']}: B {e['B']:.3f} T {e['T']:.3f} gap {gap:+.3f} | zero {e['zero']:.3f} (lever 甲 {e['lever_jia']}) | "
          f"90% at +{reach} | +499 {last:.3f} vs from-base ~+500 {fb500:.3f} -> {rd}")
    print("    curve " + " ".join(f"+{o} {v:.3f}" for o, v in e["curve"].items()) + " | from-base " + " ".join(f"+{o} {v:.3f}" for o, v in sorted(e["frombase"].items())))
cnt = [c for c, e in R.items() if e.get("reading") == "便宜 ≥ 5 倍" and not e.get("lever_jia")]
done = all(e.get("status") != "incomplete" for e in R.values())
R["summary"] = dict(cheap_chains=cnt, n=len(cnt), complete=done, missing=MIS,
                    reading=None if not done else ("存在便宜的链" if len(cnt) >= 2 else "不成立或不普遍"))
print("summary:", R["summary"])
if len(sys.argv) > 2 and sys.argv[1] == "--out":
    json.dump(R, open(sys.argv[2], "w"), indent=1)
