"""Capability-map evaluation of a robot_lab Go2-W policy (12-06, new file; robot_lab and our GRAM code are not modified).

Same job interface and the same output files / keys as gram_w/source/w_eval.py (results/cmap/<model>/<suite>/<tag>.json/.npz,
mode name "gram" = the policy itself), so cm_summ.py reads both. Disturbances are injected with the same env variables
(W_DMASK, W_MFAULT, W_FAULT/W_SET, W_ADELAY, W_ANOISE, W_TLIM, W_OBSNOISE, W_GBIAS, W_GYROBIAS, W_ENCOFF, W_PAYLOAD_OFF,
W_FRICSIDE, W_TERRAIN, W_PUSH, W_BWRENCH, W_NOTERM, W_INIT, W_CMDSET, W_CMDREV, W_ONSET) and the same GRAM-style CLI flags
(--motor_strength_mult_min/max, --base_mass_min/max, --friction_mult_min/max, --terrain_roughness_cm,
--terrain_slope_degrees, --motor_Kp, --motor_Kd). Differences forced by robot_lab's env (documented in capability_map.CN.md):
  * actuators are PhysX implicit PD: "strength s" = Kp, Kd and the torque limit of that joint multiplied by s
    (= s x clipped PD torque, the same as our ScaledDCMotor strength); dead = s 0; hardlock = PhysX joint limits clamped to
    q0 +- 0.005 rad with the actuator zeroed (no extra lock drive: Isaac Lab rewrites implicit position targets every step);
  * robot_lab has no contact termination: a fall = first step with contact force > 1 N on base, any hip, any thigh or the
    head (= our port's base_contact termination, terminate_contacts=True; until 12-07 10:15 this script wrongly used the base
    only, see W_FALLBODIES), counted without ending the episode; all metrics stop at that step like ours;
  * eval settings like ours: command vx, vy ~ U(-1, 1) fixed per episode, heading control to heading 0, no standing envs,
    start upright (robot_lab resets with random roll/pitch: disabled), no pushes / random external wrench; robot_lab's own
    material / mass / CoM / actuator-gain randomisation stays (as our eval keeps our training randomisation);
  * the height scanners are removed (the policy is blind: robot_lab sets policy.height_scan = None for Go2-W).
Score = sum over alive steps of (exp(-|c_xy - v_xy|^2/0.25) + 0.5 exp(-(c_z - w_z)^2/0.25)) * dt / 30 (our two tracking terms).
"""
import argparse
import json
import math
import os
import random

import numpy as np
from isaaclab.app import AppLauncher

ap = argparse.ArgumentParser()
ap.add_argument("--task", default="RobotLab-Isaac-Velocity-Rough-Unitree-Go2W-v0")
ap.add_argument("--checkpoint", required=True)
ap.add_argument("--num_envs", type=int, default=2048)
ap.add_argument("--seed", type=int, default=1)
for k in ("motor_strength_mult_min", "motor_strength_mult_max", "base_mass_min", "base_mass_max", "friction_mult_min",
          "friction_mult_max", "motor_Kp", "motor_Kd"):
    ap.add_argument("--" + k, type=float, default=None)
ap.add_argument("--terrain_roughness_cm", type=float, default=0.0)
ap.add_argument("--terrain_slope_degrees", type=float, default=0.0)
AppLauncher.add_app_launcher_args(ap)
args, _unk = ap.parse_known_args()
VIDEO = os.environ.get("W_VIDEO", "")   # 12-07: record env 0 to this mp4 (1280x720, 25 fps, command arrows on)
if VIDEO:
    args.enable_cameras = True
simulation_app = AppLauncher(args).app

import gymnasium as gym  # noqa: E402
import torch  # noqa: E402
import isaaclab.terrains as tg  # noqa: E402
from isaaclab.utils.math import quat_from_euler_xyz  # noqa: E402
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper  # noqa: E402
from isaaclab_tasks.utils import parse_env_cfg  # noqa: E402
from isaaclab_tasks.utils.parse_cfg import load_cfg_from_registry  # noqa: E402
from rsl_rl.runners import OnPolicyRunner  # noqa: E402

import robot_lab.tasks  # noqa: F401,E402  (registers RobotLab-* tasks)

E = os.environ.get
out = E("W_OUT")
DMASK = E("W_DMASK", ""); MFAULT = E("W_MFAULT", "dead"); FAULT1 = E("W_FAULT", "none"); FSET = E("W_SET", "all")
onset = int(E("W_ONSET", "0"))
ADELAY = int(E("W_ADELAY", "0")); ANOISE = float(E("W_ANOISE", "0"))
TLIM = float(E("W_TLIM", "1")); OBSNOISE = float(E("W_OBSNOISE", "1"))
GBIAS = [float(x) for x in E("W_GBIAS", "").split(",")] if E("W_GBIAS") else None
GYROB = [float(x) for x in E("W_GYROBIAS", "").split(",")] if E("W_GYROBIAS") else None
ENCOFF = float(E("W_ENCOFF", "0"))
POFF = [float(x) for x in E("W_PAYLOAD_OFF", "").split(",")] if E("W_PAYLOAD_OFF") else None
FSIDE = E("W_FRICSIDE", ""); TERR = E("W_TERRAIN", "")
PUSH = E("W_PUSH", ""); BWR = [float(x) for x in E("W_BWRENCH", "").split(",")] if E("W_BWRENCH") else None
NOTERM = E("W_NOTERM", "0") == "1"; INIT = E("W_INIT", "")
CMDSET = [float(x) for x in E("W_CMDSET", "").split(",")] if E("W_CMDSET") else None
CMDREV = int(E("W_CMDREV", "-1"))
EPLEN = float(E("W_EPLEN", "0")); CMDSTOP = int(E("W_CMDSTOP", "-1")); TSER = E("W_TSERIES", "0") == "1"   # 12-07, as w_eval.py
LOCK_EPS = float(E("W_LOCK_EPS", "0.005"))
# 12-07 09:20 dead-motor investigation (all off by default):
#  W_FALLBODIES=<regex>  fall = contact > 1 N on any matching body (default: base only). Our GRAM port terminates on
#                        "base|.*hip|.*thigh|Head_upper|Head_lower" (terminate_contacts=True) - use that for a like-for-like count
#  W_DIAG=1              print/save diagnostics: per-kind sag of dead joints, PhysX projected joint force on dead vs healthy
#                        joints, dead joints resting on a joint limit, pre-fault posture and torque by kind, end height and
#                        ground-touching bodies of the 'survivors'
#  W_ZEROACT=1           zero actions (legs at default pose targets, wheel speed 0): passive test
# 12-07 10:15: default changed to our port's rule (the dead-motor investigation showed the base-only rule counts robots lying
# on their head / thighs as alive); W_FALLBODIES=base restores the old rule. Every result json records "fall_bodies".
FALLB = E("W_FALLBODIES", "base|.*hip|.*thigh|Head_upper|Head_lower"); DIAG = E("W_DIAG", "0") == "1"; ZEROACT = E("W_ZEROACT", "0") == "1"
CMDSEQ = {}   # 12-07 evaluation design v2, same semantics as w_eval.py
for it_ in [x for x in E("W_CMDSEQ", "").split(";") if x.strip()]:
    a_, b_ = it_.split(":"); CMDSEQ[int(a_)] = [float(x) for x in b_.split(",")]
