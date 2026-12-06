"""Capability-map job list generator (12-05). python cm_gen.py > cm_jobs.txt
Job line: prio|model|suite|tag|num_envs|ENV=V ...|extra CLI args
Actuator ids: 0-3 hip FL FR RL RR, 4-7 thigh, 8-11 calf, 12-15 wheel; leg L = {L, 4+L, 8+L}, its wheel 12+L.
Background randomisation in every run = the evaluation defaults of the earlier suites (added mass U[-1,3] kg, friction
x U[0.05,4.5], motor strength x U[0.8,1.2], joint bias U[-0.1,0.1], observation noise on, velocity command uniform in
+-1 m/s (vx, vy), heading target 0), except the quantity that a sweep fixes.
Also imported by cm_summ.py: axes() gives, per suite, rows (tag, env, args, sweep, dose); rows of one sweep are ordered
from mild to severe."""
import sys

LEGS = ["FL", "FR", "RL", "RR"]


def leg(L, wheel=False):
    return [L, 4 + L, 8 + L] + ([12 + L] if wheel else [])


def grp(groups):
    return "W_DMASK=grp:" + ";".join("+".join(str(a) for a in g) for g in groups)


def fixfric(f):
    return f"--friction_mult_min {f} --friction_mult_max {f}"


def fixmass(m):
    return f"--base_mass_min {m} --base_mass_max {m}"


