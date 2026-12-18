"""12-13 plan item 16-A (relay teachers k2 -> k3), rules fixed before any training (master_plan_v3 item 16 + "第一轮审稿后的修订").
Usage (from gram_innov):
  g16.py list                -> results/p0/g16_list.json / .txt: the 8 children (draw written here, before any training)
  g16.py lines <cp> <arm>    -> eval lines for one child (arm: zero | relay | base | basex | ctrl)
  g16.py read [--out f]      -> readout (i) / (ii) / B2 / B3 / (iv); facts + literal readings; single seed
  g16.py selftest            -> readout logic on synthetic data
Draw (B1): parents = 15-A classes judged "qualifies" (results/p0/g15_all.json), k = 2, not 4+8 / 8+12, with their teacher checkpoint
(use_ck = model_15496 (+1000) or model_15995 (+1500)). Children = dev k3 mirror classes with control mean (P1C1-4, model_15996, dev
G1W lines) <= 0.80, that are a superset of a parent's representative side (the 15-A combo string; mirror starts not used); classes that
already have a specialist / were already evaluated as reachable (teacher sets of tmp/teach_p1, tmp/teach_13long, tmp/teach_n26, S3 runs,
13-B targets) are dropped. Several parents -> the first by integer-tuple order. Candidates sorted by integer tuple, permuted with
numpy default_rng(20261213); take in order, one child per parent; if fewer than 8, fill from the skipped ones in the same order.
Arms per child (same switches as the 13-B chains: SPE + GRAM_FF_SETS=<child side> + GRAM_SAVE_EVERY=50, seed 1):
  relay: from the parent teacher checkpoint, 300 it; base: from BBASEX model_14497, 300 it; first 2 children: base continued 700 it.
Eval points (1000 robots, line 'child;mirror', MIRPAIR, W dep): zero = parent checkpoint; relay +104 / +204 / +299 (model_15600 / 15700 /
15795 when the parent is model_15496; parent + 104 / 204 / 299 in general); base +103 / +203 / +299 (model_14600 / 14700 / 14796); basex +998
(model_15495); control P1C1-4 model_15996 on the same line. Qualify = value - control mean >= +0.10.
Readout: (i) counted = qualifies at +300 AND (+300 - zero) >= +0.05 (B3); >= 6/8 "坏 2 → 坏 3 的接力成立", <= 3/8 "不成立", else as is.
 (ii) zero qualifies -> listed "老师本来够得着"; (+300 qualifies but +300 - zero < +0.05) -> "老师本来够得着或接近"; zero qualifies >= 5/8 ->
 main conclusion "父类老师直接够得着子类", relay 读不出. (B2) relay+300 - base+300: mean >= +0.10 and >= 6 positive -> "接力比从头练快",
 else "这些类从头练 300 轮也到，接力没有量出优势". (iv) first qualifying point (+100 / +200 / +300) per class; cost = the slowest.
 basex (+998) descriptive only. Scope: dev k3 classes with control <= 0.80; no extrapolation to k4."""
import json, os, sys
import numpy as np
SEED = 20261213
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
tup = lambda c: tuple(int(x) for x in c.split("+"))
canon = lambda c: min(c, mir(c), key=tup)
P = lambda c: c.replace("+", "p")
CTRL = ["P1C1", "P1C2", "P1C3", "P1C4"]


def ctrl_k3():   # control 4-seed mean per dev k3 mirror class (dev() of g15_read: W dep strict cont, pooled over blocks)
    src = open("scripts/cmap/g15_read.py", encoding="utf-8").read().split("def teachers")[0]
    g = {"__name__": "g15r"}; exec(src, g)
    D = [g["dev"](k, "model_15996.pt") for k in CTRL]
    assert all(D), ("control dev lines missing", g["MIS"][:5])
    cls = [c for c in D[0] if c != "none" and len(c.split("+")) == 3]
    return {c: float(np.mean([d[c][0] for d in D])) for c in cls}


