"""12-07 cause analysis: generate scripts/cmap/ca_jobs.txt and results/ca/groups_B2.json.
B2 (dead motors, main table): one fixed set of fault configurations shared by every model (W_DMASK=grp:..., env i gets group i % G),
onset 5 s (step 250), 4096 robots, 20 s, unified fall rule (base/hip/thigh/head contact) + upright at 19.96 s.
Actuator ids: 0-3 hip FL FR RL RR, 4-7 thigh, 8-11 calf, 12-15 wheel (same order in w_eval / rl_eval).
Usage: python ca_gen.py <out_jobs> <out_groups_json>"""
import itertools
import json
import random
import sys

LEGS = ["FL", "FR", "RL", "RR"]
KIND = ["hip", "thigh", "calf", "wheel"]
aid = lambda kind, leg: KIND.index(kind) * 4 + leg   # noqa: E731
groups, cls = [], []


def add(g, c, rep=1):
    for _ in range(rep):
        groups.append(g); cls.append(c)


for _ in range(16):
    add([], "none")
for k in KIND:                                   # single: every actuator twice
    for L in range(4):
        add([aid(k, L)], "1_" + k, 2)
for L in range(4):                               # same leg
    for a, b in (("hip", "thigh"), ("hip", "calf"), ("thigh", "calf")):
        add([aid(a, L), aid(b, L)], "2_sameleg_joints")
    for a in ("hip", "thigh", "calf"):
        add([aid(a, L), aid("wheel", L)], "2_sameleg_joint+wheel")
for k in ("hip", "thigh", "calf"):
    for L1, L2 in ((0, 3), (1, 2)):
        add([aid(k, L1), aid(k, L2)], "2_diagonal")
    for L1, L2 in ((0, 1), (2, 3)):
        add([aid(k, L1), aid(k, L2)], "2_mirrored")
    for L1, L2 in ((0, 2), (1, 3)):
        add([aid(k, L1), aid(k, L2)], "2_sameside")
for L1, L2 in itertools.combinations(range(4), 2):
    add([aid("wheel", L1), aid("wheel", L2)], "2_two_wheels")
rng = random.Random(7)
for k, c in ((3, "3_random"), (4, "4_random")):
    for _ in range(32):
        add(sorted(rng.sample(range(16), k)), c)
G = len(groups)
grp = "grp:" + ";".join("+".join(str(x) for x in g) for g in groups)
names = [f"{KIND[a // 4]}_{LEGS[a % 4]}" for a in range(16)]
json.dump({"groups": groups, "class": cls, "G": G, "actuators": names}, open(sys.argv[2], "w"))