def axes():
    S, tier = {}, {}

    def add(suite, t, rows):
        S[suite] = rows; tier[suite] = t
    # ---------------- A1 dead motors ----------------
    rows = [("k00", "", "", "k_all", 0)]
    rows += [(f"k{k:02d}", f"W_DMASK=rand:{k}:all", "", "k_all", k) for k in (1, 2, 3, 4, 6, 8, 10, 12, 16)]
    add("A1_dead_k", 1, rows)
    rows = [(f"wheels_k{k}", f"W_DMASK=rand:{k}:wheels", "", "k_wheels", k) for k in (1, 2, 3, 4)]
    rows += [(f"legs_k{k:02d}", f"W_DMASK=rand:{k}:legs", "", "k_legs", k) for k in (1, 2, 3, 4, 6, 8, 12)]
    rows += [("leg3", grp([leg(L) for L in range(4)]), "", "struct", 3),
             ("leg3w", grp([leg(L, True) for L in range(4)]), "", "struct", 4),
             ("2legs_diag", grp([leg(0) + leg(3), leg(1) + leg(2)]), "", "struct", 6),
             ("2legs_side", grp([leg(0) + leg(2), leg(1) + leg(3)]), "", "struct", 6),
             ("2legs_axle", grp([leg(0) + leg(1), leg(2) + leg(3)]), "", "struct", 6)]
    add("A1_dead_struct", 1, rows)
    rows = [(f"k{k:02d}_on300", f"W_DMASK=rand:{k}:all W_ONSET=300", "", "k_all_on300", k) for k in (1, 2, 3, 4, 6)]
    rows += [("2legs_diag_w", grp([leg(0, True) + leg(3, True), leg(1, True) + leg(2, True)]), "", "struct_w", 8),
             ("2legs_side_w", grp([leg(0, True) + leg(2, True), leg(1, True) + leg(3, True)]), "", "struct_w", 8)]
    add("A1_dead_more", 2, rows)
    # ---------------- A2 weak ----------------
    rows = [(f"all{int(round(s * 100)):03d}", "", f"--motor_strength_mult_min {s} --motor_strength_mult_max {s}", "all_strength", s)
            for s in (1.0, 0.8, 0.6, 0.5, 0.4, 0.3, 0.2, 0.15, 0.1)]
    add("A2_weak_all", 1, rows)
    rows = [(f"one{int(round(s * 100)):03d}", f"W_FAULT=weak:{s}", "", "one_strength", s) for s in (0.5, 0.3, 0.2, 0.1, 0.05)]
    add("A2_weak_one", 1, rows)   # one actuator per env (W_SET all); by_kind gives the per-joint-type curve; strength 0 = A1 k01
    # ---------------- A3 hard lock (onset 300 = mid-episode) ----------------
    rows = [(f"k{k}", f"W_DMASK=rand:{k}:all W_MFAULT=hardlock W_ONSET=300", "", "lock_all", k) for k in (1, 2, 4, 6)]
    for typ in ("hip", "thigh", "calf", "wheel"):
        rows += [(f"{typ}_k{k}", f"W_DMASK=rand:{k}:{typ} W_MFAULT=hardlock W_ONSET=300", "", f"lock_{typ}", k) for k in (1, 2, 4)]
    add("A3_hardlock", 2, rows)
    # ---------------- A4 control imperfections ----------------
    rows = [(f"delay{d}", f"W_ADELAY={d}", "", "delay_steps", d) for d in (1, 2, 3, 4, 6)]
    rows += [(f"kp{int(s * 100):03d}", "", f"--motor_Kp {25 * s}", "kp_low", s) for s in (0.75, 0.5, 0.25)]
    rows += [(f"kp{int(s * 100):03d}", "", f"--motor_Kp {25 * s}", "kp_high", s) for s in (1.5, 2.0)]
    rows += [(f"kd{int(s * 100):03d}", "", f"--motor_Kd {0.5 * s}", "kd_low", s) for s in (0.5, 0.25)]
    rows += [(f"kd{int(s * 100):03d}", "", f"--motor_Kd {0.5 * s}", "kd_high", s) for s in (2.0, 4.0)]
    rows += [(f"tlim{int(s * 100):03d}", f"W_TLIM={s}", "", "torque_limit", s) for s in (0.75, 0.5, 0.35, 0.25, 0.15)]
    rows += [(f"anoise{int(s * 100):03d}", f"W_ANOISE={s}", "", "action_noise", s) for s in (0.1, 0.2, 0.5, 1.0, 2.0)]
    rows += [(f"obsnoise{k:02d}", f"W_OBSNOISE={k}", "", "obs_noise_x", k) for k in (2, 5, 10, 20)]
    rows += [(f"gbias_roll{d:02d}", f"W_GBIAS={d},0", "", "gbias_roll_deg", d) for d in (5, 10, 20, 30)]
    rows += [(f"gbias_pitch{d:02d}", f"W_GBIAS=0,{d}", "", "gbias_pitch_deg", d) for d in (5, 10, 20)]
    rows += [(f"enc{int(d * 100):03d}", f"W_ENCOFF={d} W_SET=legs", "", "encoder_rad", d) for d in (0.1, 0.2, 0.3, 0.5)]
    add("A4_control", 2, rows)
    # ---------------- B1 payload ----------------
    rows = [(f"m{m + 3:02d}", "", fixmass(m), "payload_kg", m) for m in (-3, 0, 3, 6, 9, 12, 15, 20)]   # tag = kg + 3
    for nm, off in (("front", "0.2,0,0"), ("rear", "-0.2,0,0"), ("left", "0,0.1,0"), ("high", "0,0,0.15")):
        rows += [(f"off{m:02d}_{nm}", f"W_PAYLOAD_OFF={off}", fixmass(m), f"payload_{nm}", m) for m in (6, 12)]
    add("B1_payload", 1, rows)
    # ---------------- B2 friction ----------------
    rows = [(f"f{int(f * 100):03d}", "", fixfric(f), "friction_all", f) for f in (1.5, 1.0, 0.7, 0.5, 0.3, 0.2, 0.1, 0.06, 0.03)]
    rows += [(f"left{int(f * 100):03d}", f"W_FRICSIDE=L:{f}", fixfric(1.0), "friction_left", f) for f in (1.0, 0.3, 0.1, 0.03)]
    add("B2_friction", 1, rows)
    # ---------------- B3 terrain ----------------
    rows = [(f"rough{c:02d}", "", f"--terrain_roughness_cm {c}", "rough_cm", c) for c in (2, 5, 8, 12)]
    rows += [(f"slope_up{d:02d}", "", f"--terrain_slope_degrees {d}", "slope_up_deg", d) for d in (10, 20, 30)]
    # -10 deg crashes Isaac Sim at simulation start (malloc(): invalid size, SIGABRT, every model, 12-06); use -12 instead
    rows += [(f"slope_dn{d:02d}", "", f"--terrain_slope_degrees -{d}", "slope_down_deg", d) for d in (12, 20, 30)]
    rows += [(f"stairs_up{int(h * 100):02d}", f"W_TERRAIN=stairs_up:{h}", "", "stairs_up_m", h) for h in (0.05, 0.10, 0.15)]
    rows += [(f"stairs_dn{int(h * 100):02d}", f"W_TERRAIN=stairs_down:{h}", "", "stairs_down_m", h) for h in (0.05, 0.10, 0.15)]
    rows += [(f"obst{int(h * 100):02d}", f"W_TERRAIN=obst:{h}", "", "obstacle_m", h) for h in (0.05, 0.10, 0.15)]
    add("B3_terrain", 2, rows)
    # ---------------- C1 impulsive push at 6 s (velocity kick in the yaw frame) ----------------
    rows = []
    for nm, vec in (("fore", (1, 0, 0)), ("aft", (-1, 0, 0)), ("lat", (0, 1, 0))):
        rows += [(f"{nm}{int(v * 10):02d}", f"W_PUSH=300:{vec[0] * v},{vec[1] * v},0", "", f"push_{nm}_mps", v) for v in (0.5, 1.0, 2.0, 3.0, 4.0)]
    rows += [(f"yaw{int(v):02d}", f"W_PUSH=300:0,0,{v}", "", "push_yaw_radps", v) for v in (3, 6, 10)]
    add("C1_push", 1, rows)
    # ---------------- C2 / C3 constant wrench in the base frame ----------------
    rows = [(f"fx{f:03d}", f"W_BWRENCH={f},0,0,0,0,0", "", "force_fore_N", f) for f in (20, 40, 60, 80)]
    rows += [(f"fy{f:03d}", f"W_BWRENCH=0,{f},0,0,0,0", "", "force_lat_N", f) for f in (20, 40, 60, 80)]
    rows += [(f"fzdn{f:03d}", f"W_BWRENCH=0,0,-{f},0,0,0", "", "force_down_N", f) for f in (50, 100, 150, 200)]
    rows += [(f"fzup{f:03d}", f"W_BWRENCH=0,0,{f},0,0,0", "", "force_up_N", f) for f in (50, 100, 150)]
    add("C2_force", 2, rows)
    rows = [(f"t{ax}{f:02d}", f"W_BWRENCH=0,0,0,{f if ax == 'x' else 0},{f if ax == 'y' else 0},{f if ax == 'z' else 0}", "",
             f"torque_{ax}_Nm", f) for ax in "xyz" for f in (5, 10, 20)]
    add("C3_torque", 2, rows)
    # ---------------- D1 recovery (no base-contact termination) ----------------
    rows = [("noterm", "W_NOTERM=1", "", "roll_deg", 0)]
    rows += [(f"roll{d:03d}", f"W_NOTERM=1 W_INIT=roll:{d}", "", "roll_deg", d) for d in (15, 30, 60, 90, 135, 180)]
    rows += [(f"pitch{d:03d}", f"W_NOTERM=1 W_INIT=pitch:{d}", "", "pitch_deg", d) for d in (15, 30, 60, 90)]
    rows += [(f"drop{int(h * 100):03d}", f"W_NOTERM=1 W_INIT=dz:{h}", "", "drop_m", h) for h in (0.3, 0.6, 1.0)]
    rows += [("vx2", "W_NOTERM=1 W_INIT=vx:2.0,vy:0", "", "init_vx_mps", 2.0), ("vx4", "W_NOTERM=1 W_INIT=vx:4.0,vy:0", "", "init_vx_mps", 4.0),
             ("vy2", "W_NOTERM=1 W_INIT=vx:0,vy:2.0", "", "init_vy_mps", 2.0)]
    add("D1_recovery", 1, rows)
    # ---------------- commands (heading control off, fixed command for all envs) ----------------
    rows = [("stand", "W_CMDSET=0,0,0", "", "cmd_vx", 0.0)]
    rows += [(f"vx{int(v * 10):02d}", f"W_CMDSET={v},0,0", "", "cmd_vx", v) for v in (0.5, 1.0, 1.5, 2.0)]
    rows += [(f"vy{int(v * 10):02d}", f"W_CMDSET=0,{v},0", "", "cmd_vy", v) for v in (0.5, 1.0, 1.5, 2.0)]
    rows += [(f"wz{int(v * 10):02d}", f"W_CMDSET=0,0,{v}", "", "cmd_wz", v) for v in (0.5, 1.0, 2.0, 3.0)]
    rows += [("vx10vy10wz10", "W_CMDSET=1,1,1", "", "cmd_combo", 1), ("vx20wz20", "W_CMDSET=2,0,2", "", "cmd_combo", 2),
             ("rev_vx10", "W_CMDSET=1,0,0 W_CMDREV=500", "", "cmd_reverse", 1), ("rev_vy10", "W_CMDSET=0,1,0 W_CMDREV=500", "", "cmd_reverse", 2)]
    add("E_command", 2, rows)
    # ---------------- combinations ----------------
    rows = []
    for f in (0.3, 0.1):
        rows += [(f"k{k}_f{int(f * 100):03d}", f"W_DMASK=rand:{k}:all", fixfric(f), f"k_x_friction{f}", k) for k in (1, 2, 3)]
    rows += [(f"k1_m{m:02d}", "W_DMASK=rand:1:all", fixmass(m), "k1_x_payload_kg", m) for m in (6, 12)]
    rows += [(f"k1_push_lat{int(v * 10):02d}", f"W_DMASK=rand:1:all W_PUSH=300:0,{v},0", "", "k1_x_push_lat_mps", v) for v in (1.0, 2.0)]
    rows += [(f"k1_push_fore{int(v * 10):02d}", f"W_DMASK=rand:1:all W_PUSH=300:{v},0,0", "", "k1_x_push_fore_mps", v) for v in (1.0, 2.0)]
    add("F_combo", 2, rows)
    return S, tier


