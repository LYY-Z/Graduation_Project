"""12-14 定心实验 (master_plan_v3 item 21 (b), §7.71 + reviewer items 5-8) readout. Rules written before any result. Single seed.
Caliber: W cell, dep, strict cont (rob() of p1_a3d_read.py). Base B = R18LSCX model_23499 (key R18LSCX23499; §7.75: R18LSC continued to 23500 it).
Teachers (option 甲: the old 5 combinations, retrained from B, 1500 it, model_24998), keys DXT_<k>:
  qualification lines Q3W_<k>_<key> (p1b_jobs.py qual; W_MASK_SEED=13, --seed 3 = seeds not used by any selection), teacher and B on the
  same line definition (paired): gap = teacher - B on the own combination (direct group); mirror check = |teacher mirror - teacher direct|.
  Qualified: gap >= +0.15 and mirror check <= 0.03. Unqualified teachers are not used and are listed. Method arms only if >= 3 qualify.
  Criterion (reviewer item 6): thr = max(0.05, mean gap of the qualified teachers / 3) (same formula as the old +0.144).
Arms (from B, 1500 it, same seed / sampling): DXM (5 or fewer qualified teachers, rho 0.3), DXC (control, no teacher), DXM1 (rho 0.1,
  reported side by side only). Points: 500 / 1000 / 1500 it = model_24000 / 24500 / 24998 (keys <arm>24000 / <arm>24500 / <arm>24998).
Readings (pre-written; reviewer re-review 12-14): the main reading is at 1500 it; 500 / 1000 are listed side by side only.
  (1) DXM - DXC on tcq = mean over the QUALIFIED teachers' combinations and their mirrors (direct + mirror groups):
      >= thr -> "收益在"; <= thr / 2 -> "不复现"; in between -> "介于门槛与门槛÷2之间" (written as is).
      thr and the qualified combinations are frozen in results/p0/g25_frozen.json when the qualification is read (g25dx.sh, before any
      method arm); later readouts use the frozen values. All 10 combinations (tc) are listed as description; on the combinations of
      unqualified teachers DXM - DXC is reported separately (does teaching the others hurt them?).
  (2) cost, DXM - DXC per dev big class (none, k1..k4; reviewer item 7, three tiers): >= -0.03 "无代价"; -0.06 < d < -0.03 "不排除小代价";
      <= -0.06 "有代价" (values rounded to 3 decimals first). Overall = the worst class. k3 is reported on its own line as well.
  (2b) 12-14 coordinator item 7: DXU - DXC per dev big class with the same three tiers, printed next to DXM - DXC (the "failure reason"
      on the clean base: imitation without an upper bound); tc / tcq of DXU - DXC listed. Description, no pass rule.
  (3) description: each arm - B; DXM1 - DXC with the same tiers (listed, no rule); 500 / 1000 points; per-teacher imitation distance at the
      end of DXM / DXM1 = mean over the last 50 [VRHO] lines of 'per-teacher dist (direct/mirror)'.
  MAIN READING POINT = it 1500 = model_24998 for every arm; 24000 / 24500 (500 / 1000 it) are listed side by side only.
  (2c) reviewer re-review 12-14 item 1 (pre-written): DXU cost verdict on DXU - DXC (dev big classes none, k1..k4, rounded to 3 decimals):
      any class <= -0.06 -> "代价在"; all >= -0.03 -> "代价不复现"; otherwise "其间（照实写）". Conclusion sentence, fixed:
      DXU 代价在 and DXM - DXC overall "无代价" -> "原因在干净基础上复现"; DXU 代价不复现 -> "不复现，原因结论撤回重查";
      otherwise (both with cost, DXM "不排除小代价", or DXU 其间) -> "照实写，不下'上限消除代价'的结论".
      Also listed: DXM - DXU per class; DXU's gain on the qualified combinations (DXU - DXC tcq).
  (4) equal-compute control (item 3; plan item 17 rules as reviewed, numbers from this run; single seed): DXC continued in the same run to
      9000 it, points 1500 / 3000 / 4500 / 6000 / 7500 / 9000 = model_24998 / 26498 / 27998 / 29498 / 30998 / 32498 (keys DXC<n>).
      Method = DXM24998 tcq over the frozen qualified combinations (m); method total cost = 5 teachers x 1500 + 1500 = 9000.
      Catch-up: two consecutive points with control tcq >= m - 0.03 (catch-up iterations = the earlier); ahead: points 7500 and 9000
      both <= m - 0.08; else "读不出（单种子）" (or "未完"). (ii) at the catch-up point (else 9000) per dev big class control - method:
      < -0.045 "多练有代价", > +0.045 "多练另有收益", else "相当". (iv) catch-up iterations / 9000. (B3) total = at 9000, dev all faulted
      classes class-equal mean, control - method; "教学比等量多练好" needs ahead AND total <= +0.03; ahead only -> "在配了老师的类上占优，
      整体上多练更好（或相当）". Also listed per point: curve, gain per step, lr (checkpoint), action noise, episode length.
Usage (from gram_innov): g25_read.py [--out f] [--freeze] | g25_read.py selftest"""
import json, os, re, sys
import numpy as np
CASES = [("bFL", "8+12", "9+13"), ("aFL", "4+8", "5+9"), ("g", "3+4+6+11", "2+5+7+10"), ("m", "1+6+13", "0+7+12"), ("f", "4+8+11", "5+9+10")]
CL = ("none", "k1", "k2", "k3", "k4")
BASE = "R18LSCX23499"
ARMS = [("DXM", "go2w_dxm_s1", "method, rho 0.3"), ("DXC", "go2w_dxc_s1", "control"), ("DXM1", "go2w_dxm1_s1", "method, rho 0.1 (side by side)"),
        ("DXU", "go2w_dxu_s1", "no upper bound (T1U / p1a3d switches), same qualified teachers")]
