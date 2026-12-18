"""12-13 plan item 15 (master_plan_v3 item 15 + "审稿后改定" + coordinator "启动 15"): helper for g15.sh. No GPU.
Metric everywhere: W cell, dep, strict cont, mirror-pair lines 'combo;mirror' x 1000 robots (W_P0_MIRPAIR=1, W_MASK_SEED=11).
Qualify rule (all teachers of item 15, incl. the S3 specialists of N26): specialist - mean(P1C1-4) >= +0.10 on the own + mirror line
(2000 robots, same task line); this deviates from item 12's "vs new base >= 0.15" (written in the main record).
Mirror check (P1-12 rule as g13_mir.py): |mirror - own| <= 0.03 on the same line passes; otherwise the teacher is reported as
'mirror check pending' and NOT used (no re-eval is queued automatically).
Subcommands (from gram_innov):
  list                      -> results/p0/g15_list.json/.txt. Draw (fixed before the 14:0x revision): pool33 = k2 mirror classes of the dev
                               set with control mean <= 0.85 (results/p0/p1_tier.json) minus 4+8, 8+12, plus the weak k1 class 0, sorted by
                               integer tuple; order = pool33[numpy default_rng(20261213).permutation(33)].
                               12-13 14:0x revision ("启动前核对后的修改" (b), (c)): pool = classes of pool33 with control mean <= 0.80 (23);
                               batch 1 = the first 8 of `order` that are in pool, rest = the others of pool in `order`
  ctrl_lines                -> control eval lines (P1C1-4, model_15996): S3 combos (S3W_<p>_P1C<k>), then batch 1, then rest (G15AW_<p>_P1C<k>)
  spec_lines <p>...         -> 15-A specialist lines G15AW_<p>_A15<p> (model_15496 = +1000, qualifies) and G15AW_<p>_A15H<p>
                               (model_15000 = +503, reported alongside); revision (a): 1000-it specialists
  judge <kind> <p>...       -> JSON per combo: spec, ctrl mean (4 seeds), diff, own/mirror, mirror check, qualifies; kind s3 | a15
  teachers <n26|n90> <dir>  -> writes <dir>/teachers.txt and prints the ';'-joined teacher sets (originals + 13-S long + qualifying)
"""
import json, os, re, sys
import numpy as np
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
tup = lambda c: tuple(int(x) for x in c.split("+"))
P = lambda c: c.replace("+", "p")
U = lambda p: p.replace("p", "+")
B = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 W_P0_MIRPAIR=1 W_P0_PASSIVE=0.2,0.5"
CTRL = ["P1C1", "P1C2", "P1C3", "P1C4"]
S3 = ["6+9+14", "0+1+4", "6+14+15", "2+3+6+11"]
RUNS = "/data3/robotic_dog/lyy_ws/gram_innov/runs/unitree_go2w_custom"
ORIG = "tmp/teach_p1/teachers.txt"; LONG = "tmp/teach_13long/teachers.txt"
line = lambda jid, key, c, ck: f"{jid}|ca|{key}|2000|{B} W_DMASK=grp:{c};{mir(c)}|--checkpoint {ck}|dep"


def rob(f):
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; Lw = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / Lw, z[f"{m}_p0_w0_cmd"] / Lw
    return up & ((cm < 0.2) | (al >= 0.5 * cm)), np.asarray(z["fgrp"])


def lst():
    return json.load(open("results/p0/g15_list.json"))


def ev(jid, ck):
    f = "results/ca/" + jid
    if not os.path.exists(f + ".json"): return None
    assert json.load(open(f + ".json"))["checkpoint"].endswith(ck), (jid, ck)
    lg = open(f"logs_console/ca/{jid}.log", errors="replace").read()
    assert re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg), jid
    c, g = rob(f); assert len(c) == 2000
    return dict(own=float(c[g == 0].mean()), mirror=float(c[g == 1].mean()), all=float(c.mean()))