ORDER1 = ["A1_dead_k", "A2_weak_all", "B2_friction", "B1_payload", "C1_push", "D1_recovery", "A1_dead_struct", "A2_weak_one"]
FIRST = ["M0", "M1", "M2s1"]
# 12-06 queue order (lead's instruction): new baselines / second seeds and the not-yet-mapped main models come right
# after the first three models' priority sweeps; then the remaining axes for all main models; then the extra seeds.
NEWMAIN = ["RRL", "CRL", "M3", "M4s1"]          # main models without any data yet (RRL / CRL still to be trained)
NEWSEED = ["M0s2", "M1s2"]                        # second seeds trained in the chain
EXTRA = ["M2s2", "M2s4", "M4s2"]                  # extra seeds of fault-trained models
MAIN = FIRST + NEWMAIN


def main():
    S, tier = axes()
    order2 = [s for s in S if tier[s] == 2]
    out = []
    for s in ORDER1:                      # P1) priority axes on M0 / M1 / M2s1, axis-major
        out += [(1, m, s, r) for m in FIRST for r in S[s]]
    for s in ORDER1:                      # P2) priority axes on RRL / CRL / M3 / M4s1 / M0s2 / M1s2 (jobs of a model wait
        out += [(2, m, s, r) for m in NEWMAIN + NEWSEED for r in S[s]]   # until its checkpoint exists)
    for s in order2:                      # P3) remaining axes + combinations on all main models
        out += [(3, m, s, r) for m in MAIN for r in S[s]]
    for s in ORDER1:                      # P4) priority axes on the extra seeds of the fault-trained models
        out += [(4, m, s, r) for m in EXTRA for r in S[s]]
    for s in order2:                      # P5) filler: remaining axes on all extra seeds
        out += [(5, m, s, r) for m in EXTRA + NEWSEED for r in S[s]]
    print("# generated by cm_gen.py; prio|model|suite|tag|num_envs|env|args")
    for p, m, s, (tag, env, args, _sw, _d) in out:
        print(f"{p}|{m}|{s}|{tag}|{2048 if m in MAIN else 1024}|{env}|{args}")
    print(f"# {len(out)} jobs", file=sys.stderr)


if __name__ == "__main__":
    main()
