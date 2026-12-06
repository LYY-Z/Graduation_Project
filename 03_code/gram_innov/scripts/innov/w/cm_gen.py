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
    # ---------------- 12-07: axes from the student's hands-on impressions (tier 3) ----------------
    # G1 walk while turning / diagonal: fixed commands, per-component tracking error, roll/pitch oscillation, power
    #   (question: is GRAM worse at vx+wz than at pure vx / pure wz, and is diagonal really easy? -> decides whether
    #    candidate 7 'turning' is a GRAM-specific weakness worth keeping, or a training-command artefact)
    rows = [(f"vx{int(v * 10):02d}", f"W_CMDSET={v},0,0", "", "pure_vx", v) for v in (0.5, 1.0, 1.5)]
    rows += [(f"wz{int(v * 10):02d}", f"W_CMDSET=0,0,{v}", "", "pure_wz", v) for v in (0.5, 1.0, 1.5)]
    for vx in (0.5, 1.0, 1.5):
        rows += [(f"vx{int(vx * 10):02d}_wz{int(v * 10):02d}", f"W_CMDSET={vx},0,{v}", "", f"vx{int(vx * 10):02d}_x_wz", v) for v in (0.5, 1.0, 1.5)]
    rows += [(f"diag{int(v * 100):03d}", f"W_CMDSET={v},{v},0", "", "diag_vxy", v) for v in (0.35, 0.7, 1.06)]
    rows += [("diag070_wz10", "W_CMDSET=0.7,0.7,1.0", "", "diag_turn", 1.0)]
    add("G1_cmd_combo", 3, rows)
    # G1b command transitions and teleoperation-like random sequences (v2: task side was one constant command)
    ramp = ";".join(f"{250 + 25 * i}:{0.1 * i:.1f},0,0" for i in range(16))     # 0 -> 1.5 m/s in 8 s
    rows = [("start_vx10", "W_CMDSEQ=0:0,0,0;250:1,0,0", "", "transition", 1),
            ("step_vx05_15", "W_CMDSEQ=0:0.5,0,0;250:1.5,0,0", "", "transition", 2),
            ("brake_vx15_0", "W_CMDSEQ=0:1.5,0,0;250:0,0,0", "", "transition", 3),
            ("turn_on_vx10", "W_CMDSEQ=0:1,0,0;250:1,0,1", "", "transition", 4),
            ("side_switch", "W_CMDSEQ=0:0,0.6,0;250:0,-0.6,0;500:0,0.6,0;750:0,-0.6,0", "", "transition", 5),
            ("ramp_vx_0_15", "W_CMDSEQ=0:0,0,0;" + ramp, "", "transition", 6),
            ("teleop_2s", "W_CMDRAND=100", "", "teleop_period_s", 2), ("teleop_1s", "W_CMDRAND=50", "", "teleop_period_s", 1),
            ("teleop_05s", "W_CMDRAND=25", "", "teleop_period_s", 0.5)]
    add("G1b_cmd_transition", 3, rows)
    # G2 standing still for a long time (posture drift), with mild disturbances, and stopping after motion
    #   (question: does the standing posture degrade over 60-120 s, and is it GRAM-specific? -> decides whether
    #    'standing posture drift' is a real gap or a play-tool / single-robot impression)
    rows = [("stand120", "W_CMDSET=0,0,0 W_EPLEN=120 W_TSERIES=1", "", "stand", 0),
            ("stand60_push_lat05", "W_CMDSET=0,0,0 W_EPLEN=60 W_TSERIES=1 W_PUSH=1500:0,0.5,0", "", "stand_dist", 1),
            ("stand60_force_lat10", "W_CMDSET=0,0,0 W_EPLEN=60 W_TSERIES=1 W_BWRENCH=0,10,0,0,0,0", "", "stand_dist", 2),
            ("stand60_force_fore10", "W_CMDSET=0,0,0 W_EPLEN=60 W_TSERIES=1 W_BWRENCH=10,0,0,0,0,0", "", "stand_dist", 3),
            ("stop_after_vx10", "W_CMDSET=1,0,0 W_CMDSTOP=500 W_ONSET=500 W_EPLEN=60 W_TSERIES=1", "", "stop_after", 1),
            ("stop_after_turn", "W_CMDSET=0.5,0,1.0 W_CMDSTOP=500 W_ONSET=500 W_EPLEN=60 W_TSERIES=1", "", "stop_after", 2)]
    add("G2_standing", 3, rows)
    # G3 motor-off count, per configuration: 64 nested chains (env i -> chain i % 64), k = 1..8 motors off at 5 s
    #   (question: is 'more motors off can be better' real, for which configurations, and why (symmetry?) ->
    #    decides whether candidate 4 should be framed per configuration (which sets are survivable) rather than by count)
    rows = [(f"chain_k{k}", f"W_DMASK={chain_spec(k)} W_ONSET=250", "", "chain_k", k) for k in range(1, 9)]
    add("G3_motor_chain", 3, rows)
    # G4 disturbance x command (v2: every disturbance used to be tested under one default command)
    cmds = [("stand", "0,0,0"), ("vx10", "1,0,0"), ("wz10", "0,0,1"), ("vx10wz10", "1,0,1"), ("diag07", "0.7,0.7,0")]
    dists = [("flat40", "W_BWRENCH=0,40,0,0,0,0", ""), ("k1", "W_DMASK=rand:1:all", ""), ("f010", "", fixfric(0.1)),
             ("m09", "", fixmass(9)), ("plat20", "W_PUSH=250:0,2.0,0", "")]
    rows = []
    for dn, de, da in dists:
        rows += [(f"{dn}__{cn}", f"{de} W_CMDSET={cv}".strip(), da, f"{dn}_x_cmd", ci) for ci, (cn, cv) in enumerate(cmds)]
    add("G4_dist_x_cmd", 3, rows)
    # G5 disturbance removal: is the robot back to nominal after the force / fault ends? (10-20 s window vs nominal)
    rows = [("flat40_off10", "W_BWRENCH=0,40,0,0,0,0 W_DOFF=500", "", "removal", 1),
            ("flat60_off10", "W_BWRENCH=0,60,0,0,0,0 W_DOFF=500", "", "removal", 2),
            ("k1_5to10", "W_DMASK=rand:1:all W_ONSET=250 W_DOFF=500", "", "removal", 3),
            ("k2_5to10", "W_DMASK=rand:2:all W_ONSET=250 W_DOFF=500", "", "removal", 4)]
    add("G5_removal", 3, rows)
    # G6 random-scenario search (falsification): every env its own scenario; 4 x 2048 per model; clustered by cm_search.py
    rows = [(f"rs{k}", f"W_RANDSCEN={k} W_DMASK=mix:0.6,0.25,0.15 W_ONSET=250",
             "--base_mass_min -1 --base_mass_max 12 --friction_mult_min 0.05 --friction_mult_max 1.5", "search", k) for k in (1, 2, 3, 4)]
    add("G6_random_search", 3, rows)
    return S, tier


