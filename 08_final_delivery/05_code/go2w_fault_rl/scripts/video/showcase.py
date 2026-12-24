"""Showcase film (second batch, 2026-12-22). Rule file: 07_thesis/media/SELECTION_RULE_showcase.md (written before any pick).
  plan3 <tag>   class for k = 1, trajectory jobs (k = 1 block, detector block)        -> <tag>/plan3.json, jobs_traj3.txt
  pick3 <tag>   episodes -> <tag>/picks3.json, replay specs, jobs_replay3.txt
  film  <tag>   segments + film (see film.py)
Reuses the trajectories of batch b2 (SRC)."""
import json, os, sys
import numpy as np
import vidpipe as vp
from vidpipe import V, I, ACT, OUTC, rob, key, template, find, cn_motors

SRC = os.environ.get("VID_SRC", "b2")
SEED = {0: 4, 1: 4, 2: 3, 3: 4, 4: 4}          # shared network, seed per level (same as the defence batch)


def cmd_plan3(tag):
    D = f"{V}/{tag}"; os.makedirs(f"{D}/traj", exist_ok=True); R = json.load(open(f"{V}/{SRC}/perclass.json")); T = template()
    k1 = sorted([c for c in R["lsc_s1"] if c != "none" and "+" not in c], key=int); assert len(k1) == 8, k1      # the dev set holds the 8 single-motor classes of the left side (mirror classes)
    r = {c: float(np.mean([R[f"lsc_s{s}"][c][0] for s in (1, 2, 3, 4)])) for c in k1}; mean = float(np.mean(list(r.values())))
    c1 = min(k1, key=lambda c: (abs(r[c] - mean), int(c))); b1, g1 = find(T, c1); bd, gd = find(T, "0+8+10")
    cm = {l.split("|")[0]: l.rstrip("\n").split("|") for l in open(I + "/scripts/cmap/cm_models.txt") if "|" in l}
    lines = []
    for nm, s, b, g, mode in ((f"lscs4_{b1}_k1", 4, b1, g1, "dep"), (f"lscs1_{bd}_det", 1, bd, gd, "det")):
        f = T[b]; env = f[4].replace("GRAM_LEGSHARE=1 ", ""); K = key("lsc", s); base = f"{D}/traj/{nm}"
        lines.append(f"VID_{tag}_T_{nm}|ca|{K}|{f[3]}|EVQ_CODE={V}/gram_w_vid GRAM_LEGSHARE=1 {env} W_VIDTRAJ={base}.npz W_VIDGRP={g} W_VID_NPZ={base}_res|--checkpoint {cm[K][4]}|{mode}|1|VID")
    open(f"{D}/jobs_traj3.txt", "w").write("\n".join(lines) + "\n")
    P = {"k1": {"cls": c1, "motors": cn_motors(c1), "block": b1, "grp": g1, "rate_seedmean": r[c1], "level_mean": mean, "rate_model": R["lsc_s4"][c1][0], "all": r},
         "det": {"cls": "0+8+10", "block": bd, "grp": gd, "seed": 1, "rate_dep_model": R["lsc_s1"]["0+8+10"][0]}}
    json.dump(P, open(f"{D}/plan3.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(P, ensure_ascii=False)); print(len(lines), "traj jobs")


def cmd_pick3(tag):
    D = f"{V}/{tag}"; S = f"{V}/{SRC}"; P = json.load(open(f"{D}/plan3.json")); P2 = {it["id"]: it for it in json.load(open(f"{S}/picks2.json"))["items"]}
    items = []; used = set()

    def load(base, grp, m="dep"):
        tr = np.load(base + ".npz"); oc, _, det = rob(base + "_res", m); idx = np.nonzero(tr["fgrp"] == grp)[0]
        return tr, oc, idx, tr["cmd0"][idx], det

    def add(iid, base, grp, cls, e, level, ncand, extra=None, m="dep", t0=150, t1=750):
        tr, oc, idx, c0, det = load(base, grp, m); k = list(tr["ids"]).index(int(e)); al = tr["alive"][:, k]
        z = np.load(base + "_res.npz"); Lw = float(z["p0_w0_ab"][1] - z["p0_w0_ab"][0])
        dead = [] if cls == "none" else [ACT[int(a)] for a in cls.split("+")]
        right = bool(dead) and all(d[:2] in ("FR", "RR") for d in dead)
        it = {"id": iid, "traj": base + ".npz", "grp": int(grp), "cls": cls, "motors": cn_motors(cls), "env": int(e), "cmd": [round(float(x), 3) for x in tr["cmd0"][e]],
              "outcome": OUTC[int(oc[e])], "level": level, "n_candidates": int(ncand), "n_class": int(len(idx)), "class_counts": {OUTC[j]: int((oc[idx] == j).sum()) for j in range(3)},
              "t_term": int(np.nonzero(~al)[0].min()) - 1 if (~al).any() else -1, "t_evalfall": int(det["tfall"][e]),
              "mean_along_6_20s": float(z[f"{m}_p0_w0_along"][e] / Lw), "mean_cmd_6_20s": float(z[f"{m}_p0_w0_cmd"][e] / Lw),
              "t0": t0, "t1": t1, "dead": dead, "cam": [-1.7, -1.3 if right else 1.3, 1.25], "mode": m}
        it.update(extra or {}); items.append(it); used.add((base, int(e)))
        print(iid, cls, "env", e, "|", level, "| cand", ncand, "| cmd", it["cmd"], it["outcome"], {k_: v for k_, v in (extra or {}).items()}, flush=True)
        return it

    def first(idx, masks, base):
        for lv, m in masks:
            c = [int(e) for e in idx[m] if (base, int(e)) not in used]
            if c:
                return c[0], lv, len(c)
        return None, None, 0
    # ---- no failure: straight / turn / diagonal
    b0 = f"{S}/traj/lscs{SEED[0]}_main0"; g0 = P2["S1_none"]["grp"]; tr, oc, idx, c0, _ = load(b0, g0); ok = oc[idx] == 0
    vx, vy, wz = c0[:, 0], c0[:, 1], c0[:, 2]; nrm = np.hypot(vx, vy)
    def best(score, m):      # fallback "the episode with the largest score among m"
        mm = np.zeros(len(idx), bool)
        if m.any():
            mm[np.nonzero(m)[0][np.argmax(score[m])]] = True
        return mm
    for iid, masks in (("N1_straight", [("vx>=0.5, |vy|<=0.2, |wz|<=0.2", ok & (vx >= 0.5) & (np.abs(vy) <= 0.2) & (np.abs(wz) <= 0.2)),
                                        ("fallback: vx>=0.5, min |vy|+|wz|", best(-(np.abs(vy) + np.abs(wz)), ok & (vx >= 0.5)))]),
                       ("N2_turn", [("|wz|>=0.5, |v|>=0.3", ok & (np.abs(wz) >= 0.5) & (nrm >= 0.3)), ("fallback: max |wz|", best(np.abs(wz), ok))]),
                       ("N3_diagonal", [("vx>=0.4, |vy|>=0.4, |wz|<=0.3", ok & (vx >= 0.4) & (np.abs(vy) >= 0.4) & (np.abs(wz) <= 0.3)),
                                        ("fallback: vx>=0.4, |vy|>=0.4", ok & (vx >= 0.4) & (np.abs(vy) >= 0.4)),
                                        ("fallback: max min(vx,|vy|)", best(np.minimum(vx, np.abs(vy)), ok & (vx > 0)))])):
        e, lv, nc = first(idx, masks, b0); add(iid, b0, g0, "none", e, lv, nc, {"n_success": int(ok.sum())}, t1=550)
    # ---- shared network, k = 1..3: majority outcome = success
    for iid, base, grp, cls in (("K1", f"{D}/traj/lscs4_{P['k1']['block']}_k1", P["k1"]["grp"], P["k1"]["cls"]),
                                ("K2", f"{S}/traj/lscs{SEED[2]}_{P2['V4_k2']['block']}", P2["V4_k2"]["grp"], P2["V4_k2"]["cls"]),
                                ("K3", f"{S}/traj/lscs{SEED[3]}_{P2['V1_k3main']['block']}", P2["V1_k3main"]["grp"], P2["V1_k3main"]["cls"])):
        tr, oc, idx, c0, _ = load(base, grp); ok = oc[idx] == 0
        e, lv, nc = first(idx, [("vx>=0.5, 行驶成功", ok & (c0[:, 0] >= 0.5)), ("|v|>=0.5, 行驶成功", ok & (np.hypot(c0[:, 0], c0[:, 1]) >= 0.5))], base)
        add(iid, base, grp, cls, e, lv, nc, {"rerun_rate": float(ok.mean()), "n_vx05": int((c0[:, 0] >= 0.5).sum())})
    v3 = P2["V3_k4fail"]; add("K4", f"{S}/traj/lscs{SEED[4]}_{v3['block']}", v3["grp"], v3["cls"], v3["env"], "沿用 V3：" + v3["level"], 0, {"outcome_text": "行驶失败", "rerun_rate": v3["rerun_rate"]["lsc"]})
    # ---- detector
    base = f"{D}/traj/lscs1_{P['det']['block']}_det"; tr, oc, idx, c0, _ = load(base, P["det"]["grp"], "det"); z = np.load(base + "_res.npz")
    tf = z["det_cs_tflag"]; tf = tf.reshape(len(tr["fgrp"]), -1) if tf.ndim > 2 else tf; dm = [int(a) for a in "0+8+10".split("+")]
    td = tf[idx][:, dm]; alld = (td >= 0).all(1); ok = oc[idx] == 0; onset = int(tr["onset"])
    e, lv, nc = first(idx, [("vx>=0.5, 行驶成功, 三个失效电机均检出", ok & alld & (c0[:, 0] >= 0.5)), ("|v|>=0.5, 行驶成功, 三个失效电机均检出", ok & alld & (np.hypot(c0[:, 0], c0[:, 1]) >= 0.5))], base)
    dl = (td[td >= 0] - onset) * 0.02
    add("DT", base, P["det"]["grp"], "0+8+10", e, lv, nc, {"rerun_rate": float(ok.mean()), "n_all_detected": int(alld.sum()), "det_tflag_shape": list(z["det_cs_tflag"].shape),
        "det_step": {ACT[a]: int(tf[e, a]) for a in dm}, "det_delay_s": {cn_motors(str(a)): round(float((tf[e, a] - onset) * 0.02), 3) for a in dm},
        "class_delay_median_s": float(np.median(dl)), "class_delay_p90_s": float(np.percentile(dl, 90)), "false_flags_this_episode": [ACT[a] for a in range(16) if a not in dm and tf[e, a] >= 0],
        "n_detected_per_motor": {cn_motors(str(a)): int((tf[idx][:, a] >= 0).sum()) for a in dm}}, m="det")
    g = {it["id"]: it for it in items}
    json.dump({"tag": tag, "rule": "07_thesis/media/SELECTION_RULE_showcase.md", "plan": P, "items": items}, open(f"{D}/picks3.json", "w"), indent=1, ensure_ascii=False)
    # ---- replay jobs
    os.makedirs(f"{D}/raw", exist_ok=True); lines = []
    ENVB = f"EVQ_CODE={V}/gram_w_vid GRAM_LEGSHARE=1 W_ONSET=250 W_TERMBASE=1 W_P0=1 W_VID_FLOOR=1"

    def clip(it, name, **kw):
        c = {"name": name, "traj": it["traj"], "env": it["env"], "t0": it["t0"], "t1": it["t1"], "dead": it["dead"], "cam": it["cam"], "out": f"{D}/raw/{name}.mp4"}
        c.update(kw); return c

    def job(name, cl, res="1920x1080", ne=1):
        sp = f"{D}/spec3_{name}.json"; json.dump({"clips": cl}, open(sp, "w"), indent=1)
        lines.append(f"VID_{tag}_R{name}|ca|R18LSC10000|{ne}|{ENVB} W_VID_RES={res} W_VIDREPLAY={sp}|--checkpoint model_10000.pt --enable_cameras|dep|0|VID")
    job("n", [clip(g[i], i) for i in ("N1_straight", "N2_turn", "N3_diagonal")])
    job("k", [clip(g[i], i) for i in ("K1", "K2", "K3", "K4")])
    job("d", [clip(g["DT"], "DT")])
    v1 = P2["V1_k3main"]; KF = [200, 260, 400, 600, 749]
    job("kf", [{"name": f"KF_{n}", "traj": f"{S}/traj/{n}s{v1['seed'][n]}_{v1['block']}.npz", "env": v1["env"], "t0": 150, "t1": 750, "dead": v1["dead"], "cam": v1["cam"],
                "png": KF, "out": f"{D}/raw/KF_{n}.mp4"} for n in ("phc", "msym", "lsc")])
    lsc3 = f"{S}/traj/lscs4_{v1['block']}.npz"; lsc0 = b0 + ".npz"; z3 = np.load(lsc3); z0 = np.load(lsc0)
    a3 = sorted(int(i) for i in z3["ids"] if z3["fgrp"][i] == v1["grp"]); a0 = sorted(int(i) for i in z0["ids"] if z0["fgrp"][i] == g0)
    robots = []; i3 = i0 = 0
    for j in range(48):
        if j % 4 == 1:
            robots.append({"traj": lsc3, "env": a3[i3], "dead": v1["dead"]}); i3 += 1
        else:
            robots.append({"traj": lsc0, "env": a0[i0]}); i0 += 1
    job("ov", [{"type": "scenevid", "name": "OV", "robots": robots, "cols": 8, "spacing": 3.0, "t0": 200, "t1": 450, "png": [300], "eye": [-10.0, -11.5, 8.5], "target": [0.3, -0.8, 0.0],
                "out": f"{D}/raw/OV.mp4"}], ne=48)
    job("h", [clip(g["K1"], "H1_k1", t0=396, t1=404, png=[400], cam=[1.2, -1.0 if g["K1"]["cam"][1] < 0 else 1.0, 0.7]),
              clip(g["N2_turn"], "H2_turn", t0=396, t1=404, png=[400], cam=[1.2, 1.0, 0.7]),
              {"name": "H3_v1side", "traj": lsc3, "env": v1["env"], "t0": 596, "t1": 604, "png": [600], "dead": v1["dead"], "cam": [0.25, 1.9, 0.45], "out": f"{D}/raw/H3_v1side.mp4"}], res="2400x1600")
    open(f"{D}/jobs_replay3.txt", "w").write("\n".join(lines) + "\n"); print("replay jobs", len(lines))


if __name__ == "__main__":
    {"plan3": cmd_plan3, "pick3": cmd_pick3}[sys.argv[1]](sys.argv[2])