PTS = {500: 24000, 1000: 24500, 1500: 24998}


def tier(d):
    d = round(d, 3)
    return "无代价" if d >= -0.03 else ("不排除小代价" if d > -0.06 else "有代价")


def worst(ts):
    order = ["无代价", "不排除小代价", "有代价"]
    return max(ts, key=order.index)


def verdict(dt, thr):
    dt, thr = round(dt, 3), round(thr, 3)
    return "收益在" if dt >= thr else ("不复现" if dt <= round(thr / 2, 3) else "介于门槛与门槛÷2之间")


def criterion(gaps):
    return max(0.05, float(np.mean(gaps)) / 3.0)


def tcsub(pc, ks):
    """mean of direct and mirror over the combinations ks of a per-combination dict {k: (direct, mirror)}"""
    return float(np.mean([x for k in ks for x in pc[k]]))


def qualify(gap, mirr):
    return round(gap, 3) >= 0.15 and round(abs(mirr), 3) <= 0.03


def dxu_cost(dv):
    r = {c: round(v, 3) for c, v in dv.items()}
    return "代价在" if any(v <= -0.06 for v in r.values()) else ("代价不复现" if all(v >= -0.03 for v in r.values()) else "其间（照实写）")


def cause_sentence(dxu_v, dxm_overall):
    if dxu_v == "代价不复现": return "不复现，原因结论撤回重查"
    if dxu_v == "代价在" and dxm_overall == "无代价": return "原因在干净基础上复现"
    return "照实写，不下'上限消除代价'的结论"


EQP = [(1500, 24998), (3000, 26498), (4500, 27998), (6000, 29498), (7500, 30998), (9000, 32498)]