def judge(kind, ps):
    out = {}
    for p in ps:
        if kind == "s3": sid, cpre, sck = f"S3W_{p}_S3C{p}", f"S3W_{p}_", "model_15996.pt"
        else: sid, cpre, sck = f"G15AW_{p}_A15{p}", f"G15AW_{p}_", "model_15496.pt"
        s = ev(sid, sck); cs = [ev(cpre + k, "model_15996.pt") for k in CTRL]
        if s is None or any(x is None for x in cs):
            out[U(p)] = dict(status="pending", spec=s is not None, ctrl=sum(x is not None for x in cs)); continue
        cm = float(np.mean([x["all"] for x in cs])); d = s["all"] - cm; mm = abs(s["mirror"] - s["own"])
        h = ev(f"G15AW_{p}_A15H{p}", "model_15000.pt") if kind == "a15" else None
        x = ev(f"G15AW_{p}_A15X{p}", "model_15995.pt") if kind == "a15" else None   # +1500 continuation (from model_15496, 500 it)
        r = dict(status="done", spec=s, spec_500=h, diff_500=(h["all"] - cm if h else None), ctrl_seeds=[x_["all"] for x_ in cs], ctrl_mean=cm,
                 diff=d, mirror_absdiff=mm, mirror_ok=mm <= 0.03, spec_1500=x, diff_1500=(x["all"] - cm if x else None))
        if kind == "s3":
            r.update(qualifies=bool(d >= 0.10 and mm <= 0.03), use_ck="model_15996.pt" if d >= 0.10 and mm <= 0.03 else None)
        else:   # 14:3x review result: +1000 >= +0.10 -> teacher +1000; [+0.05, +0.10) -> continue to +1500 and judge again; < +0.05 not used
            r["band_1000"] = "qualifies" if d >= 0.10 else ("continue to 1500" if d >= 0.05 else "< +0.05 not used")
            if d >= 0.10 and mm <= 0.03: r.update(qualifies=True, use_ck="model_15496.pt", use_tag=f"go2w_15a_{p}", t_minus_c=d)
            elif 0.05 <= d < 0.10 and x is not None:
                mx = abs(x["mirror"] - x["own"]); ok = x["all"] - cm >= 0.10 and mx <= 0.03
                r.update(qualifies=bool(ok), use_ck="model_15995.pt" if ok else None, use_tag=f"go2w_15ax_{p}" if ok else None,
                         t_minus_c=(x["all"] - cm) if ok else None, mirror_absdiff_1500=mx)
            elif 0.05 <= d < 0.10: r.update(qualifies=False, status="await_1500")
            else: r.update(qualifies=False)
        out[U(p)] = r
    return out