def known():
    s = set()
    for f in ("tmp/teach_p1/teachers.txt", "tmp/teach_13long/teachers.txt", "tmp/teach_n26/teachers.txt"):
        if os.path.exists(f): s |= {canon(l.split("|")[0]) for l in open(f) if "|" in l and not l.startswith("#")}
    for l in open("scripts/cmap/cm_models.txt"):
        p = l.split("|")
        if len(p) > 1 and p[1].startswith("go2w_s3_"): s.add(canon(p[1][8:].replace("p", "+")))
    s |= {canon(c) for c in ("4+8+11", "0+1+4+14", "2+3+6+11")}   # 13-B targets
    return s


def lst(src="results/p0/g15_all.json", tag="g16_list"):
    J = json.load(open(src))
    par = {c: r for c, r in J.items() if r.get("qualifies") and len(c.split("+")) == 2 and c not in ("4+8", "8+12")}
    ct = ctrl_k3(); kn = known()
    cand = {}
    for c, v in ct.items():
        if v > 0.80 or canon(c) in kn: continue
        opts = []
        for side in sorted({c, mir(c)}, key=tup):
            for p in sorted(par, key=tup):
                if set(tup(p)) <= set(tup(side)): opts.append((tup(p), p, side))
        if opts:
            _, p, side = sorted(opts)[0]; cand[canon(c)] = dict(child_class=canon(c), side=side, parent=p, ctrl=v,
                                                                 parent_ck=par[p]["use_ck"], parent_tag=par[p]["use_tag"])
    keys = sorted(cand, key=tup); order = [keys[i] for i in np.random.default_rng(SEED).permutation(len(keys))]
    pick, used = [], set()
    for c in order:
        if len(pick) < 8 and cand[c]["parent"] not in used: pick.append(c); used.add(cand[c]["parent"])
    for c in order:
        if len(pick) < 8 and c not in pick: pick.append(c)
    out = dict(seed=SEED, candidates=[cand[c] for c in order], children=[cand[c] for c in pick], n_candidates=len(order),
               parents=sorted(par, key=tup), excluded_known=sorted(kn, key=tup), basex_children=[cand[c]["side"] for c in pick[:2]])
    json.dump(out, open(f"results/p0/{tag}.json", "w"), indent=1)
    with open(f"results/p0/{tag}.txt", "w") as f:
        f.write(f"16-A draw (seed {SEED}): {len(order)} candidates; parents {out['parents']}\n")
        for i, c in enumerate(pick):
            x = cand[c]; f.write(f"{i + 1}. child {x['side']} (class {c}, ctrl {x['ctrl']:.3f}) <- parent {x['parent']} {x['parent_tag']}/{x['parent_ck']}"
                                 f"{'  [base arm continued to +1000]' if i < 2 else ''}\n")
    print(open(f"results/p0/{tag}.txt").read(), end="")