def eqc(ctrl, m, mbig, mallf):
    """ctrl: list of dicts n, tcq, big, allf (tcq None = not read); m: method tcq; returns the pre-written readings"""
    K = [x for x in ctrl if x.get("tcq") is not None]; by = {x["n"]: x for x in K}
    catch = next((a for a, b in zip(K, K[1:]) if b["n"] - a["n"] == 1500 and round(a["tcq"], 3) >= round(m - 0.03, 3)
                  and round(b["tcq"], 3) >= round(m - 0.03, 3)), None)
    ahead = 7500 in by and 9000 in by and round(by[7500]["tcq"], 3) <= round(m - 0.08, 3) and round(by[9000]["tcq"], 3) <= round(m - 0.08, 3)
    r = ("等算力下单纯多练追平，教学不省算力" if catch else "等算力下教学仍占优" if ahead else
         "读不出（单种子）" if (7500 in by and 9000 in by) else "未完（到第 9000 轮前只可能先读出追平）")
    out = dict(reading=r, catch_n=catch["n"] if catch else None, ratio=(catch["n"] / 9000) if catch else None,
               curve=[(x["n"], x["tcq"]) for x in K], gain=[(K[i]["n"], K[i]["tcq"] - K[i - 1]["tcq"]) for i in range(1, len(K))])
    at = catch or by.get(9000)
    if at and at.get("big") and mbig:
        out["ii"] = dict(at_n=at["n"], cls={c: (at["big"][c] - mbig[c], "多练有代价" if round(at["big"][c] - mbig[c], 3) < -0.045 else
                                                ("多练另有收益" if round(at["big"][c] - mbig[c], 3) > 0.045 else "相当")) for c in mbig})
    if 9000 in by and by[9000].get("allf") is not None and mallf is not None:
        t = by[9000]["allf"] - mallf
        out["B3"] = dict(total=t, reading="教学比等量多练好" if ahead and round(t, 3) <= 0.03 else
                         ("在配了老师的类上占优，整体上多练更好（或相当）" if ahead else "不适用（未判占优）"))
    return out


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    chk("tier -0.030 -> 无代价", tier(-0.030) == "无代价")
    chk("tier -0.0304 -> 无代价 (rounds to -0.030)", tier(-0.0304) == "无代价")
    chk("tier -0.031 -> 不排除小代价", tier(-0.031) == "不排除小代价")
    chk("tier -0.059 -> 不排除小代价", tier(-0.059) == "不排除小代价")
    chk("tier -0.060 -> 有代价", tier(-0.060) == "有代价")
    chk("tier +0.2 -> 无代价", tier(0.2) == "无代价")
    chk("worst of tiers", worst(["无代价", "有代价", "不排除小代价"]) == "有代价" and worst(["无代价", "不排除小代价"]) == "不排除小代价")
    chk("criterion old teachers 0.432 -> 0.144", abs(criterion([0.432]) - 0.144) < 1e-9)
    chk("criterion floor 0.05", criterion([0.12, 0.15]) == 0.05)
    chk("qualify 0.150 / 0.030 yes; 0.149 no; mirror 0.031 no", qualify(0.150, -0.03) and not qualify(0.149, 0) and not qualify(0.3, 0.031))
    chk("verdict thr 0.144: 0.144 收益在, 0.143 between, 0.072 不复现, 0.073 between",
        verdict(0.144, 0.144) == "收益在" and verdict(0.143, 0.144) == "介于门槛与门槛÷2之间" and verdict(0.072, 0.144) == "不复现"
        and verdict(0.073, 0.144) == "介于门槛与门槛÷2之间")
    chk("tcsub mean over chosen combos", abs(tcsub({"a": (0.2, 0.4), "b": (0.6, 0.8), "c": (0.0, 0.0)}, ["a", "b"]) - 0.5) < 1e-12)
    # 12-14 re-review: DXU verdict, conclusion sentence, equal-compute readings
    D = lambda *v: dict(zip(CL, v))
    chk("dxu_cost any <= -0.06 -> 代价在", dxu_cost(D(0, -0.01, -0.06, 0, 0)) == "代价在")
    chk("dxu_cost all >= -0.03 -> 代价不复现", dxu_cost(D(0.01, -0.03, -0.0304, 0, 0.2)) == "代价不复现")
    chk("dxu_cost -0.059 -> 其间", dxu_cost(D(0, 0, -0.059, 0, 0)) == "其间（照实写）")
    chk("sentence: DXU 代价在 + DXM 无代价 -> 复现", cause_sentence("代价在", "无代价") == "原因在干净基础上复现")
    chk("sentence: DXU 代价不复现 -> 撤回重查", cause_sentence("代价不复现", "有代价") == "不复现，原因结论撤回重查")
    chk("sentence: both cost / DXM 小代价 / DXU 其间 -> 照实写",
        cause_sentence("代价在", "有代价") == cause_sentence("代价在", "不排除小代价") == cause_sentence("其间（照实写）", "无代价") == "照实写，不下'上限消除代价'的结论")
    mk = lambda vals: [dict(n=n, tcq=v, big=D(.9, .8, .6, .4, .2), allf=.4) for (n, _), v in zip(EQP, vals)]
    e = eqc(mk([.60, .70, .72, .73, None, None]), .75, D(.9, .8, .6, .4, .2), .4)
    chk(f"eqc catch-up two consecutive >= m-0.03 (0.72, 0.73 vs 0.72) at 4500: {e['reading']} {e['catch_n']}", e["catch_n"] == 4500 and e["reading"].startswith("等算力下单纯多练追平"))
    e = eqc(mk([.60, .62, .64, .66, .67, .67]), .75, D(.9, .8, .6, .4, .2), .38)
    chk(f"eqc ahead 7500 / 9000 both <= m-0.08 (0.67): {e['reading']}; B3 {e['B3']}", e["reading"] == "等算力下教学仍占优" and e["B3"]["reading"] == "教学比等量多练好")
    e = eqc(mk([.60, .62, .64, .66, .67, .68]), .75, D(.9, .8, .6, .4, .2), .38)
    chk(f"eqc 9000 at 0.68 (> m-0.08) -> {e['reading']}", e["reading"] == "读不出（单种子）")
    e = eqc(mk([.60, .62, .64, .66, .67, .67]), .75, D(.9, .8, .6, .4, .2), .36)
    chk(f"eqc ahead but total +0.04 -> {e['B3']['reading']}", e["B3"]["reading"] == "在配了老师的类上占优，整体上多练更好（或相当）")
    e = eqc(mk([.72, .60, .73, .60, None, None]), .75, D(.9, .8, .6, .4, .2), .4)
    chk(f"eqc non-consecutive hits do not count -> {e['reading']}", e["catch_n"] is None)
    print("SELFTEST", "PASS" if ok else "FAIL"); return ok