CMDRAND = int(E("W_CMDRAND", "0")); DOFF = int(E("W_DOFF", "-1")); RSCEN = E("W_RANDSCEN", "")
if CMDSEQ and CMDSET is None:
    CMDSET = CMDSEQ[min(CMDSEQ)]
if (CMDRAND or RSCEN) and CMDSET is None:
    CMDSET = [0.0, 0.0, 0.0]
ftype = MFAULT if DMASK else FAULT1
P = lambda *a: print("[CM]", *a, flush=True)

# ---------------- env cfg ----------------
env_cfg = parse_env_cfg(args.task, device=args.device, num_envs=args.num_envs)
env_cfg.seed = args.seed
if EPLEN > 0:
    env_cfg.episode_length_s = EPLEN
sc = env_cfg.scene
sc.height_scanner = None
if hasattr(sc, "height_scanner_base"):
    sc.height_scanner_base = None
for grp in ("policy", "critic"):
    g = getattr(env_cfg.observations, grp, None)
    if g is not None and hasattr(g, "height_scan"):
        g.height_scan = None
for nm in ("terrain_levels", "command_levels_lin_vel", "command_levels_ang_vel"):
    if hasattr(env_cfg.curriculum, nm):
        setattr(env_cfg.curriculum, nm, None)
# rewards that use the removed scanners are disabled already (weight 0 -> None); drop any left over
for nm, t in list(env_cfg.rewards.__dict__.items()):
    if t is not None and isinstance(getattr(t, "params", None), dict) and "sensor_cfg" in t.params and t.params["sensor_cfg"] is not None \
            and getattr(t.params["sensor_cfg"], "name", "") in ("height_scanner", "height_scanner_base"):
        setattr(env_cfg.rewards, nm, None)
ev = env_cfg.events
ev.randomize_reset_base.params["pose_range"] = {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)}
ev.randomize_reset_base.params["velocity_range"] = {}
# W_NOGAINRAND=1 (12-07 dead-motor investigation): drop robot_lab's reset-time Kp/Kd x U(0.5, 2) randomisation (default: kept)
if os.environ.get("W_NOGAINRAND", "0") == "1" and hasattr(ev, "randomize_actuator_gains"):
    ev.randomize_actuator_gains = None
for nm in ("randomize_apply_external_force_torque", "randomize_push_robot"):
    if hasattr(ev, nm):
        setattr(ev, nm, None)
cm = env_cfg.commands.base_velocity
cm.resampling_time_range = (1e6, 1e6); cm.rel_standing_envs = 0.0; cm.heading_command = True; cm.rel_heading_envs = 1.0
cm.ranges.lin_vel_x = (-1.0, 1.0); cm.ranges.lin_vel_y = (-1.0, 1.0); cm.ranges.ang_vel_z = (-1.0, 1.0); cm.ranges.heading = (0.0, 0.0)
cm.debug_vis = bool(VIDEO)
if VIDEO:
    env_cfg.viewer.origin_type = "asset_root"; env_cfg.viewer.asset_name = "robot"; env_cfg.viewer.env_index = 0
    env_cfg.viewer.eye = tuple(float(x) for x in os.environ.get("W_VIDEO_EYE", "1.6,2.4,1.0").split(",")); env_cfg.viewer.lookat = (0.0, 0.0, 0.0)
    env_cfg.viewer.resolution = (1280, 720)
if OBSNOISE != 1.0:
    for nm_, term_ in env_cfg.observations.policy.__dict__.items():
        nz = getattr(term_, "noise", None)
        if nz is not None and hasattr(nz, "n_min"):
            nz.n_min *= OBSNOISE; nz.n_max *= OBSNOISE
            P(f"obs noise {nm_}: U({nz.n_min:.3f},{nz.n_max:.3f})")
# terrain: plane unless a terrain axis is requested
gen = None
from isaaclab.terrains.config.rough import ROUGH_TERRAINS_CFG  # noqa: E402
if args.terrain_roughness_cm > 0:     # same sub-terrain and tile layout as the GRAM env's --terrain_roughness_cm
    gen = ROUGH_TERRAINS_CFG.replace(size=(50.0, 50.0), num_rows=4, num_cols=4, curriculum=False, sub_terrains={
        "random_rough": tg.HfRandomUniformTerrainCfg(proportion=1.0, noise_range=(0.0, args.terrain_roughness_cm * 0.01),
                                                     noise_step=0.01, downsampled_scale=0.25, border_width=0.10)})
elif args.terrain_slope_degrees != 0:
    s_ = math.tan(abs(args.terrain_slope_degrees) / 180 * math.pi)
    gen = ROUGH_TERRAINS_CFG.replace(size=(50.0, 50.0), num_rows=4, num_cols=4, curriculum=False, sub_terrains={
        "slope": tg.HfPyramidSlopedTerrainCfg(proportion=1.0, slope_range=(s_, s_), platform_width=2.0, border_width=0.10,
                                              inverted=args.terrain_slope_degrees > 0)})
elif TERR:
    kind_, h_ = TERR.split(":"); h_ = float(h_)
    if kind_ == "rl_rough":            # robot_lab's own training terrain mix at a fixed difficulty in [0, 1]
        gen = sc.terrain.terrain_generator.replace(curriculum=False, difficulty_range=(h_, h_), num_rows=4, num_cols=8)
    else:
        if kind_ in ("stairs_up", "stairs_down"):
            st_ = tg.HfPyramidStairsTerrainCfg(proportion=1.0, step_height_range=(h_, h_), step_width=0.3, platform_width=3.0,
                                               border_width=1.0, inverted=(kind_ == "stairs_up"))
        elif kind_ == "obst":
            st_ = tg.HfDiscreteObstaclesTerrainCfg(proportion=1.0, obstacle_height_mode="choice", obstacle_width_range=(0.25, 0.75),
                                                   obstacle_height_range=(h_, h_), num_obstacles=120, platform_width=2.0, border_width=1.0)
        elif kind_ == "wave":
            st_ = tg.HfWaveTerrainCfg(proportion=1.0, amplitude_range=(h_, h_), num_waves=8, border_width=1.0)
        else:
            raise ValueError(TERR)
        gen = ROUGH_TERRAINS_CFG.replace(size=(16.0, 16.0), num_rows=4, num_cols=4, curriculum=False, sub_terrains={"t": st_})
if gen is None:
    sc.terrain.terrain_type = "plane"; sc.terrain.terrain_generator = None
else:
    sc.terrain.terrain_type = "generator"; sc.terrain.terrain_generator = gen; sc.terrain.max_init_terrain_level = None
P("terrain:", sc.terrain.terrain_type, TERR or (args.terrain_roughness_cm, args.terrain_slope_degrees))

agent_cfg = load_cfg_from_registry(args.task, "rsl_rl_cfg_entry_point")
try:   # Isaac Lab 2.3: fill obs_groups etc. for rsl-rl-lib 3.x (same call as robot_lab's play.py / train.py)
    from importlib.metadata import version as _ver
    from isaaclab_rl.rsl_rl import handle_deprecated_rsl_rl_cfg
    agent_cfg = handle_deprecated_rsl_rl_cfg(agent_cfg, _ver("rsl-rl-lib"))
except Exception as _e:  # noqa: BLE001
    print("[CM] handle_deprecated_rsl_rl_cfg not used:", repr(_e)[:120], flush=True)
    pass