def teachers(which, d):
    T = [l.strip() for f in (ORIG, LONG) for l in open(f) if "|" in l and not l.startswith("#")]
    seen = {}
    for l in T:
        c, path = l.split("|"); seen.setdefault(c, path)   # 8+12 / 3+4+6+11 in both files: same checkpoint
    J = judge("s3", [P(c) for c in S3])
    for c, r in J.items():
        if r.get("qualifies"):
            dd = sorted(x for x in os.listdir(RUNS) if x.endswith(f"_go2w_s3_{P(c)}"))[-1]
            seen[c] = f"{RUNS}/{dd}/model_15996.pt"
    if which == "n90":
        for c, r in judge("a15", [P(c) for c in lst()["pool"]]).items():
            if r.get("qualifies"):
                dd = sorted(x for x in os.listdir(RUNS) if x.endswith("_" + r["use_tag"]))[-1]
                seen[c] = f"{RUNS}/{dd}/{r['use_ck']}"
    keys = list(seen)
    al = set()
    for c in keys:   # TeachLoss needs pairwise distinct sets incl. mirrors
        assert c not in al and mir(c) not in al or c == mir(c), c
        al |= {c, mir(c)}
    for c in keys: assert os.path.exists(seen[c]), seen[c]
    os.makedirs(d, exist_ok=True)
    with open(f"{d}/teachers.txt", "w") as f:
        f.write(f"# 12-13 plan item 15 {which}: originals (tmp/teach_p1) + 13-S long (tmp/teach_13long) + qualifying (spec - ctrl4 >= +0.10, mirror ok); mirrors by TeachLoss\n")
        for c in keys: f.write(f"{c}|{seen[c]}\n")
    json.dump(dict(s3=J), open(f"results/p0/g15_{which}_teachers.json", "w"), indent=1)
    print(";".join(keys))


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "list":
        t = json.load(open("results/p0/p1_tier.json"))
        k2 = [c for c, s in t["k2"]["classes"].items() if s["ctrl"] <= 0.85 and c not in ("4+8", "8+12")]
        k1 = [c for c, s in t["k1"]["classes"].items() if s["ctrl"] <= 0.85]
        assert len(k2) == 32 and k1 == ["0"], (len(k2), k1)
        pool33 = sorted(k2 + k1, key=tup)
        order = [pool33[i] for i in np.random.default_rng(20261213).permutation(len(pool33))]
        ct = {c: (t["k2"]["classes"].get(c) or t["k1"]["classes"][c])["ctrl"] for c in pool33}
        pool = [c for c in pool33 if ct[c] <= 0.80 or c == "0"]   # + the weak k1 class (motor 0, ctrl 0.820) as decided
        n80 = sum(1 for c, s in t["k2"]["classes"].items() if s["ctrl"] <= 0.80)
        assert len(pool) == 23 and n80 == 24, (len(pool), n80)
        po = [c for c in order if c in pool]
        R = dict(pool=pool, batch1=po[:8], rest=po[8:], seed=20261213, pool33=pool33, order33=order,
                 dropped_080_085=[c for c in pool33 if c not in pool], k2_le080_all=sorted([c for c, s in t["k2"]["classes"].items() if s["ctrl"] <= 0.80], key=tup),
                 ctrl_tier=ct)
        json.dump(R, open("results/p0/g15_list.json", "w"), indent=1)
        with open("results/p0/g15_list.txt", "w") as f:
            f.write(f"pool {len(pool)} (ctrl <= 0.80, sorted): {' '.join(pool)}\nbatch 1: {' '.join(R['batch1'])}\nrest: {' '.join(R['rest'])}\n"
                    f"dropped (0.80 < ctrl <= 0.85): {' '.join(R['dropped_080_085'])}\n33-draw order: {' '.join(order)}\n"
                    + "".join(f"  {c}: ctrl {ct[c]:.3f}\n" for c in pool))
        print(open("results/p0/g15_list.txt").read())
    elif a == "ctrl_lines":
        L = lst()
        for c in S3:
            for k in CTRL: print(line(f"S3W_{P(c)}_{k}", k, c, "model_15996.pt"))
        for c in L["batch1"] + L["rest"]:
            for k in CTRL: print(line(f"G15AW_{P(c)}_{k}", k, c, "model_15996.pt"))
    elif a == "spec_lines":
        for p in sys.argv[2:]:
            print(line(f"G15AW_{p}_A15{p}", f"A15{p}", U(p), "model_15496.pt")); print(line(f"G15AW_{p}_A15H{p}", f"A15H{p}", U(p), "model_15000.pt"))
    elif a == "judge":
        print(json.dumps(judge(sys.argv[2], sys.argv[3:]), indent=1))
    elif a == "adv":   # 14:3x: available advantage = sum over qualifying teachers of (teacher - ctrl4) / 49 (dev k2 classes)
        J = judge("a15", [P(c) for c in lst()["pool"]])
        k2 = {c: r for c, r in J.items() if "+" in c and r.get("qualifies")}
        o = dict(n_qual_k2=len(k2), sum_k2=sum(r["t_minus_c"] for r in k2.values()), adv_15a=sum(r["t_minus_c"] for r in k2.values()) / 49,
                 motor0=J.get("0"), per={c: (r["use_ck"], r["t_minus_c"]) for c, r in k2.items()})
        # variant incl. the existing k2 teachers 4+8 (P1SaFL) and 8+12 (P1SbFL) on their P1GW lines vs P1TW_<k>_P1C1-4
        ex = {}
        for k, c in (("aFL", "4+8"), ("bFL", "8+12")):
            t = ev(f"P1GW_{k}_P1S{k}", "model_15996.pt"); cs = [ev(f"P1TW_{k}_{q}", "model_15996.pt") for q in CTRL]
            ex[c] = t["all"] - float(np.mean([x["all"] for x in cs]))
        o.update(existing_k2=ex, adv_incl_existing=(o["sum_k2"] + sum(ex.values())) / 49)
        json.dump(dict(adv=o, judge=J), open("results/p0/g15_adv.json", "w"), indent=1); print(json.dumps(o))
    elif a == "teachers":
        teachers(sys.argv[2], sys.argv[3])