if sys.argv[1:2] == ["selftest"]:
    sys.exit(0 if selftest() else 1)

sys.argv_ = sys.argv; sys.argv = [sys.argv[0]]
exec(open("scripts/cmap/p1_a3d_read.py").read().split("R = {")[0])   # rob, dev, BL, T, kind
sys.argv = sys.argv_


def ck(f, n):
    return f"model_{n}.pt" in json.load(open(f + ".json")).get("checkpoint", "")


def qline(k, key):
    f = f"results/ca/Q3W_{k}_{key}"
    if not os.path.exists(f + ".json"): return None
    lg = open(f"logs_console/ca/{os.path.basename(f)}.log", errors="replace").read()
    assert re.search(r"mirror pair check dep: pairs 1000 K 1 \| max abs diff after write \{'jpos': 0.0, 'z': 0.0", lg), f
    cont, g = rob(f); return float(cont[g == 0].mean()), float(cont[g == 1].mean())


def tcpc(K, n):
    pc = {}
    for k, _, _ in CASES:
        f = f"results/ca/P1TW_{k}_{K}"
        if not os.path.exists(f + ".json"): return None
        assert ck(f, n), f
        cont, g = rob(f); pc[k] = (float(cont[g == 0].mean()), float(cont[g == 1].mean()))
    return pc


def tcv(K, n):
    pc = tcpc(K, n)
    return None if pc is None else tcsub(pc, [k for k, _, _ in CASES])


def devv(K, n):
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if os.path.exists(f + ".json"): assert ck(f, n), f
    return dev(K, 1500)