env = RslRlVecEnvWrapper(gym.make(args.task, cfg=env_cfg, render_mode="rgb_array" if VIDEO else None))
vw = None
if VIDEO:
    import imageio
    os.makedirs(os.path.dirname(os.path.abspath(VIDEO)), exist_ok=True)
    vw = imageio.get_writer(VIDEO, fps=25, codec="libx264", quality=7, macro_block_size=8)
runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
try:
    runner.load(args.checkpoint)
except RuntimeError as _e:   # the critic saw robot_lab's height scan (removed here); the policy (actor) did not -> load the actor only
    _ck = torch.load(args.checkpoint, map_location=agent_cfg.device, weights_only=False)
    _own = runner.alg.policy.state_dict()
    _keep = {k: v for k, v in _ck["model_state_dict"].items() if k in _own and _own[k].shape == v.shape}
    _skip = sorted(set(_ck["model_state_dict"]) - set(_keep))
    assert all(k.startswith("critic") for k in _skip), _skip
    runner.alg.policy.load_state_dict(_keep, strict=False)
    P("checkpoint loaded without the critic input layer (height scan removed):", _skip, "| actor keys", sum(k.startswith("actor") for k in _keep))
policy = runner.get_inference_policy(device=env.unwrapped.device)
u = env.unwrapped; dev = u.device; n = u.num_envs; T = int(u.max_episode_length)
robot = u.scene["robot"]; sensor = u.scene["contact_forces"]
ar = torch.arange(n, device=dev)
LEGS = ["FL", "FR", "RL", "RR"]
ACT = [f"{L}_{p}_joint" for p in ("hip", "thigh", "calf") for L in LEGS] + [f"{L}_foot_joint" for L in LEGS]   # our actuator order
act_j = torch.tensor([robot.find_joints(nm, preserve_order=True)[0][0] for nm in ACT], device=dev)
names = [nm.replace("_joint", "").replace("foot", "wheel") for nm in ACT]
nact, nl = 16, 12
kind = ["hip" if "hip" in nm else "thigh" if "thigh" in nm else "calf" if "calf" in nm else "wheel" for nm in names]
leg_j, wheel_j = act_j[:nl], act_j[nl:]
base_id = robot.find_bodies("base")[0][0]
sbase = sensor.find_bodies("base")[0][0]
sfeet = [sensor.find_bodies(f"{L}_foot")[0][0] for L in ("FL", "FR", "RL", "RR")]          # 12-07: wheel normal forces
bfeet = [robot.find_bodies(f"{L}_foot")[0][0] for L in ("FL", "FR", "RL", "RR")]
P("actuators (our order -> joint id):", list(zip(names, act_j.tolist())), "| base body", base_id, "sensor", sbase, "| T", T, "dt", u.step_dt)
# 12-07 ca_rl_eval (copy of rl_eval.py): W_ACTOV = deadleg0 | legs0 | legs0w0 | w0 replaces policy outputs from W_ONSET on
# (deadleg0: the leg actions of every leg with a dead actuator -> 0 = default pose; legs0: all leg actions 0; w0: wheel actions 0)
ACTOV = E("W_ACTOV", "")
_cl, _cw = [], []
for _tn, _td in zip(u.action_manager.active_terms, u.action_manager.action_term_dim):
    _tm = u.action_manager.get_term(_tn)
    _ji = _tm._joint_ids if not isinstance(_tm._joint_ids, slice) else list(range(robot.num_joints))
    for _jid in list(_ji)[:_td]:
        _nm = robot.joint_names[int(_jid)]; _cl.append(LEGS.index(_nm[:2])); _cw.append("foot" in _nm or "wheel" in _nm)
col_leg = torch.tensor(_cl, device=dev); col_wheel = torch.tensor(_cw, device=dev)
P("ACTOV", ACTOV, "action columns (leg, wheel):", list(zip(_cl, _cw)))

# ---------------- faults ----------------
MASK = torch.zeros((n, nact), dtype=torch.bool)
fval = 0.0
fgrp = torch.zeros(n, dtype=torch.long)
if DMASK:
    g_ = torch.Generator(device="cpu").manual_seed(int(E("W_MASK_SEED", "11")))
    if DMASK.startswith("rand:"):
        p_ = DMASK.split(":"); k_ = int(p_[1]); pool_ = p_[2] if len(p_) > 2 else "all"
        pool = [a for a in range(nact) if pool_ == "all" or (pool_ == "legs" and a < nl) or (pool_ == "wheels" and a >= nl) or kind[a] == pool_]
        for i in range(n):
            MASK[i, [pool[j] for j in torch.randperm(len(pool), generator=g_)[:k_].tolist()]] = True
    elif DMASK.startswith("mix:"):
        pk = torch.tensor([float(x) for x in DMASK[4:].split(",")]); pk = pk / pk.sum()
        ks = torch.multinomial(pk, n, replacement=True, generator=g_)
        for i in range(n):
            MASK[i, torch.randperm(nact, generator=g_)[:int(ks[i])].tolist()] = True
    elif DMASK.startswith("grp:"):
        groups = [[int(x) for x in gg.split("+") if x != ""] for gg in DMASK[4:].split(";")]
        for i in range(n):
            MASK[i, groups[i % len(groups)]] = True; fgrp[i] = i % len(groups)
    fval = float(MFAULT.split(":")[1]) if MFAULT.startswith("weak") else 0.0
elif FAULT1 != "none":
    cand = list(range(nact)) if FSET == "all" else list(range(nl)) if FSET == "legs" else list(range(nl, nact)) if FSET == "wheels" \
        else [int(x) for x in FSET.split(",")]
    for i in range(n):
        MASK[i, cand[i % len(cand)]] = True
    fval = float(FAULT1.split(":")[1]) if FAULT1.startswith("weak") else 0.0
MASK = MASK.to(dev)
_cand = list(range(nact)) if FSET == "all" else list(range(nl)) if FSET == "legs" else list(range(nl, nact)) if FSET == "wheels"     else [int(x) for x in FSET.split(",")]
fact0 = torch.tensor([_cand[i % len(_cand)] for i in range(n)], device=dev)       # W_SET assignment (as w_eval), used by W_ENCOFF
fact = torch.where(MASK.any(1), MASK.float().argmax(1), fact0)
Mart = torch.zeros((n, robot.num_joints), dtype=torch.bool, device=dev); Mart[:, act_j] = MASK
if MASK.any():
    fm_ = MASK.float().sum(0)
    P("fault", ftype, DMASK or FSET, "| per-env count min/max", MASK.sum(1).min().item(), MASK.sum(1).max().item(),
      "| per-actuator freq", {names[a]: round(fm_[a].item() / n, 3) for a in range(nact)})

orig_lim = robot.data.joint_pos_limits.clone(); orig_soft = robot.data.soft_joint_pos_limits.clone()
orig_def = robot.data.default_joint_pos.clone()


def gains_now():
    return robot.data.joint_stiffness.clone(), robot.data.joint_damping.clone(), robot.data.joint_effort_limits.clone()