def chains():
    """64 orderings of the 16 actuators (fixed seed); configuration k of chain c = its first k actuators.
    0-31 random over all 16 | 32-39 leg joints only | 40-47 wheels first | 48-55 leg by leg (whole leg, then next) |
    56-63 mirror pairs (a joint, then the same joint on the other side)."""
    import random
    rg = random.Random(1207)
    C = []
    for _ in range(32):
        a = list(range(16)); rg.shuffle(a); C.append(a)
    for _ in range(8):
        a = list(range(12)); rg.shuffle(a); C.append(a + rg.sample(range(12, 16), 4))
    for _ in range(8):
        w = rg.sample(range(12, 16), 4); j = list(range(12)); rg.shuffle(j); C.append(w + j)
    for _ in range(8):
        lo = rg.sample(range(4), 4); a = []
        for L in lo:
            g = leg(L, True); rg.shuffle(g); a += g
        C.append(a)
    mir = {0: 1, 1: 0, 2: 3, 3: 2}
    for _ in range(8):
        a = []
        base = list(range(16)); rg.shuffle(base)
        for x in base:
            if x in a:
                continue
            L = x % 4; y = (x - L) + mir[L]
            a += [x, y]
        C.append(a)
    return C


CHAIN_KIND = ["random"] * 32 + ["legs_only"] * 8 + ["wheels_first"] * 8 + ["leg_by_leg"] * 8 + ["mirror_pairs"] * 8