def vrho_dist(tag, last=50):
    L = f"runs/_console/{tag}.log"
    if not os.path.exists(L): return None
    rows = [l for l in open(L, errors="replace") if l.startswith("[VRHO] it ") and "per-teacher dist" in l][-last:]
    acc = {}
    for l in rows:
        for c, a, b in re.findall(r"(\d+(?:\+\d+)*) ([0-9.]+)/([0-9.]+)", l.split("per-teacher dist (direct/mirror)")[1]):
            acc.setdefault(c, []).append((float(a), float(b)))
    return {c: tuple(np.mean(v, 0).round(3).tolist()) for c, v in acc.items()}, len(rows)


out = {}
print("== teachers (qualification lines Q3W, seeds 13 / 3; paired with the base on the same line definition)")
gq, Q = [], {}
for k, c, mc in CASES:
    t, b = qline(k, f"DXT_{k}"), qline(k, BASE)
    if t is None or b is None:
        print(f"  {k} {c}: pending (teacher {'ok' if t else 'missing'}, base {'ok' if b else 'missing'})"); Q[k] = None; continue
    gap, mirr = t[0] - b[0], t[1] - t[0]; q = qualify(gap, mirr); Q[k] = dict(teacher=t, base=b, gap=gap, mirror=mirr, ok=q)
    if q: gq.append(gap)
    print(f"  {k} {c}: teacher {t[0]:.3f} (mirror {t[1]:.3f}), base {b[0]:.3f} (mirror {b[1]:.3f}) | gap {gap:+.3f} (need >= +0.15) | "
          f"mirror - own {mirr:+.3f} (need |.| <= 0.03; base's own {b[1] - b[0]:+.3f}) -> {'合格' if q else '不合格，不用'}")
out["teachers"] = Q
if all(v is not None for v in Q.values()):
    nq = sum(v["ok"] for v in Q.values())
    thr = criterion(gq) if gq else None
    out["n_qualified"], out["criterion"] = nq, thr
    print(f"  qualified {nq} of 5 -> {'method arms allowed' if nq >= 3 else 'fewer than 3: NO method arms (report)'}; "
          f"criterion thr = max(0.05, mean gap {np.mean(gq) if gq else float('nan'):.3f} / 3) = {thr if thr is None else round(thr, 3)}")
else:
    thr = None
QK = [k for k, v in Q.items() if v and v["ok"]]
FZ = "results/p0/g25_frozen.json"
if os.path.exists(FZ):
    fz = json.load(open(FZ)); print(f"  FROZEN ({FZ}, {fz['written']}): thr {fz['thr']:.3f}, combinations {fz['combos']} (recomputed now: thr "
                                    f"{thr if thr is None else round(thr, 3)}, combinations {QK})")
    thr, QK = fz["thr"], fz["combos"]
elif "--freeze" in sys.argv and thr is not None and len(QK) >= 3:
    import datetime
    json.dump(dict(thr=thr, combos=QK, written=datetime.datetime.now().isoformat(timespec="seconds")), open(FZ, "w"), indent=1)
    print(f"  FROZEN NOW -> {FZ}: thr {thr:.3f}, combinations {QK}")
out["thr_used"], out["combos_used"] = thr, QK
print("== arms (absolute: dev none k1 k2 k3 k4 | tc)")
P = {BASE: dict(dev=dev(BASE, 1500) if os.path.exists(f"results/ca/G1W_{BASE}_main0.json") else None, tc=tcv(BASE, 23499))}
for a, tag, lab in ARMS:
    for t, n in PTS.items():
        K = f"{a}{n}"; P[K] = dict(dev=devv(K, n), tc=tcv(K, n))
fm = lambda r: (" ".join(f"{r['dev'][c]:.3f}" for c in CL) if r["dev"] else "dev pending") + " | " + (f"tc {r['tc']:.3f}" if r["tc"] is not None else "tc pending")
print(f"  {BASE:12s} {fm(P[BASE])}")
for a, tag, lab in ARMS:
    for t, n in PTS.items(): print(f"  {a + str(n):12s} ({lab}, it {t}) {fm(P[a + str(n)])}")


def d(a, b):
    A, B = P[a], P[b]
    dv = {c: A["dev"][c] - B["dev"][c] for c in CL} if A["dev"] and B["dev"] else None
    return dv, (A["tc"] - B["tc"] if A["tc"] is not None and B["tc"] is not None else None)