def ev(jid, ck):
    f = f"results/ca/{jid}"
    if not os.path.exists(f + ".json"): return None
    c = json.load(open(f + ".json"))["checkpoint"]; assert c.endswith(ck), (jid, c)
    z = np.load(f + ".npz"); m = "dep"
    up = (z[m + "_surv"] > 0.5) & (z[m + "_up998"] > 0.5)
    if m + "_tb_tevalfall" in z: up &= z[m + "_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1] - ab[0]); al, cm = z[f"{m}_p0_w0_along"] / L, z[f"{m}_p0_w0_cmd"] / L
    return float((up & ((cm < 0.2) | (al >= 0.5 * cm))).mean())


def plus(ck, n): return f"model_{int(ck[6:-3]) + n}.pt"


def readout(V):   # V: list of dicts per child: ctrl, zero, r100, r200, r300, b300 (+ optional b100 / b200 / bx); None = missing
    n = len(V); q = lambda v, c: v is not None and v - c >= 0.10
    rows = []
    for x in V:
        c = x["ctrl"]; zq = q(x["zero"], c); r3 = q(x["r300"], c); gain = x["r300"] - x["zero"]
        counted = r3 and gain >= 0.05
        first = next((k for k in ("r100", "r200", "r300") if q(x[k], c)), None)
        rows.append(dict(x, zero_q=zq, r300_q=r3, gain=gain, counted=counted, near=r3 and gain < 0.05, first=first, d_rb=x["r300"] - x["b300"]))
    nz = sum(r["zero_q"] for r in rows); nc = sum(r["counted"] for r in rows)
    if nz >= 5:
        i_read = "父类老师直接够得着子类（零轮合格 ≥ 5/8），接力一项读不出"
    else:
        i_read = "坏 2 → 坏 3 的接力成立" if nc >= 6 else ("不成立" if nc <= 3 else "其间，照实写")
    d = [r["d_rb"] for r in rows]
    b2 = "接力比从头练快" if np.mean(d) >= 0.10 and sum(v > 0 for v in d) >= 6 else "这些类从头练 300 轮也到，接力没有量出优势"
    order = {"r100": 100, "r200": 200, "r300": 300}
    fr = [order[r["first"]] for r in rows if r["first"]]
    return dict(rows=rows, n=n, n_counted=nc, n_zero_q=nz, i=i_read, b2=dict(mean=float(np.mean(d)), n_pos=int(sum(v > 0 for v in d)), reading=b2),
                iv=dict(first=[r["first"] for r in rows], cost_slowest=max(fr) if fr else None, n_never=sum(r["first"] is None for r in rows)),
                teacher_near=[r["side"] for r in rows if r["near"]], zero_reach=[r["side"] for r in rows if r["zero_q"]])


def read():
    L = json.load(open("results/p0/g16_list.json")); V = []; mis = []
    for i, x in enumerate(L["children"]):
        cp, pk = P(x["side"]), x["parent_ck"]
        pkey = [l.split("|")[0] for l in open("scripts/cmap/cm_models.txt") if l.split("|")[1:2] == [x["parent_tag"]] and l.strip().endswith(pk)][0]
        g = lambda key, ck: ev(f"G16W_{cp}_{key}", ck)
        cs = [g(k, "model_15996.pt") for k in CTRL]
        v = dict(side=x["side"], parent=x["parent"], parent_ck=pk, ctrl_seeds=cs, zero=g(pkey, pk),
                 r100=g(f"R16{cp}A", plus(pk, 104)), r200=g(f"R16{cp}B", plus(pk, 204)), r300=g(f"R16{cp}C", plus(pk, 299)),
                 b100=g(f"B16{cp}A", "model_14600.pt"), b200=g(f"B16{cp}B", "model_14700.pt"), b300=g(f"B16{cp}C", "model_14796.pt"),
                 bx=g(f"B16{cp}X", "model_15495.pt") if i < 2 else None)
        need = ["zero", "r100", "r200", "r300", "b300"]
        if None in cs or any(v[k] is None for k in need): mis.append(x["side"]); continue
        v["ctrl"] = float(np.mean(cs)); V.append(v)
    if mis: return dict(status="incomplete", missing=mis)
    return readout(V)


def lines(cp, arm):
    L = json.load(open("results/p0/g16_list.json")); x = [c for c in L["children"] if P(c["side"]) == cp][0]; pk = x["parent_ck"]
    J = lambda key, ck: os.popen(f"python3 scripts/cmap/p1b_jobs.py p15 {key} {ck} {x['side']}").read().replace("P15W_", "G16W_", 1).strip()
    if arm == "zero":
        pkey = [l.split("|")[0] for l in open("scripts/cmap/cm_models.txt") if l.split("|")[1:2] == [x["parent_tag"]] and l.strip().endswith(pk)][0]
        print(J(pkey, pk))
    elif arm == "relay":
        for s, n in (("A", 104), ("B", 204), ("C", 299)): print(J(f"R16{cp}{s}", plus(pk, n)))
    elif arm == "base":
        for s, ck in (("A", "model_14600.pt"), ("B", "model_14700.pt"), ("C", "model_14796.pt")): print(J(f"B16{cp}{s}", ck))
    elif arm == "basex": print(J(f"B16{cp}X", "model_15495.pt"))
    elif arm == "ctrl":
        for k in CTRL: print(J(k, "model_15996.pt"))


def selftest():
    ok = True
    def chk(n, c):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n)
    mk = lambda z, r, b, c=0.6: dict(side="x", ctrl=c, zero=z, r100=r[0], r200=r[1], r300=r[2], b300=b)
    # 1: relay works on 7/8 (zero low, +300 high), base 300 lower -> 成立, faster
    V = [mk(0.55, (0.71, 0.72, 0.75), 0.60) for _ in range(7)] + [mk(0.55, (0.58, 0.60, 0.62), 0.64)]
    R = readout(V); chk("case1 counted 7 -> 成立", R["n_counted"] == 7 and R["i"] == "坏 2 → 坏 3 的接力成立")
    chk(f"case1 B2 mean {R['b2']['mean']:.3f} / {R['b2']['n_pos']} pos -> 接力比从头练快", R["b2"]["reading"] == "接力比从头练快" and R["b2"]["n_pos"] == 7)
    chk("case1 (iv) first r100 x7 / never 1, cost 100", R["iv"]["first"].count("r100") == 7 and R["iv"]["n_never"] == 1 and R["iv"]["cost_slowest"] == 100)
    # 2: zero already qualifies on 5 -> 父类直接够得着
    V = [mk(0.72, (0.73, 0.74, 0.75), 0.74) for _ in range(5)] + [mk(0.55, (0.6, 0.7, 0.75), 0.7) for _ in range(3)]
    R = readout(V); chk("case2 zero_q 5 -> 父类老师直接够得着", R["n_zero_q"] == 5 and R["i"].startswith("父类老师直接够得着"))
    chk("case2 near list = 5 (gain < 0.05)", len(R["teacher_near"]) == 5)
    chk("case2 B2 -> 没有量出优势", R["b2"]["reading"].startswith("这些类从头练"))
    # 3: B3 boundary: +300 qualifies, gain exactly 0.05 counts; 0.0499 does not; 4 counted -> 其间
    V = [mk(0.65, (0.6, 0.65, 0.71), 0.5) for _ in range(4)] + [mk(0.67, (0.6, 0.65, 0.71), 0.5) for _ in range(4)]
    R = readout(V); chk(f"case3 B3 gain 0.06 vs 0.04: counted {R['n_counted']} == 4 -> 其间", R["n_counted"] == 4 and R["i"] == "其间，照实写")
    # 4: nothing qualifies -> 不成立, cost None
    V = [mk(0.5, (0.55, 0.6, 0.65), 0.66) for _ in range(8)]
    R = readout(V); chk("case4 -> 不成立, never 8", R["i"] == "不成立" and R["iv"]["n_never"] == 8 and R["iv"]["cost_slowest"] is None)
    # 5: B2 needs both mean >= 0.10 and >= 6 positive
    V = [mk(0.5, (0.6, 0.7, 0.9), 0.5) for _ in range(5)] + [mk(0.5, (0.6, 0.7, 0.71), 0.72) for _ in range(3)]
    R = readout(V); chk(f"case5 B2 mean {R['b2']['mean']:.3f} pos {R['b2']['n_pos']} -> 没有量出优势", R["b2"]["n_pos"] == 5 and R["b2"]["reading"].startswith("这些类从头练"))
    print("ALL PASS" if ok else "SOME FAIL")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "list": lst()
    elif a == "list_dry": lst(sys.argv[2], "g16_list_dry")   # dry run on a partial judge file (e.g. g15_batch1.json)
    elif a == "lines": lines(sys.argv[2], sys.argv[3])
    elif a == "selftest": selftest()
    elif a == "read":
        R = read(); print(json.dumps({k: v for k, v in R.items() if k != "rows"}, ensure_ascii=False, indent=1))
        if "rows" in R:
            for r in R["rows"]:
                f = lambda v: "-" if v is None else f"{v:.3f}"
                print(f"  {r['side']:9s} <- {r['parent']:5s} ctrl {r['ctrl']:.3f} | zero {f(r['zero'])} r+100 {f(r['r100'])} r+200 {f(r['r200'])} r+300 {f(r['r300'])}"
                      f" | base +100 {f(r.get('b100'))} +200 {f(r.get('b200'))} +300 {f(r['b300'])} +1000 {f(r.get('bx'))} | counted {r['counted']} near {r['near']} first {r['first']}")
        if len(sys.argv) > 3 and sys.argv[2] == "--out": json.dump(R, open(sys.argv[3], "w"), indent=1, ensure_ascii=False, default=float)