def chain_spec(k):
    return "grp:" + ";".join("+".join(str(a) for a in c[:k]) for c in chains())


ORDER1 = ["A1_dead_k", "A2_weak_all", "B2_friction", "B1_payload", "C1_push", "D1_recovery", "A1_dead_struct", "A2_weak_one"]
FIRST = ["M0", "M1", "M2s1"]
# 12-06 15:00 refocus (student + lead): key subjects are GRAM as in the paper (M1, seeds 1-3) and the robot_lab Go2-W
# policy (separate script); our native DR policy (M0, seeds 1-3) is the controlled reference. RRL / CRL / fault-trained
# models (M2*, M3, M4*) get no more GPU time: their finished results stay, their unstarted jobs are dropped.
KEYSEEDS = [["M1", "M0"], ["M1s2", "M0s2"], ["M1s3", "M0s3"]]
NEWFIRST = ["M1", "M0", "M2s1"]   # 12-07: new tier-3 axes run first for seed 1 (+ M2s1 = the 'fault' model the student drove)
NE = {"G2_standing": 512, "G1_cmd_combo": 1024, "G1b_cmd_transition": 1024, "G4_dist_x_cmd": 1024, "G5_removal": 1024}   # 12-06 22:35: GPU budget
MAIN = ["M0", "M1", "M2s1", "RRL", "CRL", "M3", "M4s1"]   # still used by cm_summ.py for labels


def main():
    S, tier = axes()
    order2 = [s for s in S if tier[s] == 2]
    order3 = [s for s in S if tier[s] == 3]
    V2A = ["G6_random_search", "G1_cmd_combo", "G3_motor_chain", "G2_standing", "G4_dist_x_cmd", "G1b_cmd_transition", "G5_removal"]
    out = []
    # 12-07 order: (1) v2 axes for K1 and M0 seed 1 (random search first); (2) K1 seed 2 old axes (E1.1 needs them by morning);
    # (3) v2 axes for M2s1 (the 'fault' model the student drove) - impressions axes only; (4) M0 seed 2 old axes;
    # (5) v2 axes seed 2; (6) seed 3 everything (K1 first)
    out += [(1, m, s, r) for s in V2A for m in ("M1", "M0") for r in S[s]]
    e11 = [s for s in ORDER1 + order2 if s not in ("B3_terrain", "D1_recovery", "E_command")]   # E1.1 needs these first
    out += [(2, "M1s2", s, r) for s in e11 + [s for s in ORDER1 + order2 if s not in e11] for r in S[s]]
    out += [(2, "M2s1", s, r) for s in ("G1_cmd_combo", "G3_motor_chain", "G2_standing") for r in S[s]]
    out += [(2, "M0s2", s, r) for s in ORDER1 + order2 for r in S[s]]
    out += [(2, m, s, r) for s in V2A for m in ("M1s2", "M0s2") for r in S[s]]
    out += [(3, m, s, r) for m in ("M1s3", "M0s3") for s in ORDER1 + order2 + V2A for r in S[s]]
    out += [(1, m, s, r) for m in ("M1", "M0") for s in ORDER1 + order2 for r in S[s]]   # seed 1 old axes (done; kept for status)
    print("# generated by cm_gen.py; prio|model|suite|tag|num_envs|env|args")
    for p, m, s, (tag, env, args, _sw, _d) in out:
        print(f"{p}|{m}|{s}|{tag}|{NE.get(s, 2048)}|{env}|{args}")
    print(f"# {len(out)} jobs", file=sys.stderr)


if __name__ == "__main__":
    main()