def tiered(name, a, b, rule):
    dv, dt = d(a, b)
    s = f"  {name}: tc " + (f"{dt:+.3f}" if dt is not None else "pending")
    if dt is not None: s += " (all 10 combinations: description only)"
    print(s)
    if dv:
        ts = {c: tier(dv[c]) for c in CL}
        print("     dev " + " ".join(f"{c} {dv[c]:+.3f}[{ts[c]}]" for c in CL) + f" | overall {worst(list(ts.values()))}" + (" (rule 2)" if rule else " (listed)"))
        print(f"     k3 separately: {dv['k3']:+.3f} [{ts['k3']}]")
    return dict(dev=dv, tc=dt)


print("== MAIN READING = it 1500 = model_24998 (24000 / 24500 listed only)")
print("== (1)(2) DXM - DXC at 1500 (pre-written rule; main reading)")
out["M-C"] = tiered("DXM24998 - DXC24998", "DXM24998", "DXC24998", True)
pm, pc_ = tcpc("DXM24998", 24998), tcpc("DXC24998", 24998)
if pm and pc_ and QK and thr is not None:
    dq = tcsub(pm, QK) - tcsub(pc_, QK); out["M-C_tcq"] = dq
    print(f"  (1) MAIN: tcq over qualified combinations {QK} (+ mirrors): DXM {tcsub(pm, QK):.3f} - DXC {tcsub(pc_, QK):.3f} = {dq:+.3f} -> "
          f"{verdict(dq, thr)} (thr {thr:.3f}, 不复现 line thr/2 {thr / 2:.3f})")
    print("      (the tc line above = all 10 combinations, description only)")
    for k, c, mc in CASES:
        tag = "qualified" if k in QK else "UNQUALIFIED teacher -> reported separately"
        print(f"      {k} {c}: DXM - DXC direct {pm[k][0] - pc_[k][0]:+.3f}, mirror {pm[k][1] - pc_[k][1]:+.3f} [{tag}]")
else:
    print("  (1) MAIN tcq: pending (needs DXM / DXC tc at 1500 and the frozen threshold / combinations)")
print("== (2b) DXU (no upper bound) - DXC at 1500, same three tiers, side by side with DXM - DXC (description)")
out["U-C"] = tiered("DXU24998 - DXC24998", "DXU24998", "DXC24998", False)
pu = tcpc("DXU24998", 24998)
if pu and pc_ and QK:
    out["U-C_tcq"] = tcsub(pu, QK) - tcsub(pc_, QK)
    print(f"  DXU - DXC tcq over {QK}: {out['U-C_tcq']:+.3f}" + (f" | DXM - DXC tcq {out['M-C_tcq']:+.3f}" if "M-C_tcq" in out else ""))
if out["U-C"]["dev"] and out["M-C"]["dev"]:
    print("  side by side per class (DXM - DXC | DXU - DXC): " + " ".join(
        f"{c} {out['M-C']['dev'][c]:+.3f}[{tier(out['M-C']['dev'][c])}] | {out['U-C']['dev'][c]:+.3f}[{tier(out['U-C']['dev'][c])}];" for c in CL))
if out["U-C"]["dev"]:
    uv = dxu_cost(out["U-C"]["dev"]); mo = worst([tier(v) for v in out["M-C"]["dev"].values()]) if out["M-C"]["dev"] else None
    out["U_verdict"], out["cause"] = uv, (cause_sentence(uv, mo) if mo else None)
    print(f"== (2c) DXU cost verdict: {uv} (any class <= -0.06 代价在; all >= -0.03 代价不复现); DXM - DXC overall: {mo} -> 结论: {out['cause']}")
if P["DXM24998"]["dev"] and P["DXU24998"]["dev"]:
    print("  DXM - DXU per class: " + " ".join(f"{c} {P['DXM24998']['dev'][c] - P['DXU24998']['dev'][c]:+.3f}" for c in CL)
          + (f" | tc {P['DXM24998']['tc'] - P['DXU24998']['tc']:+.3f}" if P["DXM24998"]["tc"] is not None and P["DXU24998"]["tc"] is not None else ""))