B2 = f"W_DMASK={grp} W_ONSET=250 W_MASK_SEED=11"
NE = 4096
k1_modes = "gram,zero,full,gram+deadleg0,gram+legs0,gram+legs0w0,fb_def,fb_crouch"
J = [
    f"B2_M1|ca|M1|{NE}|{B2} W_CA_TS=1 W_CA_TSK=10 W_CA_TSMODES=gram||{k1_modes}",
    f"B2_RLf1|rl|RLf1|{NE}|{B2}||gram",
    f"B2_M2s1|ca|M2s1|{NE}|{B2}||gram,full",
    f"B2_M4s1|ca|M4s1|{NE}|{B2}||gram,full",
    f"B2_M0|ca|M0|{NE}|{B2}||gram",
    f"B2_RLf1_deadleg0|rl|RLf1|{NE}|{B2} W_ACTOV=deadleg0||gram",
    f"B2_RLf1_legs0|rl|RLf1|{NE}|{B2} W_ACTOV=legs0||gram",
    f"B2_M2s2|ca|M2s2|{NE}|{B2}||gram,full",
    f"B2_M4s2|ca|M4s2|{NE}|{B2}||gram,full",
    f"B2_M2s4|ca|M2s4|{NE}|{B2}||gram,full",
    f"B2_M1s2|ca|M1s2|{NE}|{B2}||gram,zero,full",
    f"B2_M3|ca|M3|{NE}|{B2}||gram",
    f"B2_M0s2|ca|M0s2|{NE}|{B2}||gram",
    f"B2_RLf1_legs0w0|rl|RLf1|{NE}|{B2} W_ACTOV=legs0w0||gram",
]
# ---- B3 (gate): paired gram / zero / gram2 (re-run = noise floor of per-robot pairing), K1 s1, 1024 robots.
# Disturbances start at 5-6 s where possible (W_*_ON); W_CA_WIN = start of the 0-1 s signal window.
FR1 = "--friction_mult_min 1.0 --friction_mult_max 1.0"
B3 = [("nominal", "W_CA_WIN=250", ""),
      ("wheels_k2", "W_DMASK=rand:2:wheels W_ONSET=250 W_CA_WIN=250", ""), ("wheels_k3", "W_DMASK=rand:3:wheels W_ONSET=250 W_CA_WIN=250", ""),
      ("wheels_k4", "W_DMASK=rand:4:wheels W_ONSET=250 W_CA_WIN=250", ""),
      ("hl_k6", "W_DMASK=rand:6:all W_MFAULT=hardlock W_ONSET=300 W_CA_WIN=300", ""),
      ("hl_hip_k4", "W_DMASK=rand:4:hip W_MFAULT=hardlock W_ONSET=300 W_CA_WIN=300", ""),
      ("hl_wheel_k2", "W_DMASK=rand:2:wheel W_MFAULT=hardlock W_ONSET=300 W_CA_WIN=300", ""),
      ("hl_wheel_k4", "W_DMASK=rand:4:wheel W_MFAULT=hardlock W_ONSET=300 W_CA_WIN=300", ""),
      ("anoise200", "W_ANOISE=2.0 W_ANOISE_ON=250 W_CA_WIN=250", ""), ("obsnoise10", "W_OBSNOISE=10 W_CA_WIN=50", ""),
      ("gbias_roll20", "W_GBIAS=20,0 W_GBIAS_ON=250 W_CA_WIN=250", ""), ("left003", "W_FRICSIDE=L:0.03 W_CA_WIN=50", FR1),
      ("push_lat30", "W_PUSH=300:0.0,3.0,0 W_CA_WIN=300", ""), ("push_lat40", "W_PUSH=300:0.0,4.0,0 W_CA_WIN=300", ""),
      ("fx060", "W_BWRENCH=60,0,0,0,0,0 W_BWR_ON=250 W_CA_WIN=250", ""), ("fy040", "W_BWRENCH=0,40,0,0,0,0 W_BWR_ON=250 W_CA_WIN=250", ""),
      ("fy060", "W_BWRENCH=0,60,0,0,0,0 W_BWR_ON=250 W_CA_WIN=250", ""), ("fzup150", "W_BWRENCH=0,0,150,0,0,0 W_BWR_ON=250 W_CA_WIN=250", ""),
      ("tx20", "W_BWRENCH=0,0,0,20,0,0 W_BWR_ON=250 W_CA_WIN=250", ""),
      # reverse direction on seed 1 (gram better than zero)
      ("delay3", "W_ADELAY=3 W_CA_WIN=50", ""), ("fx080", "W_BWRENCH=80,0,0,0,0,0 W_BWR_ON=250 W_CA_WIN=250", ""),
      ("cmd_wz10", "W_CMDSET=0,0,1.0 W_CA_WIN=50", ""), ("mass12", "W_CA_WIN=50", "--base_mass_min 12 --base_mass_max 12")]
for tag, env, args in B3:
    J.append(f"B3_{tag}|ca|M1|1024|{env}|{args}|gram,zero,gram2")
# ---- B1 (turning), reduced: (i) training command distribution, (ii)-(iv) z vs teacher, alpha, zero mode on a (vx, wz) grid
HD = "--target_heading_min -3.14159 --target_heading_max 3.14159 --resample_time_min 10 --resample_time_max 10 --rel_standing_envs 0.02"
GRID = ";".join(f"{vx},0,{wz}" for vx in (0, 1) for wz in (0, 0.5, 1.0, 1.5))
J.append(f"B1_traincmd|ca|M1|1024|W_CA_TS=1 W_CA_TSK=5 W_CA_TSMODES=all|{HD}|gram,full")
J.append(f"B1_grid|ca|M1|2048|W_CMDCELLS={GRID} W_CA_TS=1 W_CA_TSK=5 W_CA_TSMODES=gram,full||gram,zero,full,a1")
J.append(f"B1_grid_s2|ca|M1s2|2048|W_CMDCELLS={GRID} W_CA_TS=1 W_CA_TSK=5 W_CA_TSMODES=gram,full||gram,zero,full,a1")
J.append("B1_po|ca|M1|1536|W_CMDCELLS=0,0,1.0;0,0,1.5;1,0,1.0||gram,full," + ",".join(f"po:{i}" for i in range(8)))
open(sys.argv[1], "w").write("\n".join(J) + "\n")
print("groups", G, {c: cls.count(c) for c in sorted(set(cls))}, "jobs", len(J))