def apply_gains(active):
    """called after every reset (robot_lab re-randomises the actuator gains at reset)."""
    kp, kd, el = gains_now()
    sm = None
    if args.motor_strength_mult_min is not None:          # A2: all 16 actuators, strength s (min = max in our sweeps)
        sm = torch.empty(n, device=dev).uniform_(args.motor_strength_mult_min, args.motor_strength_mult_max)
        kp[:, act_j] *= sm[:, None]; kd[:, act_j] *= sm[:, None]; el[:, act_j] *= sm[:, None]
    if args.motor_Kp is not None:
        kp[:, leg_j] *= args.motor_Kp / 25.0
    if args.motor_Kd is not None:
        kd[:, leg_j] *= args.motor_Kd / 0.5
    if TLIM != 1.0:
        el[:, act_j] *= TLIM
    if active and MASK.any():
        f = fval if ftype != "hardlock" else 0.0
        kp = torch.where(Mart, kp * f, kp); kd = torch.where(Mart, kd * f, kd); el = torch.where(Mart, el * f, el)
    robot.write_joint_stiffness_to_sim(kp); robot.write_joint_damping_to_sim(kd); robot.write_joint_effort_limit_to_sim(el)
    for a_ in robot.actuators.values():   # keep Isaac Lab's actuator objects in step (they report applied_torque, used for power)
        ji = a_.joint_indices
        a_.stiffness[:] = kp[:, ji]; a_.damping[:] = kd[:, ji]
        if hasattr(a_, "effort_limit") and torch.is_tensor(a_.effort_limit):
            a_.effort_limit[:] = el[:, ji]
    if not apply_gains.shown:
        apply_gains.shown = True
        P(f"actuator gains after eval settings: legs Kp {kp[:, leg_j].mean().item():.2f} Kd {kd[:, leg_j].mean().item():.3f} "
          f"effort lim {el[:, leg_j].mean().item():.2f} | wheels Kd {kd[:, wheel_j].mean().item():.3f} effort lim {el[:, wheel_j].mean().item():.2f} "
          f"(robot_lab randomises Kp, Kd x U(0.5, 2) at every reset)")
    return kp, kd, el


apply_gains.shown = False


def hardlock(q0a, on):
    lim = orig_lim.clone()
    if on:
        lim[..., 0] = torch.where(Mart, q0a - LOCK_EPS, lim[..., 0]); lim[..., 1] = torch.where(Mart, q0a + LOCK_EPS, lim[..., 1])
    robot.write_joint_position_limit_to_sim(lim, warn_limit_violation=False)
    robot.data.soft_joint_pos_limits[:] = orig_soft; robot.data.default_joint_pos[:] = orig_def


# ---------------- one-off physical changes (after the startup events) ----------------
cpu_ids = torch.arange(n)
madd_rec = torch.zeros(n); fric_rec = torch.ones(n)   # per-env added mass / friction multiplier (random-scenario log)
if args.base_mass_min is not None:
    ms_ = robot.root_physx_view.get_masses()
    madd = torch.empty(n).uniform_(args.base_mass_min, args.base_mass_max)
    before = ms_[:3, base_id].tolist()
    ms_[:, base_id] = robot.data.default_mass[:, base_id].cpu() + madd
    robot.root_physx_view.set_masses(ms_, cpu_ids); madd_rec = madd.clone()
    P("payload: base mass env0..2 before", before, "after", robot.root_physx_view.get_masses()[:3, base_id].tolist(),
      "default", robot.data.default_mass[0, base_id].item())
if POFF:
    ms_ = robot.root_physx_view.get_masses(); co_ = robot.root_physx_view.get_coms()
    madd = ms_[:, base_id] - robot.data.default_mass[:, base_id].cpu()
    sh = madd[:, None] * torch.tensor(POFF)[None, :] / ms_[:, base_id][:, None]
    P("payload offset", POFF, "base com before", co_[0, base_id, :3].tolist())
    co_[:, base_id, :3] += sh; robot.root_physx_view.set_coms(co_, cpu_ids)
    P("base com after", robot.root_physx_view.get_coms()[0, base_id, :3].tolist(), "shift env0", sh[0].tolist())
nsh = [robot._physics_sim_view.create_rigid_body_view(lp).max_shapes for lp in robot.root_physx_view.link_paths[0]]


def shapes(b):
    s0 = sum(nsh[:b]); return s0, s0 + nsh[b]


if args.friction_mult_min is not None or FSIDE:
    mats = robot.root_physx_view.get_material_properties()
    wb = [robot.find_bodies(f"{L}_foot")[0][0] for L in LEGS]
    if args.friction_mult_min is not None:   # same absolute wheel friction as our env: static 0.8 f, dynamic 0.6 f
        fm = torch.empty(n).uniform_(args.friction_mult_min, args.friction_mult_max); fric_rec = fm.clone()
        for b in wb:
            s0, s1 = shapes(b); mats[:, s0:s1, 0] = 0.8 * fm[:, None]; mats[:, s0:s1, 1] = 0.6 * fm[:, None]
    if FSIDE:
        side_, f_ = FSIDE.split(":"); f_ = float(f_)
        for b in [robot.find_bodies(f"{L}_foot")[0][0] for L in (["FL", "RL"] if side_ == "L" else ["FR", "RR"])]:
            s0, s1 = shapes(b); mats[:, s0:s1, 0:2] *= f_
    robot.root_physx_view.set_material_properties(mats, cpu_ids)
    m2 = robot.root_physx_view.get_material_properties()
    P("wheel friction env0 (FL FR RL RR, static/dynamic):", [m2[0, shapes(b)[0], :2].tolist() for b in wb])

# observation layout (policy) for obs corruption
oterms = u.observation_manager.active_terms["policy"]; odims = u.observation_manager.group_obs_term_dim["policy"]
oslc, o0 = {}, 0
for nm_, dm_ in zip(oterms, odims):
    oslc[nm_] = (o0, o0 + int(np.prod(dm_))); o0 += int(np.prod(dm_))
P("policy obs layout:", oslc)
jp_term = u.action_manager.get_term("joint_pos")
jp_ids = list(jp_term._joint_ids) if not isinstance(jp_term._joint_ids, slice) else list(range(robot.num_joints))
ocfg = u.observation_manager._group_obs_term_cfgs["policy"][oterms.index("joint_pos")]
ob_ids = ocfg.params["asset_cfg"].joint_ids
ob_ids = list(range(robot.num_joints)) if isinstance(ob_ids, slice) else list(ob_ids)
enc = None
if ENCOFF:
    oc = torch.tensor([oslc["joint_pos"][0] + ob_ids.index(int(act_j[a])) for a in fact.tolist()], device=dev)
    ac_ = torch.tensor([jp_ids.index(int(act_j[a])) for a in fact.tolist()], device=dev)
    enc = (oc, ac_)
    P("encoder offset", ENCOFF, "env0 joint", names[fact[0]], "obs col", oc[0].item(), "action col", ac_[0].item(),
      "offset before", jp_term._offset[0, ac_[0]].item())
    jp_term._offset[ar, ac_] -= ENCOFF
    P("encoder offset after", jp_term._offset[0, ac_[0]].item())
Rg = None
if GBIAS:
    r_, p_ = math.radians(GBIAS[0]), math.radians(GBIAS[1])
    Rx = torch.tensor([[1, 0, 0], [0, math.cos(r_), -math.sin(r_)], [0, math.sin(r_), math.cos(r_)]], device=dev)
    Ry = torch.tensor([[math.cos(p_), 0, math.sin(p_)], [0, 1, 0], [-math.sin(p_), 0, math.cos(p_)]], device=dev)
    Rg = Ry @ Rx