if "U-C_tcq" in out: print(f"  DXU gain on the qualified combinations (DXU - DXC tcq): {out['U-C_tcq']:+.3f}")
print("== listed: DXM1 (rho 0.1) - DXC, 500 / 1000 points, each arm - base")
out["M1-C"] = tiered("DXM124998 - DXC24998", "DXM124998", "DXC24998", False)
for t, n in list(PTS.items())[:2]:
    tiered(f"DXM{n} - DXC{n} (it {t})", f"DXM{n}", f"DXC{n}", False)
for a, _, _ in ARMS:
    tiered(f"{a}24998 - {BASE}", f"{a}24998", BASE, False)
print("== imitation distance per teacher at the end (mean of the last 50 [VRHO] lines, direct / mirror)")
for a, tag, _ in (ARMS[0], ARMS[2]):
    r = vrho_dist(tag); print(f"  {a}: " + (f"{r[1]} lines: {r[0]}" if r else "no log yet")); out[f"dist_{a}"] = r


def devcls(K):
    """class-level dev values (same construction as dev() of p1_a3d_read.py); None if any block missing"""
    pc = {}
    for b in BL:
        f = f"results/ca/G1W_{K}_{b}"
        if not os.path.exists(f + ".json"): return None
        groups = re.search(r"W_DMASK=grp:(\S*)", T[b][4]).group(1).split(";"); cont, g = rob(f)
        cl = np.array([groups[x] if groups[x] else "none" for x in g])
        for c in np.unique(cl): pc.setdefault(c, []).append(cont[cl == c])
    return {c: float(np.concatenate(v).mean()) for c, v in pc.items()}


def cdiag(n):
    L = "runs/_console/go2w_dxc_s1.log"
    if not os.path.exists(L): return {}
    m = re.search(rf"Learning iteration {n}/\d+.*?Mean action noise std: ([0-9.]+).*?Mean episode length: ([0-9.]+)", open(L, errors="replace").read(), re.S)
    return dict(noise=float(m.group(1)), eplen=float(m.group(2))) if m else {}


print("== (4) equal-compute control: DXC continued to 9000 it vs DXM at 1500 (method cost 9000 it; single seed)")
ctrl = []
for n, ck in EQP:
    K = f"DXC{ck}"; pc = tcpc(K, ck) if n != 1500 else pc_; cls = devcls(K)
    ctrl.append(dict(n=n, tcq=tcsub(pc, QK) if pc and QK else None, big=devv(K, ck), allf=float(np.mean([v for c, v in cls.items() if c != "none"])) if cls else None, **cdiag(ck)))
mcls = devcls("DXM24998")
if pm and QK:
    e = eqc(ctrl, tcsub(pm, QK), P["DXM24998"]["dev"], float(np.mean([v for c, v in mcls.items() if c != "none"])) if mcls else None); out["EQC"] = e
    print(f"  method DXM24998 tcq {tcsub(pm, QK):.3f}: catch-up line {tcsub(pm, QK) - 0.03:.3f}, ahead line {tcsub(pm, QK) - 0.08:.3f} -> {e['reading']}"
          + (f" (catch-up at {e['catch_n']}, ratio {e['ratio']:.2f})" if e["catch_n"] else ""))
    for x in ctrl: print(f"    n {x['n']}: tcq {x['tcq'] if x['tcq'] is None else round(x['tcq'], 3)}; noise {x.get('noise')}; episode length {x.get('eplen')}")
    if "ii" in e: print(f"  (ii) at {e['ii']['at_n']}: " + " ".join(f"{c} {d:+.3f}[{r}]" for c, (d, r) in e["ii"]["cls"].items()))
    if "B3" in e: print(f"  (B3) total (all faulted classes, class-equal) control - method at 9000: {e['B3']['total']:+.3f} -> {e['B3']['reading']}")
else:
    print("  pending (needs DXM24998 tc and the frozen combinations)")
if "--out" in sys.argv: json.dump(dict(out, P=P), open(sys.argv[sys.argv.index("--out") + 1], "w"), indent=1, default=str)
