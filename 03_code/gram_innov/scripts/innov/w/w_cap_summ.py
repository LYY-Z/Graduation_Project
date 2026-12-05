"""Capability map summary (W_CMDGRID runs, 12-05): python w_cap_summ.py <results/w/NAME> [--mode gram] [--lookup ref:tag1,tag2;ref2:tag3]
Per scenario: 5x6 grids (rows vx, cols vy) of survival and progress ratio.
progress = whole-episode mean of (v_xy . unit command) / |command|, a fall counts as zero velocity for the rest of the episode
(= sum_prog / episode time / |c|).
Lookup-table regret: a symmetric vy limit L in {grid |vy| values} maps command (vx, vy) to the grid cell (vx, sign(vy)*min(|vy|, L));
its outcome is read from that cell (survival; velocity projected onto the ORIGINAL command direction / |original|).
Best L per condition maximises the mean progress over all 30 commands. Regret = loss when the limit chosen on the reference
condition is used instead."""
import glob, json, os, sys
import numpy as np

d = sys.argv[1]
mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "gram"
lookup = sys.argv[sys.argv.index("--lookup") + 1] if "--lookup" in sys.argv else ""
EP = 20.0  # episode seconds (1000 steps * 0.02)


def load(tag):
    z = np.load(f"{d}/{tag}.npz"); j = json.load(open(f"{d}/{tag}.json"))
    g = z["grid_cmd"]; vxs = sorted(set(g[:, 0].round(3))); vys = sorted(set(g[:, 1].round(3)))
    T = EP - j["onset"] * 0.02
    surv = z[mode + "_surv"]; c = np.linalg.norm(g, axis=1)
    prog = z[mode + "_sum_prog"] / T / c
    vfull = z[mode + "_vel"][:, :2] * z[mode + "_steps"][:, None] / (T / 0.02)   # mean velocity over the episode, 0 after a fall
    S = np.zeros((len(vxs), len(vys))); P = S.copy(); N = S.copy(); V = np.zeros((len(vxs), len(vys), 2))
    for a, vx in enumerate(vxs):
        for b, vy in enumerate(vys):
            m = (np.abs(g[:, 0] - vx) < 1e-3) & (np.abs(g[:, 1] - vy) < 1e-3)
            S[a, b] = surv[m].mean(); P[a, b] = prog[m].mean(); N[a, b] = m.sum(); V[a, b] = vfull[m].mean(0)
    out = {"S": S, "P": P, "N": N, "V": V, "vxs": vxs, "vys": vys}
    if mode + "_lat_var" in z:
        out["lat_var"] = z[mode + "_lat_var"]; out["lat_mean"] = z[mode + "_lat_mean"]; out["lat_cnt"] = z[mode + "_lat_cnt"]
    return out


def grid_txt(r, key, fmt="{:.2f}"):
    s = "| vx \\ vy | " + " | ".join(f"{v:+.1f}" for v in r["vys"]) + " |\n|---|" + "---|" * len(r["vys"]) + "\n"
    for a, vx in enumerate(r["vxs"]):
        s += f"| {vx:+.1f} | " + " | ".join(fmt.format(x) for x in r[key][a]) + " |\n"
    return s


def limit_eval(r, L, side=0):
    """side 0: symmetric limit; +1 / -1: limit only commands with vy of that sign (one-sided)."""
    vys = np.array(r["vys"]); S = []; P = []
    for a, vx in enumerate(r["vxs"]):
        for b, vy in enumerate(vys):
            ty = np.sign(vy) * min(abs(vy), L) if (side == 0 or np.sign(vy) == side) else vy
            b2 = int(np.argmin(np.abs(vys - ty)))
            u = np.array([vx, vy]); S.append(r["S"][a, b2]); P.append(r["V"][a, b2] @ u / np.dot(u, u))
    return float(np.mean(S)), float(np.mean(P))


tags = [os.path.basename(f)[:-5] for f in sorted(glob.glob(f"{d}/*.json"))]
R = {t: load(t) for t in tags}
LIMS = sorted(set(abs(v) for v in R[tags[0]]["vys"]))
best = {}
for t in tags:
    r = R[t]
    print(f"### {t}  (survival {np.mean(r['S']):.3f}, progress {np.mean(r['P']):.3f}, envs/cell {int(r['N'].min())}-{int(r['N'].max())})")
    print("survival\n" + grid_txt(r, "S")); print("progress\n" + grid_txt(r, "P"))
    ev = {L: limit_eval(r, L) for L in LIMS}
    best[t] = max(LIMS, key=lambda L: ev[L][1])
    print("vy limit -> (mean survival, mean progress vs original):", {L: tuple(round(x, 3) for x in v) for L, v in ev.items()}, "best", best[t])
    for sd in (1, -1):
        print(f"  one-sided limit on vy{'>0' if sd > 0 else '<0'} only:", {L: tuple(round(x, 3) for x in limit_eval(r, L, sd)) for L in LIMS})
    feas = [L for L in LIMS if ev[L][0] >= 0.95]
    print("  largest symmetric limit with mean survival >= 0.95:", max(feas) if feas else None)
    if "lat_var" in r:
        ok = r["lat_cnt"] > 0
        print(f"latent: epinet var mean {r['lat_var'][ok].mean():.4f} (p10 {np.percentile(r['lat_var'][ok], 10):.4f}, p90 {np.percentile(r['lat_var'][ok], 90):.4f}); "
              f"latent-mean centroid norm {np.linalg.norm(r['lat_mean'][ok].mean(0)):.3f}, within-spread {np.linalg.norm(r['lat_mean'][ok].std(0)):.3f}")
    print()
if lookup:
    print("### lookup-table regret (limit chosen on reference condition vs best for the actual condition)")
    print("| condition | reference | L_ref | L_best | surv@L_ref | surv@L_best | prog@L_ref | prog@L_best | no limit surv/prog |")
    print("|---|---|---|---|---|---|---|---|---|")
    for grp in lookup.split(";"):
        ref, ts = grp.split(":")
        for t in ts.split(","):
            if t not in R:
                continue
            a = limit_eval(R[t], best[ref]); b = limit_eval(R[t], best[t]); c = limit_eval(R[t], max(LIMS))
            print(f"| {t} | {ref} | {best[ref]} | {best[t]} | {a[0]:.3f} | {b[0]:.3f} | {a[1]:.3f} | {b[1]:.3f} | {c[0]:.3f}/{c[1]:.3f} |")
# latent separation between conditions
lt = [t for t in tags if "lat_mean" in R[t]]
if len(lt) > 1:
    print("\n### latent centroid distances (rows/cols = conditions), diag = within-condition spread")
    C = {t: R[t]["lat_mean"][R[t]["lat_cnt"] > 0] for t in lt}
    print("| | " + " | ".join(lt) + " |\n|---|" + "---|" * len(lt))
    for a in lt:
        print(f"| {a} | " + " | ".join(f"{np.linalg.norm(C[a].std(0)):.2f}" if a == b else f"{np.linalg.norm(C[a].mean(0) - C[b].mean(0)):.2f}" for b in lt) + " |")