gyro_b = torch.tensor(GYROB, device=dev) if GYROB else None
ang_scale = 1.0


def corrupt(o):
    if Rg is None and gyro_b is None and enc is None:
        return o
    x = o["policy"].clone()
    if Rg is not None:
        s, e = oslc["projected_gravity"]; x[:, s:e] = x[:, s:e] @ Rg.T
    if gyro_b is not None:   # robot_lab scales base_ang_vel by 0.25 in the observation
        s, e = oslc["base_ang_vel"]; x[:, s:e] += gyro_b * 0.25
    if enc is not None:
        x[ar, enc[0]] += ENCOFF
    o["policy"] = x
    return o


push_t, push_v = -1, None
if PUSH:
    a_, b_ = PUSH.split(":"); push_t = int(a_); push_v = [float(x) for x in b_.split(",")]
init_spec = {}
if INIT:
    for it in INIT.split(","):
        k_, v_ = it.split(":"); init_spec[k_] = float(v_)
vterm = u.command_manager.get_term("base_velocity")
cmd_fix = {"v": None}
if CMDSET:
    vterm.cfg.heading_command = False
    cmd_fix["v"] = torch.tensor(CMDSET, device=dev).expand(n, 3).clone()
    vterm._resample_command = lambda env_ids: vterm.vel_command_b.__setitem__(env_ids, cmd_fix["v"][env_ids])
    vterm._update_command = lambda: vterm.vel_command_b.__setitem__(slice(None), cmd_fix["v"])
    P("fixed command", CMDSET, "reverse at", CMDREV)
rgen = torch.Generator(device="cpu").manual_seed(int(RSCEN) if RSCEN else 7)


def rand_cmd(m_):
    c_ = torch.stack([torch.empty(m_).uniform_(-1, 1, generator=rgen), torch.empty(m_).uniform_(-0.6, 0.6, generator=rgen),
                      torch.empty(m_).uniform_(-1, 1, generator=rgen)], -1)
    return torch.where(torch.rand(m_, 1, generator=rgen) < 0.2, torch.zeros_like(c_), c_).to(dev)


rs = {}
bw_body = torch.tensor([base_id], device=dev, dtype=torch.int32)
if RSCEN:   # identical draws to w_eval.py for the same seed (same generator order), so scenario i matches across models
    U = lambda a, b: torch.empty(n).uniform_(a, b, generator=rgen)
    Bm = lambda p: (torch.rand(n, generator=rgen) < p).float()
    c_ = torch.stack([U(-1.5, 1.5), U(-1.0, 1.0), U(-1.5, 1.5)], -1)
    c_ = torch.where(torch.rand(n, 1, generator=rgen) < 0.15, torch.zeros_like(c_), c_)
    fa, fm_, fon = U(0, 2 * math.pi), U(0, 80) * Bm(0.4), U(0, 10)
    pa, pm, pt_ = U(0, 2 * math.pi), U(0, 3) * Bm(0.4), U(2, 18)
    rs = {"cmd": c_, "force": torch.stack([fm_ * torch.cos(fa), fm_ * torch.sin(fa), torch.zeros(n)], -1), "force_on": (fon / 0.02).long(),
          "push": torch.stack([pm * torch.cos(pa), pm * torch.sin(pa), torch.zeros(n)], -1), "push_t": (pt_ / 0.02).long()}
    rs = {k: v.to(dev) for k, v in rs.items()}
    cmd_fix["v"] = rs["cmd"].clone(); vterm.vel_command_b[:] = cmd_fix["v"]
    P("random scenarios: seed", RSCEN, "cmd env0..2", rs["cmd"][:3].tolist())
if CMDRAND:
    cmd_fix["v"] = rand_cmd(n); vterm.vel_command_b[:] = cmd_fix["v"]
    P("random command sequence, period", CMDRAND, "env0", cmd_fix["v"][0].tolist())
rgen.manual_seed(1000 + (int(RSCEN) if RSCEN else 7))   # as w_eval.py at the start of each mode
if BWR:
    bw_F = torch.tensor(BWR[:3], device=dev).expand(n, 1, 3).contiguous()
    bw_T = torch.tensor(BWR[3:], device=dev).expand(n, 1, 3).contiguous()
    bw_body = torch.tensor([base_id], device=dev, dtype=torch.int32)


sfall = None
if FALLB:
    sfall, sfall_n = sensor.find_bodies(FALLB)
    P("fall bodies (W_FALLBODIES):", sfall_n)
snonfoot, snonfoot_n = sensor.find_bodies("^(?!.*_foot$).*")   # every sensed body except the wheels (diagnostics)


def base_contact():
    if sfall is not None:
        h = sensor.data.net_forces_w_history[:, :, sfall, :]
        return (torch.norm(h, dim=-1) > 1.0).flatten(1).any(1)
    h = sensor.data.net_forces_w_history[:, :, sbase, :]
    return torch.max(torch.norm(h, dim=-1), dim=1)[0] > 1.0


ddiag = None
if DIAG:
    import sys as _sys
    _sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from dead_diag import DeadDiag
    ddiag = DeadDiag(robot, sensor, Mart, act_j, kind, snonfoot, snonfoot_n, onset, T, u.scene.env_origins[:, 2])
    P("W_DIAG on; non-wheel bodies sensed:", snonfoot_n, "| W_ZEROACT", ZEROACT)
res = {"checkpoint": args.checkpoint, "task": args.task, "fault": ftype, "set": DMASK or FSET, "onset": onset, "num_envs": n,
       "actuators": names, "kind": kind, "modes": {}, "robot_lab": True, "fall_bodies": FALLB}
