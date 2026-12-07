"""12-07: tables of the dead-motor investigation (results/cmap_diag/*.json) -> markdown on stdout."""
import glob
import json
import os
import sys

D = sys.argv[1] if len(sys.argv) > 1 else "/data3/robotic_dog/lyy_ws/gram_innov/results/cmap_diag"
R = {}
for f in sorted(glob.glob(f"{D}/*.json")):
    lab = os.path.basename(f)[:-5]
    try:
        R[lab] = json.load(open(f))["modes"]["gram"]
    except Exception as ex:
        print("skip", lab, ex)
f2 = lambda x: "—" if x is None else f"{x:.2f}"
f3 = lambda x: "—" if x is None else f"{x:.3f}"

print("## 1. survival under both fall rules (1024 robots, onset 5 s, same masks)\n")
print("| config | K1 (our rule: base/hip/thigh/head) | K2 strict (same rule) | K2 robot_lab-eval rule (base only) |")
print("|---|---|---|---|")
for c in ["k00_zeroact", "k01", "k02", "k04", "k08", "k16", "hip1", "thigh1", "calf1", "wheel1", "k04_zeroact", "k16_zeroact"]:
    k1 = R.get(f"K1_{c}"); ks = R.get(f"K2_{c}_strict"); kb = R.get(f"K2_{c}_base")
    s = lambda m: f2(m["survival_rate"]) if m else "—"
    print(f"| {c} | {s(k1)} | {s(ks)} | {s(kb)} |")

print("\n## 2. what the 'survivors' look like at 19.96 s\n")
print("| run | survival | survivors: mean base height m | share < 0.20 m | share < 0.25 m | share with any non-wheel body on the ground | bodies touching (share of survivors) |")
print("|---|---|---|---|---|---|---|")
for lab, m in R.items():
    e = m.get("diag", {}).get("end_survivors", {})
    tb = ", ".join(f"{k} {v}" for k, v in list(e.get("touching_bodies", {}).items())[:4])
    print(f"| {lab} | {f2(m['survival_rate'])} | {f3(e.get('h_mean'))} | {f2(e.get('frac_h<0.20'))} | {f2(e.get('frac_h<0.25'))} | "
          f"{f2(e.get('frac_any_nonwheel_contact'))} | {tb} |")

print("\n## 3. injection check: PhysX projected joint force (N·m) on dead vs healthy joints, t = 5.2–6.2 s; sag of dead joints at 6 s\n")
print("| run | hip dead / healthy | thigh dead / healthy | calf dead / healthy | wheel dead / healthy | sag hip / thigh / calf rad | dead leg joints at a limit (hip / thigh / calf) | dead vs healthy wheel speed rad/s |")
print("|---|---|---|---|---|---|---|---|")
for lab, m in R.items():
    dg = m.get("diag", {}); pf = dg.get("physx_force_t+10..60", {}); sg = dg.get("sag_t+50", {})
    if not sg:
        continue
    pp = lambda k: f"{f2(pf.get(k + '_dead'))} / {f2(pf.get(k + '_healthy'))}"
    sgv = lambda k: f2(sg.get(k, {}).get("sag_rad")) if k in sg else "—"
    lim = lambda k: f2(sg.get(k, {}).get("frac_at_limit")) if k in sg else "—"
    print(f"| {lab} | {pp('hip')} | {pp('thigh')} | {pp('calf')} | {pp('wheel')} | {sgv('hip')} / {sgv('thigh')} / {sgv('calf')} | "
          f"{lim('hip')} / {lim('thigh')} / {lim('calf')} | {f2(sg.get('wheel_speed_dead'))} / {f2(sg.get('wheel_speed_healthy'))} |")
    if dg.get("physx_force_error"):
        print(f"| {lab} physx error | {dg['physx_force_error']} |||||||")

print("\n## 4. posture and static load before the fault (t = 4.98 s, no fault yet)\n")
print("| run | base height m | hip q / default | thigh q / default | calf q / default | |tau| hip / thigh / calf (Isaac estimate) | |tau| hip / thigh / calf (PhysX) |")
print("|---|---|---|---|---|---|---|")
for lab in [l for l in R if l.endswith("k04") or l.endswith("k04_strict")]:
    p = R[lab].get("diag", {}).get("pre", {})
    if not p:
        continue
    q = lambda k: f"{f2(p[k]['q'])} / {f2(p[k]['q_default'])}"
    print(f"| {lab} | {f3(p.get('base_h'))} | {q('hip')} | {q('thigh')} | {q('calf')} | "
          f"{f2(p['hip']['tau_applied'])} / {f2(p['thigh']['tau_applied'])} / {f2(p['calf']['tau_applied'])} | "
          f"{f2(p['hip']['tau_physx'])} / {f2(p['thigh']['tau_physx'])} / {f2(p['calf']['tau_physx'])} |")