npz = {"fact": fact.cpu().numpy()}
mode = "gram"
with torch.inference_mode():
    random.seed(args.seed); np.random.seed(args.seed); torch.manual_seed(args.seed); torch.cuda.manual_seed(args.seed)
    obs, _ = env.reset()
    kp0, kd0, el0 = apply_gains(onset <= 0)
    if ftype == "hardlock":
        hardlock(None, False)
    if INIT:
        d0 = robot.data
        qw, qx, qy, qz = d0.root_quat_w.unbind(-1)
        yaw0 = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
        sgn = lambda: torch.where(torch.rand(n, device=dev) < 0.5, -1.0, 1.0)
        rl = torch.deg2rad(torch.tensor(init_spec.get("roll", 0.0), device=dev)) * sgn()
        pt_ = torch.deg2rad(torch.tensor(init_spec.get("pitch", 0.0), device=dev)) * sgn()
        pose = torch.cat([d0.root_pos_w.clone(), quat_from_euler_xyz(rl, pt_, yaw0)], -1)
        tilt_big = max(abs(init_spec.get("roll", 0)), abs(init_spec.get("pitch", 0))) >= 45
        pose[:, 2] = pose[:, 2] + init_spec.get("dz", 0.0) + (0.2 if tilt_big else 0.0)
        vel = torch.zeros((n, 6), device=dev)
        cy_, sy_ = torch.cos(yaw0), torch.sin(yaw0); vx_, vy_ = init_spec.get("vx", 0.0), init_spec.get("vy", 0.0)
        vel[:, 0] = cy_ * vx_ - sy_ * vy_; vel[:, 1] = sy_ * vx_ + cy_ * vy_
        robot.write_root_pose_to_sim(pose); robot.write_root_velocity_to_sim(vel)
        u.scene.write_data_to_sim(); u.sim.forward(); u.scene.update(dt=0.0)
        P("init written: pg_z env0..3", robot.data.projected_gravity_b[:4, 2].tolist(), "z", robot.data.root_pos_w[:4, 2].tolist(),
          "| frac tilted >30deg:", (robot.data.projected_gravity_b[:, 2] > -0.866).float().mean().item())
        obs = env.get_observations()
    obs = corrupt(obs)
    alive = torch.ones(n, device=dev); tot = torch.zeros(n, device=dev); steps = torch.zeros(n, device=dev)
    tfall = torch.full((n,), -1, device=dev, dtype=torch.long)
    fail_fn = torch.zeros((n, 4), device=dev)
    fail_pg = torch.zeros((n, 3), device=dev); fail_h = torch.zeros(n, device=dev); fail_v = torch.zeros((n, 3), device=dev)
    power = torch.zeros(n, device=dev)
    up_at = {250: torch.zeros(n, device=dev), 500: torch.zeros(n, device=dev), T - 2: torch.zeros(n, device=dev)}
    up_run = torch.zeros(n, device=dev); t_rec = torch.full((n,), -1, device=dev, dtype=torch.long)
    win = {k: torch.zeros(n, device=dev) for k in ("verr_5_10", "n_5_10", "verr_10_20", "n_10_20", "prog_5_20", "upfrac")}
    sums = {k: torch.zeros(n, device=dev) for k in ("trk_orig", "trk_clip", "prog")}
    acc = {"verr_orig": torch.zeros(n, device=dev), "cmd_orig": torch.zeros((n, 3), device=dev)}
    a_prev = None
    for k_ in ("ex", "ey", "ez", "wx2", "wy2", "gx", "gy", "gx2", "gy2", "jdev", "sat", "jlim", "arate", "height"):
        acc[k_] = torch.zeros(n, device=dev)
    TS_K = list(range(249, T - 1, 250))
    ts = {k: torch.zeros((n, len(TS_K)), device=dev) for k in ("disp", "yaw", "jdev", "h", "wcreep", "wvel", "up")} if TSER else {}
    wcreep = torch.zeros(n, device=dev); p0 = None; yaw_0 = None
    cmd_onset = torch.zeros((n, 3), device=dev); q0a = robot.data.joint_pos.clone(); aq = []
    for t in range(T):
        if t == onset:
            if onset > 0:
                apply_gains(True)
            q0a = robot.data.joint_pos.clone()
            if ftype == "hardlock" and MASK.any():
                hardlock(q0a, True)
            cmd_onset = u.command_manager.get_command("base_velocity").clone()
        if MASK.any() and t == onset + 20:
            tq = robot.data.applied_torque.abs(); dqm = (robot.data.joint_pos - q0a).abs()
            P(f"mask check t={t}: |applied tau| masked {tq[Mart].mean().item():.4f} unmasked {tq[~Mart].mean().item():.3f} | "
              f"|q-q0| masked {dqm[Mart].mean().item():.4f} | Kp masked {robot.data.joint_stiffness[Mart].mean().item():.3f} "
              f"unmasked legs {robot.data.joint_stiffness[:, leg_j].mean().item():.2f} | effort lim masked {robot.data.joint_effort_limits[Mart].mean().item():.3f}")
        if t == push_t:
            v_ = robot.data.root_vel_w.clone()
            qw, qx, qy, qz = robot.data.root_quat_w.unbind(-1)
            yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
            v_[:, 0] += torch.cos(yw) * push_v[0] - torch.sin(yw) * push_v[1]
            v_[:, 1] += torch.sin(yw) * push_v[0] + torch.cos(yw) * push_v[1]
            v_[:, 5] += push_v[2]
            P(f"push t={t} v_w before env0 {robot.data.root_vel_w[0].tolist()} after {v_[0].tolist()}")
            robot.write_root_velocity_to_sim(v_)
        if t in CMDSEQ and t != min(CMDSEQ):
            cmd_fix["v"][:] = torch.tensor(CMDSEQ[t], device=dev); vterm.vel_command_b[:] = cmd_fix["v"]
            P(f"command sequence t={t}: {vterm.vel_command_b[0].tolist()}")
        if CMDRAND and t > 0 and t % CMDRAND == 0:
            cmd_fix["v"] = rand_cmd(n); vterm.vel_command_b[:] = cmd_fix["v"]
        if t == DOFF:
            if BWR:
                bw_F = torch.zeros_like(bw_F); bw_T = torch.zeros_like(bw_T)
            if MASK.any():
                apply_gains(False)
            P(f"disturbance removed at t={t}")
        if RSCEN:
            pm2 = rs["push_t"] == t
            if pm2.any():
                v_ = robot.data.root_vel_w.clone()
                qw, qx, qy, qz = robot.data.root_quat_w.unbind(-1)
                yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                v_[pm2, 0] += (torch.cos(yw) * rs["push"][:, 0] - torch.sin(yw) * rs["push"][:, 1])[pm2]
                v_[pm2, 1] += (torch.sin(yw) * rs["push"][:, 0] + torch.cos(yw) * rs["push"][:, 1])[pm2]
                robot.write_root_velocity_to_sim(v_)
        if CMDSET and t == CMDSTOP:
            cmd_fix["v"] = torch.zeros_like(cmd_fix["v"]); vterm.vel_command_b[:] = cmd_fix["v"]
            P(f"command stopped at t={t}: {vterm.vel_command_b[0].tolist()}")
        if CMDSET and t == CMDREV:
            cmd_fix["v"] = -cmd_fix["v"]; vterm.vel_command_b[:] = cmd_fix["v"]
            cmd_onset = u.command_manager.get_command("base_velocity").clone()
            P(f"command reversed at t={t}: {vterm.vel_command_b[0].tolist()}")
        a = policy(obs); a_pol = a
        if ACTOV and t >= onset:
            a = a.clone()
            if ACTOV == "legs0":
                a[:, ~col_wheel] = 0.0
            elif ACTOV == "legs0w0":
                a[:] = 0.0
            elif ACTOV == "w0":
                a[:, col_wheel] = 0.0
            elif ACTOV == "deadleg0":
                _dl = torch.zeros((n, 4), dtype=torch.bool, device=dev)
                for _a in range(nact):
                    _dl[:, LEGS.index(names[_a][:2])] |= MASK[:, _a]
                a = torch.where(_dl[:, col_leg] & (~col_wheel)[None, :], torch.zeros_like(a), a)
            else:
                raise ValueError(ACTOV)
        if ZEROACT:
            a = torch.zeros_like(a); a_pol = a
        if ANOISE > 0:
            a = a + ANOISE * torch.randn_like(a)
        if ADELAY > 0:
            aq.append(a.clone()); a = aq.pop(0) if len(aq) > ADELAY else torch.zeros_like(a)
        if t in (5, 6) and (ANOISE > 0 or ADELAY > 0):
            P(f"t={t} applied vs policy action |diff| mean {(a - a_pol).abs().mean().item():.4f}")
        if BWR:
            robot.permanent_wrench_composer.set_forces_and_torques(forces=bw_F, torques=bw_T, body_ids=bw_body, is_global=False)
        if RSCEN:
            rF = (rs["force"] * (t >= rs["force_on"]).float()[:, None])[:, None, :].contiguous()
            robot.permanent_wrench_composer.set_forces_and_torques(forces=rF, torques=torch.zeros_like(rF), body_ids=bw_body, is_global=False)
        if t in (100, 400):
            d_ = robot.data
            P(f"t={t} state: base z {d_.root_pos_w[:, 2].mean().item():.3f} v_b {d_.root_lin_vel_b.mean(0).tolist()} "
              f"cmd {u.command_manager.get_command('base_velocity').mean(0).tolist()} alive {alive.mean().item():.3f}")
        if t == 50 and TLIM != 1.0:
            P(f"t=50 max |applied tau| legs {robot.data.applied_torque[:, leg_j].abs().max().item():.2f} wheels "
              f"{robot.data.applied_torque[:, wheel_j].abs().max().item():.2f}")
        d_ = robot.data
        pre_fn = sensor.data.net_forces_w[:, sfeet, 2].clone()
        if t == 100:
            try:
                ms_all = robot.data.default_mass.to(dev); M_ = ms_all.sum(-1); bp = robot.data.body_link_pos_w
                com = (bp * ms_all[..., None]).sum(1) / M_[:, None]; hc = com[:, 2] - u.scene.env_origins[:, 2]
                fp = bp[:, bfeet] - d_.root_pos_w[:, None, :]
                qw, qx, qy, qz = d_.root_quat_w.unbind(-1); yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                yl = -torch.sin(yw)[:, None] * fp[..., 0] + torch.cos(yw)[:, None] * fp[..., 1]
                half = (yl[:, [0, 2]].mean(-1) - yl[:, [1, 3]].mean(-1)) / 2; ftip = M_ * 9.81 * half / hc
                P(f"geometry t=100: total mass {M_.mean().item():.2f} kg | CoM height {hc.mean().item():.3f} m | half track {half.mean().item():.4f} m | "
                  f"quasi-static lateral tip-over force {ftip.mean().item():.1f} N | wheel Fz {pre_fn.mean(0).tolist()}")
                npz["geom_ftip"] = ftip.cpu().numpy(); npz["geom_hcom"] = hc.cpu().numpy(); npz["geom_half"] = half.cpu().numpy()
            except Exception as ex_:
                P("geometry readout failed:", ex_)
        pre_pg = d_.projected_gravity_b.clone(); pre_h = (d_.root_pos_w[:, 2] - u.scene.env_origins[:, 2]).clone()
        pre_v = torch.cat([d_.root_lin_vel_b[:, :2], d_.root_ang_vel_b[:, 2:3]], -1).clone()
        obs, _rew, dones, _ext = env.step(a)
        if vw is not None and t % 2 == 0:
            fr_ = env.unwrapped.render()
            if fr_ is not None:
                vw.append_data(fr_)
        a_prev_old = a_prev; a_prev = a_pol.clone()
        if t == 3 and (Rg is not None or gyro_b is not None or enc is not None):
            o1 = obs["policy"].clone(); o2 = corrupt(obs)["policy"]
            P(f"obs corruption env0: max |diff| {(o2 - o1)[0].abs().max().item():.4f} at cols {torch.nonzero((o2 - o1)[0].abs() > 1e-6).flatten().tolist()}")
        else:
            obs = corrupt(obs)
        dn = dones.float()
        rid = (dones > 0).nonzero(as_tuple=False).squeeze(-1)
        if len(rid) and t < T - 1:   # out-of-bounds resets re-randomise gains: re-apply the eval actuator settings
            apply_gains(t >= onset and not (0 <= DOFF <= t))
        d = robot.data
        cmd = u.command_manager.get_command("base_velocity")
        fell = base_contact() if not NOTERM else torch.zeros(n, dtype=torch.bool, device=dev)
        w = alive * (1 - dn) * (~fell).float()
        vxy, wzb = d.root_lin_vel_b[:, :2], d.root_ang_vel_b[:, 2]
        trk = (torch.exp(-((cmd[:, :2] - vxy) ** 2).sum(-1) / 0.25) + 0.5 * torch.exp(-(cmd[:, 2] - wzb) ** 2 / 0.25)) * u.step_dt
        tot += trk * w
        if t >= onset:
            steps += w
            co = cmd_onset if CMDSET is None else cmd
            sums["trk_orig"] += trk * w; sums["trk_clip"] += trk * w
            sums["prog"] += (vxy * cmd[:, :2]).sum(-1) / cmd[:, :2].norm(dim=-1).clamp(min=1e-6) * u.step_dt * w
            acc["verr_orig"] += (cmd[:, :2] - vxy).norm(dim=-1) * w
            acc["cmd_orig"] += cmd[:, :3] * w[:, None]
            acc["ex"] += (cmd[:, 0] - vxy[:, 0]).abs() * w; acc["ey"] += (cmd[:, 1] - vxy[:, 1]).abs() * w
            acc["ez"] += (cmd[:, 2] - wzb).abs() * w
            acc["wx2"] += d.root_ang_vel_b[:, 0] ** 2 * w; acc["wy2"] += d.root_ang_vel_b[:, 1] ** 2 * w
            acc["gx"] += d.projected_gravity_b[:, 0] * w; acc["gy"] += d.projected_gravity_b[:, 1] * w
            acc["gx2"] += d.projected_gravity_b[:, 0] ** 2 * w; acc["gy2"] += d.projected_gravity_b[:, 1] ** 2 * w
            acc["jdev"] += (d.joint_pos[:, leg_j] - d.default_joint_pos[:, leg_j]).abs().mean(-1) * w
            acc["sat"] += (d.applied_torque[:, leg_j].abs() >= 0.95 * d.joint_effort_limits[:, leg_j].clamp(min=1e-3)).float().mean(-1) * w
            sl_ = d.soft_joint_pos_limits[:, leg_j]
            acc["jlim"] += torch.minimum(d.joint_pos[:, leg_j] - sl_[..., 0], sl_[..., 1] - d.joint_pos[:, leg_j]).min(-1)[0] * w
            acc["arate"] += ((a_pol - a_prev_old).abs().mean(-1) if a_prev_old is not None else torch.zeros(n, device=dev)) * w
            acc["height"] += (d.root_pos_w[:, 2] - u.scene.env_origins[:, 2]) * w
        term = fell.float() if not NOTERM else torch.zeros(n, device=dev)
        newf = (term > 0) & (alive > 0)
        if newf.any():
            tfall[newf] = t; fail_pg[newf] = pre_pg[newf]; fail_h[newf] = pre_h[newf]; fail_v[newf] = pre_v[newf]; fail_fn[newf] = pre_fn[newf]
        wl = alive * (1 - dn)
        power += (d.applied_torque * d.joint_vel).abs().sum(-1) * wl * (1 - term)
        upr = ((d.projected_gravity_b[:, 2] < -0.866) & (d.root_pos_w[:, 2] - u.scene.env_origins[:, 2] > 0.25)).float() * wl
        up_run = (up_run + 1) * upr
        t_rec = torch.where((t_rec < 0) & (up_run >= 25), torch.full_like(t_rec, t - 24), t_rec)
        if t in up_at:
            up_at[t] = upr.clone()
        ve = (cmd[:, :2] - vxy).norm(dim=-1)
        if 250 <= t < 500:
            win["verr_5_10"] += ve * upr; win["n_5_10"] += upr
        if t >= 500:
            win["verr_10_20"] += ve * upr; win["n_10_20"] += upr
        if t >= 250:
            win["prog_5_20"] += (vxy * cmd[:, :2]).sum(-1) / cmd[:, :2].norm(dim=-1).clamp(min=1e-6) * upr * u.step_dt
            win["upfrac"] += upr
        if TSER:
            qw, qx, qy, qz = d.root_quat_w.unbind(-1)
            yw_ = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
            if p0 is None or t == onset:
                p0 = d.root_pos_w[:, :2].clone(); yaw_0 = yw_.clone(); wcreep.zero_()
            wcreep += d.joint_vel[:, wheel_j].mean(-1) * u.step_dt
            if t in TS_K:
                k_ = TS_K.index(t); wl2 = alive * (1 - term) * (1 - dn)
                dyw = torch.atan2(torch.sin(yw_ - yaw_0), torch.cos(yw_ - yaw_0))
                ts["disp"][:, k_] = (d.root_pos_w[:, :2] - p0).norm(dim=-1) * wl2; ts["yaw"][:, k_] = dyw.abs() * wl2
                ts["jdev"][:, k_] = (d.joint_pos[:, leg_j] - d.default_joint_pos[:, leg_j]).abs().mean(-1) * wl2
                ts["h"][:, k_] = (d.root_pos_w[:, 2] - u.scene.env_origins[:, 2]) * wl2; ts["wcreep"][:, k_] = wcreep.abs() * wl2
                ts["wvel"][:, k_] = d.joint_vel[:, wheel_j].abs().mean(-1) * wl2
                ts["up"][:, k_] = wl2
        alive = alive * (1 - term)
        if ddiag is not None:
            ddiag.step(t, alive, q0a)
    sc_ = steps.clamp(min=1)
    m = {"norm_return_mean": (tot / 30).mean().item(), "norm_return_sem": ((tot / 30).std() / n ** 0.5).item(),
         "survival_rate": alive.mean().item(), "post_return_mean": (tot / 30).mean().item()}
    tf = tfall.cpu().numpy(); fl = tf >= 0
    m["fall"] = {"frac": float(fl.mean()), "t_median_s": float(np.median(tf[fl]) * u.step_dt) if fl.any() else None,
                 "hist_s": np.histogram(tf[fl] * u.step_dt, bins=[0, 1, 2, 5, 10, 15, 20.1])[0].tolist()}
    m["upright"] = {str(k): float(v.mean().item()) for k, v in up_at.items()}
    m["power_mean"] = float((power / sc_).mean().item())
    sv_ = alive > 0
    if sv_.any():
        ga = lambda k: (acc[k] / sc_)[sv_]
        m["extra"] = {"ex": float(ga("ex").mean()), "ey": float(ga("ey").mean()), "ez": float(ga("ez").mean()),
                      "roll_rate_rms": float(ga("wx2").mean().sqrt()), "pitch_rate_rms": float(ga("wy2").mean().sqrt()),
                      "roll_std": float((ga("gy2") - ga("gy") ** 2).clamp(min=0).sqrt().mean()),
                      "pitch_std": float((ga("gx2") - ga("gx") ** 2).clamp(min=0).sqrt().mean()),
                      "jdev": float(ga("jdev").mean()), "power_surv": float((power / sc_)[sv_].mean()), "n_surv": int(sv_.sum()),
                      "sat_frac": float(ga("sat").mean()), "jlim_margin": float(ga("jlim").mean()), "act_rate": float(ga("arate").mean()),
                      "height": float(ga("height").mean())}
    if RSCEN:
        for k_, v_ in rs.items():
            npz["rs_" + k_] = v_.cpu().numpy()
        npz["rs_mass_add"] = madd_rec.numpy(); npz["rs_mu_static"] = 0.8 * fric_rec.numpy()
    if TSER:
        m["tseries"] = {"t_s": [round((k + 1) * u.step_dt, 2) for k in TS_K]}
        for k_, v_ in ts.items():
            npz["gram_ts_" + k_] = v_.cpu().numpy()
            if k_ != "up":
                m["tseries"][k_] = [float(v_[:, i].sum() / ts["up"][:, i].sum().clamp(min=1)) for i in range(len(TS_K))]
        m["tseries"]["alive"] = [float(ts["up"][:, i].mean()) for i in range(len(TS_K))]
        P("tseries disp", [round(x, 3) for x in m["tseries"]["disp"]], "| yaw", [round(x, 3) for x in m["tseries"]["yaw"]],
          "| jdev", [round(x, 3) for x in m["tseries"]["jdev"]], "| h", [round(x, 3) for x in m["tseries"]["h"]])
    if MASK.any() and not DMASK:
        kt = np.array(kind)[fact.cpu().numpy()]; r = (tot / 30).cpu().numpy(); s = alive.cpu().numpy()
        m["by_kind"] = {k: {"ret": float(r[kt == k].mean()), "surv": float(s[kt == k].mean()), "post": float(r[kt == k].mean())}
                        for k in sorted(set(kt))}
    if ddiag is not None:
        m["diag"] = ddiag.result()
        P("DIAG", json.dumps(m["diag"]))
    res["modes"][mode] = m
    print(f"[W] {mode} return={m['norm_return_mean']:.3f} surv={m['survival_rate']:.3f} post={m['post_return_mean']:.3f}", flush=True)
    if INIT or NOTERM:
        P(f"{mode} upright@5s {m['upright']['250']:.3f} @10s {m['upright']['500']:.3f} @end {m['upright'][str(T - 2)]:.3f}"
          f" | recovered (0.5 s upright) {(t_rec >= 0).float().mean().item():.3f}")
    npz.update({mode + "_fail_fn": fail_fn.cpu().numpy(), mode + "_tfall": tf, mode + "_fail_pg": fail_pg.cpu().numpy(), mode + "_fail_h": fail_h.cpu().numpy(),
                mode + "_fail_v": fail_v.cpu().numpy(), mode + "_power": (power / sc_).cpu().numpy(), mode + "_trec": t_rec.cpu().numpy(),
                mode + "_ret": (tot / 30).cpu().numpy(), mode + "_surv": alive.cpu().numpy(), mode + "_steps": steps.cpu().numpy(),
                mode + "_cmd_onset": cmd_onset.cpu().numpy(), mode + "_cmd_orig": (acc["cmd_orig"] / sc_[:, None]).cpu().numpy(),
                mode + "_verr_orig": (acc["verr_orig"] / sc_).cpu().numpy()})
    for k, v in up_at.items():
        npz[mode + f"_up{k}"] = v.cpu().numpy()
    for k, v in win.items():
        npz[mode + "_win_" + k] = v.cpu().numpy()
    for k, v in sums.items():
        npz[mode + "_sum_" + k] = v.cpu().numpy()
    if MASK.any():
        npz["fmask"] = MASK.cpu().numpy(); npz["fgrp"] = fgrp.numpy()
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
np.savez_compressed(out + ".npz", **npz)
json.dump(res, open(out + ".json", "w"), indent=1)
print("[W] wrote", out + ".json", flush=True)
if vw is not None:
    vw.close(); P("video written", VIDEO)
env.close()
simulation_app.close()
