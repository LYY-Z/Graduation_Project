"""Go2-W / Go2 evaluation with per-actuator faults, fault types, onset time and behaviour logging (new file, no algorithm change).
Env vars:
  W_FAULT  none | dead | lock | weak:<s>        fault type applied to ONE actuator per env
  W_SET    all | legs | wheels | "0,5,13"        candidate actuators (0-11 legs in actuator order, 12-15 wheels); env i gets set[i % len]
  W_ONSET  step at which the fault starts (default 0 = from the first step)
  W_MODES  comma list of gram,zero,full            W_OUT  output prefix (<prefix>.json summary, <prefix>.npz per-env data)
  WRENCH   sustained base wrench spec (see wrench_util)
lock = actuator torque zeroed + very large PhysX joint damping (viscous lock at ~zero velocity).
hardlock = actuator torque zeroed + the joint is held at its angle at onset q0 (12-04):
  W_HLOCK_MODE limit | drive | both (default both)
    limit: per-env PhysX joint position limits clamped to [q0-W_LOCK_EPS, q0+W_LOCK_EPS] (default eps 0.005 rad);
           the env's soft limits / default joint pos (used by rewards, actions, resets) are restored afterwards
    drive: PhysX joint drive with stiffness W_HLOCK_K (1e5) / damping W_HLOCK_D (1e3) toward q0 (position target written
           directly to PhysX; Isaac Lab never writes position targets for explicit actuators)
Always logged (all fault types): fj_dev / fj_dev_max = mean / max |q - q0| (wrapped to [-pi, pi]) of the faulted joint after onset
  (q0 = angle at onset, read before the onset step, so the joint's motion during the first physics substep is included).
W_MECH=1: extra mechanism logging (foot forces in the heading frame, GRF line of action vs thigh/knee axis, wheel torque vs Fx*r).
  W_WHEEL_R contact radius (default 0.086 Go2-W wheel, URDF), W_FZ_MIN contact threshold in N (default 10).
W_CMDCLIP="vy:0.3[,vx:0.5][,wz:0.5]" (12-05, default off): command governor test. From the onset step on, the velocity command
  of ALL envs is clamped to [-c, c] per listed component inside the command term (after Isaac Lab's resample / heading update),
  so the policy observation and the tracking rewards both see the clipped command. The unclipped command is kept in a separate
  buffer and logged (cmd_orig, verr_orig, werr_orig; npz cmd_onset = unclipped command at onset). When unset, the command
  term is not touched.
  Always logged as raw per-env sums over alive post-onset steps (npz <mode>_sum_*): trk_orig / trk_clip = the env's two tracking
  rewards (1.0*exp(-|v_xy-c_xy|^2/0.25) + 0.5*exp(-(w_z-c_z)^2/0.25)) * step_dt against the unclipped / the actual command;
  prog = (v_xy . unit unclipped c_xy) * step_dt.
W_CMDGRID=1 (12-05, default off): capability map. Each env gets a FIXED (vx, vy) from the grid W_GRID_VX x W_GRID_VY
  (default {-1,-0.5,0,0.5,1} x {-1,-0.6,-0.2,0.2,0.6,1}); yaw stays the default heading control. Cell of env i =
  (i // len(candidate set)) % n_cells so that every cell sees every faulted actuator of the set equally often.
  Also logs per-env history-epinet latent mean (lat_mean) and variance (lat_var), averaged over steps onset+50..onset+200.

Capability-map extensions (12-05 night, all default off; when none of these variables is set the rollout is unchanged):
  W_DMASK   multi-actuator faults. "rand:k[:pool]" = k actuators drawn per env (pool all|legs|wheels|hip|thigh|calf),
            "grp:a+b+c;d+e" = env i gets group i % G (actuator ids). Fault type W_MFAULT = dead | weak:<s> | hardlock
            (default dead); onset W_ONSET. npz: fmask (n,16), fgrp. Seed W_MASK_SEED (default 11).
  W_ADELAY  action delay in control steps (int)          W_ANOISE  Gaussian action noise std (policy action units)
  W_TLIM    scale of the actuator torque limit (effort_limit and DC-motor saturation, legs and wheels)
  W_OBSNOISE  multiply the uniform noise ranges of all policy observation terms
  W_GBIAS   "roll_deg,pitch_deg" fixed rotation of the projected-gravity observation
  W_GYROBIAS "wx,wy,wz" rad/s added to the base angular-velocity observation
  W_ENCOFF  encoder offset (rad) on the leg joint of W_SET (env i: set[i % len]): observation +d and PD target -d
  W_PAYLOAD_OFF "dx,dy,dz" (m) position of the added base mass relative to the base CoM -> CoM shift = m_add*d/m_total
  W_FRICSIDE "L:<f>" or "R:<f>" multiply the friction of the left / right wheels by f (on top of the env's draw)
  W_TERRAIN "stairs_up:<h>" | "stairs_down:<h>" | "obst:<h>" | "wave:<h>"  (height-field tiles, 4 x 4 tiles of 16 m)
  W_PUSH    "<step>:<dvx>,<dvy>,<dwz>" velocity kick in the yaw-aligned base frame at that step (m/s, rad/s)
  W_BWRENCH "fx,fy,fz,tx,ty,tz" constant wrench on the base in the base (link) frame, every step
  W_NOTERM=1 disable the base-contact termination (only time-out ends an episode)
  W_INIT    "roll:<deg>,pitch:<deg>,dz:<m>,vx:<m/s>,vy:<m/s>" initial base state written after every reset of a mode;
            roll / pitch get a random sign per env; yaw and xy are kept. Recovery metrics are logged always.
  W_CMDSET  "vx,vy,wz" fixed command for all envs, heading control off; W_CMDREV=<step> negates it from that step on
Always logged now: per-env first-termination step (tfall), pre-fall projected gravity / height / velocity, mean
  mechanical power sum|tau*qdot|, upright flags at 5 / 10 / 20 s, first sustained-upright step, windowed tracking error.

ca_eval.py (12-07 cause analysis; copy of w_eval.py, w_eval.py itself unchanged). Differences:
  * Every mode runs the SAME random-number sequence (paired rollouts): each step computes the history latent once
    (encode_history_epinet: one randn call), alpha from its epinet variance (= GRAM's own formula), z_gram = alpha * z_base,
    and the teacher latent z_t = encode_context(ctx); the action of every mode is the deterministic actor mean for its
    latent. So gram / zero / full / gram2 differ only in the latent (and in GPU physics non-determinism, measured by gram2).
  * Mode syntax  <latent>[+<override>]  or a fallback.  latent: gram | gram2 (re-run of gram) | zero | full | a1 (alpha
    forced to 1: z_base) | po:i.j (z_gram with dims i,j replaced by the teacher's) | pox:i.j (teacher z with dims i,j taken
    from z_gram).  override (from the onset step on): deadleg0 (leg actions of every leg with a dead actuator -> 0 = default
    pose) | legs0 (all 12 leg actions 0) | legs0w0 (all actions 0) | w0 (wheel actions 0).  Fallbacks (from onset on, policy
    before): fb_def / fb_crouch = legs held at the policy's own leg targets at onset (frozen) / those plus a crouch offset (W_FB_CROUCH action units hip,thigh,calf, default
    0,0.6,-1.2 = thigh +0.15 rad, calf -0.3 rad, ramped in over 0.5 s), leg PD raised to W_FB_KP / W_FB_KD (60 / 1.5; policy runs use 25 / 0.5; W_FB_HOLD=policy holds the policy's onset targets instead of the default pose), wheels follow the command with a differential-drive rule v = cmd + W_FB_K*(cmd - measured) for vx and wz,
    wheel speed (v -/+ wz*W_FB_B)/r (left/right), times W_FB_SIGN.
  * W_CMDCELLS="vx,vy,wz;vx,vy,wz;..." fixed command per env (env i gets cell i % C); npz cell id.
  * W_BWR_ON / W_GBIAS_ON / W_ANOISE_ON = step at which the constant wrench / gravity bias / action noise starts (default 0).
  * W_CA_TS=1: every W_CA_TSK (5) steps, per env, for the modes in W_CA_TSMODES (default gram): alpha, z_base, z_teacher,
    command, base velocity, roll / pitch rate, projected gravity, height, torque saturation, value estimate, alive.
  * W_CA_WIN=<step>: per env means over [step, step+50) (0-1 s after onset) of alpha, tracking error, |roll rate|, |pitch rate|,
    tilt, torque saturation, value estimate, |a(z_gram) - a(0)| (how much the adaptive latent changes the action).
  * Always: the fall link (fall-rule body with the largest contact force after the falling step, and the lowest fall-rule body
    before it), ctx at start and end."""
import json
import math
import os
import random

import numpy as np


def main():
    from source.launcher import args_cli, simulation_app

    import gymnasium as gym
    import isaaclab_tasks  # noqa: F401
    import torch
    from isaaclab_tasks.utils import get_checkpoint_path, parse_env_cfg

    from source.algs import GRAMOnPolicyRunner
    from source.compat.runner_config import legacy_runner_cfg
    from source.envs import create_custom_env
    from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper
    from source.utils.cli_utils import parse_agent_cfg, parse_custom_inputs_cfg
    from source.wrench_util import Wrench

    ftype = os.environ.get("W_FAULT", "none")
    fset = os.environ.get("W_SET", "all")
    onset = int(os.environ.get("W_ONSET", "0"))
    modes = os.environ.get("W_MODES", "gram,zero,full").split(",")
    out = os.environ["W_OUT"]
    LOCK_D = float(os.environ.get("W_LOCK_DAMPING", "5000"))
    extra = os.environ.get("W_EXTRA", "")   # same_wheel | other_wheel : additionally kill the wheel of the faulted leg / of the diagonal leg
    LOCK_EPS = float(os.environ.get("W_LOCK_EPS", "0.005"))
    HL_MODE = os.environ.get("W_HLOCK_MODE", "both")
    HL_K = float(os.environ.get("W_HLOCK_K", "1e5"))
    HL_D = float(os.environ.get("W_HLOCK_D", "1e3"))
    MECH = os.environ.get("W_MECH", "0") == "1"
    FZ_MIN = float(os.environ.get("W_FZ_MIN", "10"))

    E = os.environ.get
    DMASK = E("W_DMASK", ""); MFAULT = E("W_MFAULT", "dead")
    # 12-07 dead-motor investigation (off by default): W_DIAG=1 diagnostics (scripts/cmap/dead_diag.py, first mode only);
    # W_ZEROACT=1 zero actions (legs at default pose targets, wheel speed 0) = passive test
    DIAG = E("W_DIAG", "0") == "1"; ZEROACT = E("W_ZEROACT", "0") == "1"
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
    # 12-07 (student's impressions): W_EPLEN=<s> episode length (default env 20 s); W_CMDSTOP=<step> fixed command -> 0 from
    # that step on (stop after motion); W_TSERIES=1 snapshots every 5 s of base drift / yaw drift / leg posture deviation /
    # base height / wheel creep (standing tests). Per-component tracking errors and roll/pitch oscillation are always logged.
    EPLEN = float(E("W_EPLEN", "0")); CMDSTOP = int(E("W_CMDSTOP", "-1")); TSER = E("W_TSERIES", "0") == "1"
    # 12-07 evaluation design v2: W_CMDSEQ="step:vx,vy,wz;step:..." piecewise-constant command (transitions);
    # W_CMDRAND=<period steps> teleoperation-like random command per env, resampled every period (20 % zero command);
    # W_DOFF=<step> removes the constant wrench and the motor faults from that step on (does it return to nominal?);
    # W_RANDSCEN=<seed> random scenario per env (command incl. outside the training range, constant force with random
    # direction / size / onset, push with random direction / size / time); combine with W_DMASK=mix:p0,p1,p2 and the
    # mass / friction CLI ranges. The scenario of env i is the same in every mode (paired gram / zero comparison).
    CMDSEQ = {}
    for it_ in [x for x in E("W_CMDSEQ", "").split(";") if x.strip()]:
        a_, b_ = it_.split(":"); CMDSEQ[int(a_)] = [float(x) for x in b_.split(",")]
    CMDRAND = int(E("W_CMDRAND", "0")); DOFF = int(E("W_DOFF", "-1")); RSCEN = E("W_RANDSCEN", "")
    # ---- 12-07 cause-analysis switches (ca_eval) ----
    CELLS = [[float(x) for x in c.split(",")] for c in E("W_CMDCELLS", "").split(";") if c.strip()]
    if CELLS and CMDSET is None:
        CMDSET = CELLS[0]
    BWR_ON = int(E("W_BWR_ON", "0")); GB_ON = int(E("W_GBIAS_ON", "0")); AN_ON = int(E("W_ANOISE_ON", "0"))
    CA_TS = E("W_CA_TS", "0") == "1"; CA_TSMODES = E("W_CA_TSMODES", "gram").split(","); CA_TSK = int(E("W_CA_TSK", "5"))
    CA_WIN = int(E("W_CA_WIN", "-1"))
    FB_B = float(E("W_FB_B", "0.25")); FB_K = float(E("W_FB_K", "1.0")); FB_SIGN = float(E("W_FB_SIGN", "1"))
    FB_CR = [float(x) for x in E("W_FB_CROUCH", "0,0.6,-1.2").split(",")]
    CA_CHECK = E("W_CA_CHECK", "0") == "1"; SW_CHECK = E("W_SW_CHECK", "0") == "1"
    P0 = E("W_P0", "0") == "1"   # 12-11 P0-2 W_P0 (default off): mode dep (deployable input) + per-window metric sums
    if P0:
        from source.p0_eval import MirrorPair, P0Rec, deploy_context, set_passive
    MIRK = int(E("W_P0_MIRPAIR", "0")) if P0 else 0   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE: mirror-pair check (K pairs per 2K groups)
    PASSIVE = [float(x) for x in E("W_P0_PASSIVE", "").split(",")] if (P0 and E("W_P0_PASSIVE", "")) else None   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE / P0-7: "c,F"
    DEPDET = P0 and E("W_P0_DEPDET", "0") == "1"   # 12-12 D1 W_P0_DEPDET: detector modes start from the deployable input
    mirp = None   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE
    # 12-11 S7.50 torque-residual detector (default off; source/det_rule.py): modes det / detv / deto, see patch_det.py
    DET = E("W_DET", "0") == "1"
    if DET:
        from source.det_rule import DetRule, DetGrid, FalseAlarm
        DETP = {"win": int(E("W_DET_WIN", "3")), "floor": float(E("W_DET_FLOOR", "1.0")), "ratio": float(E("W_DET_RATIO", "0.2")),
                "floor_w": float(E("W_DET_FLOOR_W", E("W_DET_FLOOR", "1.0"))), "seed": int(E("W_DET_SEED", "0")),
                "cal_wins": [int(x) for x in E("W_DET_CAL", "").split(",") if x], "stat": E("W_DET_STAT", "proj"),
                "grid": [int(x) for x in E("W_DET_GRID", "").split(",") if x],
                "grid_f": [float(x) for x in E("W_DET_GRID_F", "0.02,0.05,0.10").split(",") if x],
                "grid_s": [x for x in E("W_DET_GRID_S", "proj,abs").split(",") if x],
                "fa": [int(x) for x in E("W_DET_FA", "100,700").split(",")],
                "align": [int(x) for x in E("W_DET_ALIGN", "0").split(",")]}
        _nz = [float(x) for x in E("W_DET_NOISE", "0").split(",")]; _lg = [float(x) for x in E("W_DET_LAG", "0").split(",")]
        assert len(_nz) == len(_lg), "W_DET_NOISE and W_DET_LAG need the same number of entries"
        DETNL = list(zip(_nz, _lg))
        print("[DET] W_DET=1", DETP, "noise/lag", DETNL, flush=True)
        from source.det_rule import Cusum, dc_clip, HS_DEFAULT   # 12-11 S7.50 v2 (W_DET_STAT=cusum), see patch_det2.py
        DET2 = {"sigma": float(E("W_DET_SIGMA", "0.05")), "mlag": float(E("W_DET_MLAG", str(DETNL[0][1]))), "h": float(E("W_DET_H", "-1")),
                "hs": [float(x) for x in E("W_DET_HS", ",".join(str(h_) for h_ in HS_DEFAULT)).split(",") if x]}
        if DETP["stat"] == "cusum":
            print("[DET] v2 cusum", DET2, flush=True)
    XC = None
    if E("W_XC_CLF", ""):   # 12-07 EXP-I classifier for mode xc (ca_xi.py output)
        import torch.nn as _nn
        _ck = torch.load(E("W_XC_CLF", ""), map_location="cuda:0", weights_only=False)
        if _ck.get("kind", "mlp") == "gru":
            class _G(_nn.Module):
                def __init__(s_, F_):
                    super().__init__(); s_.g = _nn.GRU(F_, 256, batch_first=True); s_.h = _nn.Linear(256, 16)

                def forward(s_, x):
                    return s_.h(s_.g(x)[0][:, -1])
            _net = _G(_ck["F"]).to("cuda:0")
        else:
            _net = _nn.Sequential(_nn.Linear(_ck["H"] * _ck["F"], 512), _nn.ELU(), _nn.Linear(512, 256), _nn.ELU(), _nn.Linear(256, 16)).to("cuda:0")
        _net.load_state_dict(_ck["net"]); _net.eval()
        XC = {"net": _net, "mu": _ck["mu"].to("cuda:0").float(), "sd": _ck["sd"].to("cuda:0").float(), "H": int(_ck["H"]), "gru": _ck.get("kind", "mlp") == "gru"}
        print("[CA] EXP-I classifier for mode xc:", E("W_XC_CLF", ""), "H", XC["H"], "F", _ck["F"], flush=True)
    MOE = None
    if E("W_MOE_JIT", ""):   # 12-08 MoE-FT baseline (moe_eval.py)
        MOE = torch.jit.load(E("W_MOE_JIT"), map_location="cuda:0"); MOE.eval()
        MOE_H = int(E("MOEFT_HIST", "5"))
        MOE_NE = int(E("MOEFT_NUM_EXPERTS", "6")); MOE_LV = E("MOEFT_LINVEL", "0") == "1"
        MOE_CLIP = float(E("MOEFT_ACT_CLIP", "0")); MOE_EMA = float(E("MOEFT_ACT_EMA", "0"))
        assert E("GRAM_LEGSHARE", "0") != "1", "ca_eval_moe: GRAM_LEGSHARE is a GRAM-model switch; the bookkeeping runner is go2w_pp_s1"
        print("[MOE] ca_eval_moe (12-13 S7.70, from the current ca_eval.py); input PRIVILEGED: true lin vel + health mask, no GRAM context", flush=True)
        print("[MOE] MoE-FT TorchScript policy:", E("W_MOE_JIT"), "history", MOE_H, f"| 12-10 parity: experts {MOE_NE}, linvel {MOE_LV}, "
              f"action clip {MOE_CLIP}, EMA {MOE_EMA} (last-action obs = clamped action when clip or EMA is on)", flush=True)

    def moe_idx(health_, act_leg_):
        dead_ = health_ < 0.5
        ld = torch.zeros((health_.shape[0], 4), dtype=torch.bool, device=health_.device)
        for a__ in range(health_.shape[1]):
            ld[:, int(act_leg_[a__])] |= dead_[:, a__]
        nd = ld.sum(1); ix = torch.zeros(health_.shape[0], dtype=torch.long, device=health_.device)
        ix[(ld[:, 0] | ld[:, 1]) & (nd == 1)] = 1
        ix[(ld[:, 2] | ld[:, 3]) & (nd == 1)] = 2
        ix[ld[:, 2] & ld[:, 3] & (nd == 2)] = 3
        ix[((ld[:, 0] & ld[:, 2]) | (ld[:, 1] & ld[:, 3])) & (nd == 2)] = 4
        ix[((ld[:, 0] & ld[:, 3]) | (ld[:, 1] & ld[:, 2])) & (nd == 2)] = 5
        if int(E("MOEFT_NUM_EXPERTS", "6")) == 4:   # 12-10 parity with moe_ft_env.expert_index (published policy: 4 experts)
            ix[ix >= 4] = 0
        return ix
    DUMP = E("W_DUMP", ""); DUMP_PRE = int(E("W_DUMP_PRE", "100")); DUMP_POST = int(E("W_DUMP_POST", "60"))
    TRACE = E("W_TRACE", "")   # 12-10 §7.35 per-step trace (first mode), default off
    FB_KP = float(E("W_FB_KP", "60")); FB_KD = float(E("W_FB_KD", "1.5")); FB_HOLD = E("W_FB_HOLD", "default")   # fallback leg PD / hold target
    gstate = {"t": 0}
    if CMDSEQ and CMDSET is None:
        CMDSET = CMDSEQ[min(CMDSEQ)]
    if (CMDRAND or RSCEN) and CMDSET is None:
        CMDSET = [0.0, 0.0, 0.0]
    if DMASK:
        ftype = MFAULT   # the fault type of the mask path is reported in the json "fault" field

    cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=True)
    create_custom_env(args_cli.task, **cfg_in.to_dict())
    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs,
                            use_fabric=not args_cli.disable_fabric)
    if OBSNOISE != 1.0:
        for nm_, term_ in env_cfg.observations.policy.__dict__.items():
            nz = getattr(term_, "noise", None)
            if nz is not None and hasattr(nz, "n_min"):
                nz.n_min *= OBSNOISE; nz.n_max *= OBSNOISE
                print(f"[CM] obs noise {nm_}: U({nz.n_min:.3f},{nz.n_max:.3f})", flush=True)
    if P0 and E("W_P0_ENVSEED", "1") == "1":   # 12-11 P0-2 W_P0 / P0-6: seed the env BEFORE creation (startup randomization of mass,
        # (P0-6) friction, joint offsets happens inside gym.make; env.seed(seed) further down comes too late for it)
        env_cfg.seed = int(getattr(args_cli, "seed", None) or 1)
        print("[P0] env_cfg.seed set before env creation:", env_cfg.seed, flush=True)
    if EPLEN > 0:
        env_cfg.episode_length_s = EPLEN
        print("[CM] episode length set to", EPLEN, "s", flush=True)
    # 12-09 §7.13: W_TERMBASE=1 terminates on BASE contact only (= the training criterion; eval mode otherwise uses
    # base|hip|thigh|head) and logs per robot hip / thigh contact, height, tilt and along-command speed (keys <mode>_tb_*).
    TERMBASE = E("W_TERMBASE", "0") == "1"
    if TERMBASE:
        env_cfg.terminations.base_contact.params["sensor_cfg"].body_names = "base"
        print("[CM] W_TERMBASE: base_contact termination bodies ->", env_cfg.terminations.base_contact.params["sensor_cfg"].body_names,
              "threshold", env_cfg.terminations.base_contact.params.get("threshold"), flush=True)
    if NOTERM:
        env_cfg.terminations.base_contact = None
        print("[CM] base_contact termination disabled; terminations left:",
              [k for k, v in env_cfg.terminations.__dict__.items() if v is not None], flush=True)
    if TERR:
        import isaaclab.terrains as tg
        from isaaclab.terrains.config.rough import ROUGH_TERRAINS_CFG
        kind_, h_ = TERR.split(":"); h_ = float(h_)
        if kind_ in ("stairs_up", "stairs_down"):
            # Isaac Lab: non-inverted pyramid = platform on top (robot walks DOWN), inverted = platform at the bottom (UP)
            st_ = tg.HfPyramidStairsTerrainCfg(proportion=1.0, step_height_range=(h_, h_), step_width=0.3,
                                                platform_width=3.0, border_width=1.0, inverted=(kind_ == "stairs_up"))
        elif kind_ == "obst":
            st_ = tg.HfDiscreteObstaclesTerrainCfg(proportion=1.0, obstacle_height_mode="choice", obstacle_width_range=(0.25, 0.75),
                                                   obstacle_height_range=(h_, h_), num_obstacles=120, platform_width=2.0, border_width=1.0)
        elif kind_ == "wave":
            st_ = tg.HfWaveTerrainCfg(proportion=1.0, amplitude_range=(h_, h_), num_waves=8, border_width=1.0)
        else:
            raise ValueError(TERR)
        env_cfg.scene.terrain.terrain_type = "generator"
        env_cfg.scene.terrain.terrain_generator = ROUGH_TERRAINS_CFG.replace(
            size=(16.0, 16.0), num_rows=4, num_cols=4, curriculum=False, sub_terrains={"t": st_})
        env_cfg.scene.terrain.max_init_terrain_level = None
        print("[CM] terrain:", TERR, st_, flush=True)
    if MECH:
        # net_forces_w of Isaac Lab's contact sensor holds NORMAL forces only; friction (tangential) forces need a
        # separate sensor with a filter prim and track_friction_forces (extra sensor, existing sensor untouched)
        from isaaclab.sensors import ContactSensorCfg
        env_cfg.scene.foot_fric = ContactSensorCfg(
            prim_path="{ENV_REGEX_NS}/Robot/.*_foot", filter_prim_paths_expr=[os.environ.get("W_GROUND", "/World/ground/terrain/GroundPlane/CollisionPlane")],
            track_friction_forces=True, max_contact_data_count_per_prim=int(os.environ.get("W_MAXC", "8")), history_length=0)
    agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=True)
    seed = agent_cfg.seed
    # 12-08 §6.12: W_FRAMES="t1,t2,..." (steps) saves a PNG of robot W_FRAME_ENV (default 0) at those steps, mode W_FRAME_MODE
    # (needs --enable_cameras); three-quarter view following the robot. W_FRAME_DIR output folder.
    FRAMES = [int(x) for x in os.environ.get("W_FRAMES", "").split(",") if x]
    if FRAMES:
        env_cfg.viewer.origin_type = "asset_root"; env_cfg.viewer.asset_name = "robot"
        env_cfg.viewer.env_index = int(os.environ.get("W_FRAME_ENV", "0"))
        env_cfg.viewer.eye, env_cfg.viewer.lookat = (1.6, 2.4, 1.0), (0.0, 0.0, 0.0)
        env_cfg.viewer.resolution = (640, 480)
        env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg, render_mode="rgb_array"), cfg_in)
    else:
        env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg), cfg_in)
    tmp = os.path.join(os.path.dirname(os.path.abspath(out)), "_runner_tmp")
    runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=tmp, device=agent_cfg.device)
    ckpt = get_checkpoint_path(os.path.abspath(os.path.join("logs", agent_cfg.experiment_name)),
                               agent_cfg.load_run, agent_cfg.load_checkpoint)
    runner.load(ckpt)
    env.seed(seed)
    runner.eval_mode()
    ac = runner.alg.actor_critic
    dev = runner.device
    n = env.num_envs
    T = env.unwrapped.max_episode_length
    u = env.unwrapped
    robot = u.scene["robot"]
    wrench = Wrench(env, dev)

    def jidx(a):
        j = a.joint_indices
        return torch.arange(robot.num_joints, device=dev)[j] if isinstance(j, slice) else torch.as_tensor(j, device=dev)

    legs = robot.actuators["base_legs"]
    wheels = robot.actuators.get("wheels", None)
    leg_j = jidx(legs)
    wheel_j = jidx(wheels) if wheels is not None else torch.zeros(0, dtype=torch.long, device=dev)
    act_j = torch.cat([leg_j, wheel_j])                       # actuator id -> articulation joint id
    names = [robot.joint_names[i] for i in act_j.tolist()]    # actuator id -> joint name
    nact = len(names)
    LEGS = ["FL", "FR", "RL", "RR"]
    act_leg = torch.tensor([LEGS.index(nm[:2]) for nm in names], device=dev)
    kind = ["hip" if "hip" in nm else "thigh" if "thigh" in nm else "calf" if "calf" in nm else "wheel" for nm in names]
    print("[W] actuators:", list(enumerate(names)), flush=True)
    sensor = u.scene["contact_forces"]
    fpat = ".*_foot"
    fids, fnames = sensor.find_bodies(fpat)
    order = [next(i for i, nm in enumerate(fnames) if nm.startswith(L)) for L in LEGS]
    foot_ids = torch.tensor([fids[i] for i in order], device=dev)
    print("[W] feet:", [fnames[i] for i in order], flush=True)
    bid_feet = torch.tensor([robot.find_bodies(f"{L}_foot")[0][0] for L in LEGS], device=dev)   # articulation body ids of the wheels
    cmd_term = u.command_manager
    # command governor (W_CMDCLIP): wrap the velocity command term only when requested
    CCLIP = {}
    for it in [s for s in os.environ.get("W_CMDCLIP", "").split(",") if s.strip()]:
        k, v = it.split(":")
        CCLIP[{"vx": 0, "vy": 1, "wz": 2}[k.strip()]] = float(v)
    cc = {"on": False, "grid": None}
    GRID = os.environ.get("W_CMDGRID", "0") == "1"
    vterm = cmd_term.get_term("base_velocity")
    cc_orig = vterm.vel_command_b.clone()   # unclipped command (equals the command when W_CMDCLIP is unset)
    if CCLIP or GRID:
        print("[W] W_CMDCLIP:", CCLIP, "W_CMDGRID:", GRID, "heading_command:", vterm.cfg.heading_command, "ranges:", vterm.cfg.ranges, flush=True)
        _res0, _upd0 = vterm._resample_command, vterm._update_command

        def _res_cc(env_ids):
            _res0(env_ids)
            if cc["grid"] is not None:
                vterm.vel_command_b[env_ids, :2] = cc["grid"][env_ids]
            cc_orig[env_ids] = vterm.vel_command_b[env_ids]

        def _apply_cc():
            if cc["on"]:
                for c, lim in CCLIP.items():
                    vterm.vel_command_b[:, c].clamp_(-lim, lim)

        def _upd_cc():
            vterm.vel_command_b[:] = cc_orig        # undo last clip (heading envs get wz recomputed below)
            _upd0()
            cc_orig[:] = vterm.vel_command_b       # what Isaac Lab would command without the governor
            _apply_cc()

        vterm._resample_command, vterm._update_command = _res_cc, _upd_cc
    if MECH:
        WR = float(os.environ.get("W_WHEEL_R", "0.086" if wheels is not None else "0.0"))
        bid = {p: torch.tensor([robot.find_bodies(f"{L}_{p}")[0][0] for L in LEGS], device=dev) for p in ("thigh", "calf", "foot")}
        print("[W] mech bodies:", {p: [robot.body_names[i] for i in v.tolist()] for p, v in bid.items()}, "r=", WR, flush=True)
        THR = [0.06, 0.08, 0.18, 0.24, 0.36, 0.48, 0.6]
        fsen = u.scene["foot_fric"]
        f2ids, f2names = fsen.find_bodies(".*_foot")
        fric_ids = torch.tensor([f2ids[next(i for i, nm in enumerate(f2names) if nm.startswith(L))] for L in LEGS], device=dev)
        print("[W] friction sensor bodies:", f2names, "filter count:", fsen.contact_physx_view.filter_count, flush=True)
        try:
            import omni.usd
            st = omni.usd.get_context().get_stage()
            print("[W] ground prims:", [str(p.GetPath()) + ":" + p.GetTypeName() for p in st.Traverse()
                                        if str(p.GetPath()).startswith("/World/ground")][:20], flush=True)
        except Exception as e:
            print("[W] ground prim listing failed:", e, flush=True)
        wn = [robot.joint_names[i] for i in wheel_j.tolist()]
        wperm = [next(i for i, nm in enumerate(wn) if nm.startswith(L)) for L in LEGS] if len(wn) else []

    def body_pos():
        return robot.data.body_link_pos_w if hasattr(robot.data, "body_link_pos_w") else robot.data.body_pos_w

    # fault assignment (same for every mode)
    if fset == "all":
        cand = list(range(nact))
    elif fset == "legs":
        cand = list(range(len(leg_j)))
    elif fset == "wheels":
        cand = list(range(len(leg_j), nact))
    else:
        cand = [int(x) for x in fset.split(",")]
    fact = torch.tensor([cand[i % len(cand)] for i in range(n)], device=dev)
    ar = torch.arange(n, device=dev)
    if GRID:
        gvx = [float(x) for x in os.environ.get("W_GRID_VX", "-1,-0.5,0,0.5,1").split(",")]
        gvy = [float(x) for x in os.environ.get("W_GRID_VY", "-1,-0.6,-0.2,0.2,0.6,1").split(",")]
        cells = torch.tensor([[a, b] for a in gvx for b in gvy], device=dev)
        gcell = (ar // len(cand)) % len(cells)
        cc["grid"] = cells[gcell]
        print("[W] grid cells:", len(cells), "envs per cell min/max:", torch.bincount(gcell).min().item(), torch.bincount(gcell).max().item(), flush=True)
    base_leg = legs._effort_scale.clone()
    base_wheel = wheels._effort_scale.clone() if wheels is not None else None
    nl = len(leg_j)
    zero_damp = torch.zeros((n, robot.num_joints), device=dev)
    fj = act_j[fact]                                          # faulted articulation joint per env
    orig_lim = robot.data.joint_pos_limits.clone()
    orig_soft = robot.data.soft_joint_pos_limits.clone()
    orig_def = robot.data.default_joint_pos.clone()
    print("[W] faulted-joint pos limits (env0..3):", orig_lim[ar[:4], fj[:4]].tolist(), flush=True)

    # ---------------- capability-map extensions (all inactive unless their env var is set) ----------------
    MASK = None   # (n, nact) bool
    fgrp = torch.zeros(n, dtype=torch.long, device=dev)
    if DMASK:
        g_ = torch.Generator(device="cpu").manual_seed(int(E("W_MASK_SEED", "11")))
        MASK = torch.zeros((n, nact), dtype=torch.bool)
        if DMASK.startswith("rand:"):
            p_ = DMASK.split(":")
            k_ = int(p_[1]); pool_ = p_[2] if len(p_) > 2 else "all"
            pool = [a for a in range(nact) if pool_ == "all" or (pool_ == "legs" and a < nl) or (pool_ == "wheels" and a >= nl)
                    or kind[a] == pool_]
            for i in range(n):
                sel = torch.randperm(len(pool), generator=g_)[:k_]
                MASK[i, [pool[j] for j in sel.tolist()]] = True
        elif DMASK.startswith("mix:"):   # per env: k = 0, 1, 2, ... motors dead with the given probabilities
            pk = torch.tensor([float(x) for x in DMASK[4:].split(",")]); pk = pk / pk.sum()
            ks = torch.multinomial(pk, n, replacement=True, generator=g_)
            for i in range(n):
                sel = torch.randperm(nact, generator=g_)[:int(ks[i])]
                MASK[i, sel.tolist()] = True
        elif DMASK.startswith("grp:"):
            groups = [[int(x) for x in g.split("+") if x != ""] for g in DMASK[4:].split(";")]
            for i in range(n):
                MASK[i, groups[i % len(groups)]] = True
                fgrp[i] = i % len(groups)
        else:
            raise ValueError(DMASK)
        MASK = MASK.to(dev)
        fm_ = MASK.float().sum(0)
        print("[CM] W_DMASK", DMASK, "fault", MFAULT, "| per-env count min/max", MASK.sum(1).min().item(), MASK.sum(1).max().item(),
              "| per-actuator frequency", {names[a]: round(fm_[a].item() / n, 3) for a in range(nact)},
              "| env0..2:", [[names[a] for a in torch.nonzero(MASK[i]).flatten().tolist()] for i in range(min(3, n))], flush=True)
        fact = torch.where(MASK.any(1), MASK.float().argmax(1), torch.zeros_like(fact))   # first masked actuator (logging only)
        fj = act_j[fact]
    Mart = torch.zeros((n, robot.num_joints), dtype=torch.bool, device=dev)
    if MASK is not None:
        Mart[:, act_j] = MASK
    if TLIM != 1.0:
        for a_ in [legs] + ([wheels] if wheels is not None else []):
            a_.effort_limit = a_.effort_limit * TLIM
            a_._saturation_effort = a_._saturation_effort * TLIM
        print(f"[CM] torque limit x{TLIM}: legs effort_limit {legs.effort_limit.flatten()[0].item():.2f} sat {legs._saturation_effort}", flush=True)
    jp_term = u.action_manager.get_term("joint_pos")
    print("[CM] action terms:", u.action_manager.active_terms, "dims", u.action_manager.action_term_dim,
          "| leg Kp/Kd env0", legs.stiffness[0, :3].tolist(), legs.damping[0, :3].tolist(), flush=True)
    # observation layout (policy group)
    oterms = u.observation_manager.active_terms["policy"]; odims = u.observation_manager.group_obs_term_dim["policy"]
    oslc, o0 = {}, 0
    for nm_, dm_ in zip(oterms, odims):
        oslc[nm_] = (o0, o0 + int(np.prod(dm_))); o0 += int(np.prod(dm_))
    if GBIAS or GYROB or ENCOFF:
        print("[CM] policy obs layout:", oslc, flush=True)
    leg_sorted = sorted(leg_j.tolist())
    obs_col = {jid: oslc["joint_pos"][0] + leg_sorted.index(jid) for jid in leg_sorted}     # joint_pos obs uses articulation order
    jp_ids = jp_term._joint_ids if not isinstance(jp_term._joint_ids, slice) else list(range(robot.num_joints))
    act_col = {int(jid): c for c, jid in enumerate(list(jp_ids))}
    enc_vec = None
    if ENCOFF:
        assert all(a < nl for a in cand), "W_ENCOFF needs leg actuators in W_SET"
        oc = torch.tensor([obs_col[int(act_j[a])] for a in fact.tolist()], device=dev)
        ac_ = torch.tensor([act_col[int(act_j[a])] for a in fact.tolist()], device=dev)
        enc_vec = (oc, ac_)
        print("[CM] encoder offset", ENCOFF, "env0 joint", names[fact[0]], "obs col", oc[0].item(), "action col", ac_[0].item(),
              "offset before", jp_term._offset[0, ac_[0]].item(), flush=True)
        jp_term._offset[ar, ac_] -= ENCOFF
        print("[CM] encoder offset: action offset after", jp_term._offset[0, ac_[0]].item(), flush=True)
    Rg = None
    if GBIAS:
        import math as _m
        r_, p_ = _m.radians(GBIAS[0]), _m.radians(GBIAS[1])
        Rx = torch.tensor([[1, 0, 0], [0, _m.cos(r_), -_m.sin(r_)], [0, _m.sin(r_), _m.cos(r_)]], device=dev, dtype=torch.float32)
        Ry = torch.tensor([[_m.cos(p_), 0, _m.sin(p_)], [0, 1, 0], [-_m.sin(p_), 0, _m.cos(p_)]], device=dev, dtype=torch.float32)
        Rg = Ry @ Rx
    gyro_b = torch.tensor(GYROB, device=dev) if GYROB else None

    def corrupt(o):
        if Rg is None and gyro_b is None and enc_vec is None:
            return o
        o = o.clone()
        if Rg is not None and gstate["t"] >= GB_ON:
            s, e = oslc["projected_gravity"]; o[:, s:e] = o[:, s:e] @ Rg.T
        if gyro_b is not None:
            s, e = oslc["base_ang_vel"]; o[:, s:e] += gyro_b
        if enc_vec is not None:
            o[ar, enc_vec[0]] += ENCOFF
        return o
    base_id = robot.find_bodies("base")[0][0]
    if POFF:
        ms_ = robot.root_physx_view.get_masses(); co_ = robot.root_physx_view.get_coms()
        madd = ms_[:, base_id] - robot.data.default_mass[:, base_id].cpu()
        sh = madd[:, None] * torch.tensor(POFF)[None, :] / ms_[:, base_id][:, None]
        print("[CM] payload offset", POFF, "added mass env0..2", madd[:3].tolist(), "base com before", co_[0, base_id, :3].tolist(), flush=True)
        co_[:, base_id, :3] += sh
        robot.root_physx_view.set_coms(co_, torch.arange(n))
        print("[CM] base com after", robot.root_physx_view.get_coms()[0, base_id, :3].tolist(), "shift env0", sh[0].tolist(), flush=True)
    if FSIDE:
        side_, f_ = FSIDE.split(":"); f_ = float(f_)
        mats = robot.root_physx_view.get_material_properties()
        nsh = [robot._physics_sim_view.create_rigid_body_view(lp).max_shapes for lp in robot.root_physx_view.link_paths[0]]
        bids = [robot.find_bodies(f"{L}_foot")[0][0] for L in (["FL", "RL"] if side_ == "L" else ["FR", "RR"])]
        print("[CM] friction side", FSIDE, "bodies", [robot.body_names[b] for b in bids], "shapes/body", nsh, flush=True)
        for b in bids:
            s0 = sum(nsh[:b]); s1 = s0 + nsh[b]
            print("[CM]   before env0", robot.body_names[b], mats[0, s0:s1, :2].tolist(), flush=True)
            mats[:, s0:s1, 0:2] *= f_
        robot.root_physx_view.set_material_properties(mats, torch.arange(n))
        m2 = robot.root_physx_view.get_material_properties()
        print("[CM]   after env0", [m2[0, sum(nsh[:b]):sum(nsh[:b]) + nsh[b], :2].tolist() for b in bids], flush=True)
    push_t, push_v = -1, None
    if PUSH:
        a_, b_ = PUSH.split(":"); push_t = int(a_); push_v = [float(x) for x in b_.split(",")]
    init_spec = {}
    if INIT:
        for it in INIT.split(","):
            k_, v_ = it.split(":"); init_spec[k_] = float(v_)
    cmd_fix = {"v": None}
    if CMDSET:
        vterm.cfg.heading_command = False
        cmd_fix["v"] = torch.tensor(CMDSET, device=dev).expand(n, 3).clone()   # per env (12-07)
        if CELLS:
            cmd_fix["v"] = torch.tensor(CELLS, device=dev)[torch.arange(n, device=dev) % len(CELLS)].clone()
            print("[CA] command cells", CELLS, "env0..3", cmd_fix["v"][:4].tolist(), flush=True)

        def _res_fix(env_ids):
            vterm.vel_command_b[env_ids] = cmd_fix["v"][env_ids]

        def _upd_fix():
            vterm.vel_command_b[:] = cmd_fix["v"]
        vterm._resample_command, vterm._update_command = _res_fix, _upd_fix
        print("[CM] fixed command", CMDSET, "reverse at", CMDREV, flush=True)
    rgen = torch.Generator(device="cpu").manual_seed(int(RSCEN) if RSCEN else 7)

    def rand_cmd(m_):
        c_ = torch.stack([torch.empty(m_).uniform_(-1, 1, generator=rgen), torch.empty(m_).uniform_(-0.6, 0.6, generator=rgen),
                          torch.empty(m_).uniform_(-1, 1, generator=rgen)], -1)
        return torch.where(torch.rand(m_, 1, generator=rgen) < 0.2, torch.zeros_like(c_), c_).to(dev)
    rs = {}
    if RSCEN:
        U = lambda a, b: torch.empty(n).uniform_(a, b, generator=rgen)
        Bm = lambda p: (torch.rand(n, generator=rgen) < p).float()
        c_ = torch.stack([U(-1.5, 1.5), U(-1.0, 1.0), U(-1.5, 1.5)], -1)
        c_ = torch.where(torch.rand(n, 1, generator=rgen) < 0.15, torch.zeros_like(c_), c_)
        fa, fm, fon = U(0, 2 * math.pi), U(0, 80) * Bm(0.4), U(0, 10)
        pa, pm, pt_ = U(0, 2 * math.pi), U(0, 3) * Bm(0.4), U(2, 18)
        rs = {"cmd": c_, "force": torch.stack([fm * torch.cos(fa), fm * torch.sin(fa), torch.zeros(n)], -1), "force_on": (fon / 0.02).long(),
              "push": torch.stack([pm * torch.cos(pa), pm * torch.sin(pa), torch.zeros(n)], -1), "push_t": (pt_ / 0.02).long()}
        rs = {k: v.to(dev) for k, v in rs.items()}
        cmd_fix["v"] = rs["cmd"].clone(); vterm.vel_command_b[:] = cmd_fix["v"]
        bw_body = torch.tensor([base_id], device=dev, dtype=torch.int32)
        print("[CM] random scenarios: seed", RSCEN, "| cmd env0..2", rs["cmd"][:3].tolist(), "| force on", (rs["force"].norm(dim=-1) > 0).float().mean().item(),
              "| push on", (rs["push"].norm(dim=-1) > 0).float().mean().item(), "| zero cmd", (rs["cmd"].abs().sum(-1) == 0).float().mean().item(), flush=True)
    if CMDRAND:
        cmd_fix["v"] = rand_cmd(n); vterm.vel_command_b[:] = cmd_fix["v"]
        print("[CM] random command sequence, period", CMDRAND, "steps; env0", cmd_fix["v"][0].tolist(), flush=True)
    cmd_init = cmd_fix["v"].clone() if CMDSET else None   # every mode starts from the same command (12-07 fix)
    if BWR:
        bw_F = torch.tensor(BWR[:3], device=dev).expand(n, 1, 3).contiguous()
        bw_T = torch.tensor(BWR[3:], device=dev).expand(n, 1, 3).contiguous()
        bw_body = torch.tensor([base_id], device=dev, dtype=torch.int32)

    def physx_diag(tag):
        v = robot.root_physx_view
        try:
            out = {k: getattr(v, g)()[:4].cpu()[torch.arange(4), fj[:4].cpu()].tolist()
                   for k, g in [("damping", "get_dof_dampings"), ("stiffness", "get_dof_stiffnesses"),
                                ("max_force", "get_dof_max_forces"), ("limits", "get_dof_limits"),
                                                                   ("vel_target", "get_dof_velocity_targets"), ("pos_target", "get_dof_position_targets")]}
            print(f"[W] physx {tag} (env0..3, faulted joint):", out, flush=True)
        except Exception as e:  # diagnostics only
            print(f"[W] physx {tag} diag failed: {e}", flush=True)

    def hardlock_restore():
        robot.write_joint_position_limit_to_sim(orig_lim.clone(), warn_limit_violation=False)
        robot.data.soft_joint_pos_limits[:] = orig_soft
        robot.data.default_joint_pos[:] = orig_def
        robot.write_joint_stiffness_to_sim(torch.zeros_like(zero_damp))

    def hardlock_engage(q0):
        if HL_MODE in ("limit", "both"):
            lim = orig_lim.clone()
            lim[ar, fj, 0] = q0 - LOCK_EPS
            lim[ar, fj, 1] = q0 + LOCK_EPS
            robot.write_joint_position_limit_to_sim(lim, warn_limit_violation=False)
            robot.data.soft_joint_pos_limits[:] = orig_soft    # keep rewards / action clamp / resets unchanged
            robot.data.default_joint_pos[:] = orig_def
        if HL_MODE in ("drive", "both"):
            st = zero_damp.clone(); st[ar, fj] = HL_K
            dm = zero_damp.clone(); dm[ar, fj] = HL_D
            robot.write_joint_stiffness_to_sim(st)
            robot.write_joint_damping_to_sim(dm)
            tgt = robot.data.joint_pos.clone(); tgt[ar, fj] = q0
            robot.root_physx_view.set_dof_position_targets(tgt, robot._ALL_INDICES)
            robot.root_physx_view.set_dof_velocity_targets(torch.zeros_like(tgt), robot._ALL_INDICES)
        physx_diag("hardlock")

    def hardlock_engage_mask(q0a):
        if HL_MODE in ("limit", "both"):
            lim = orig_lim.clone()
            lim[..., 0] = torch.where(Mart, q0a - LOCK_EPS, lim[..., 0])
            lim[..., 1] = torch.where(Mart, q0a + LOCK_EPS, lim[..., 1])
            robot.write_joint_position_limit_to_sim(lim, warn_limit_violation=False)
            robot.data.soft_joint_pos_limits[:] = orig_soft
            robot.data.default_joint_pos[:] = orig_def
        if HL_MODE in ("drive", "both"):
            robot.write_joint_stiffness_to_sim(torch.where(Mart, torch.full_like(zero_damp, HL_K), zero_damp))
            robot.write_joint_damping_to_sim(torch.where(Mart, torch.full_like(zero_damp, HL_D), zero_damp))
            tgt = torch.where(Mart, q0a, robot.data.joint_pos)
            robot.root_physx_view.set_dof_position_targets(tgt, robot._ALL_INDICES)
            robot.root_physx_view.set_dof_velocity_targets(torch.zeros_like(tgt), robot._ALL_INDICES)

    def set_fault_mask(active):
        sl, sw = base_leg.clone(), (base_wheel.clone() if base_wheel is not None else None)
        if active and MFAULT != "none":
            val = float(MFAULT.split(":")[1]) if MFAULT.startswith("weak") else 0.0
            sl[MASK[:, :nl]] = val          # same convention as W_FAULT weak/dead: the strength is SET to val
            if sw is not None:
                sw[MASK[:, nl:]] = val
        legs._effort_scale[:] = sl
        if sw is not None:
            wheels._effort_scale[:] = sw
        robot.write_joint_damping_to_sim(zero_damp.clone())
        if MFAULT == "hardlock":
            hardlock_restore()
        env._set_context()
        return env.get_context().to(dev).clone()

    def set_fault(active):
        if MASK is not None:
            return set_fault_mask(active)
        sl, sw = base_leg.clone(), (base_wheel.clone() if base_wheel is not None else None)
        damp = zero_damp.clone()
        if active and ftype != "none":
            val = float(ftype.split(":")[1]) if ftype.startswith("weak") else 0.0
            il = fact < nl
            sl[ar[il], fact[il]] = val
            if sw is not None:
                sw[ar[~il], fact[~il] - nl] = val
            if ftype == "lock":
                damp[ar, act_j[fact]] = LOCK_D
            if extra in ("same_wheel", "other_wheel") and sw is not None:
                lg = act_leg[fact]
                wl = lg if extra == "same_wheel" else 3 - lg
                sw[ar[il], wl[il]] = 0.0
            if extra in ("diag_same", "side_same", "axle_same"):   # second dead actuator: same joint type on another leg
                perm = {"diag_same": [3, 2, 1, 0], "side_same": [2, 3, 0, 1], "axle_same": [1, 0, 3, 2]}[extra]
                pair = torch.tensor([next(b for b in range(nact) if kind[b] == kind[a] and LEGS.index(names[b][:2]) == perm[LEGS.index(names[a][:2])])
                                     for a in range(nact)], device=dev)
                f2 = pair[fact]
                i2 = f2 < nl
                sl[ar[i2], f2[i2]] = 0.0
                if sw is not None:
                    sw[ar[~i2], f2[~i2] - nl] = 0.0
        legs._effort_scale[:] = sl
        if sw is not None:
            wheels._effort_scale[:] = sw
        robot.write_joint_damping_to_sim(damp)
        if ftype == "hardlock":
            hardlock_restore()   # the lock itself is engaged in the rollout loop at t == onset (needs the angle q0)
        if ftype == "lock" and active:
            if os.environ.get("W_LOCK_VT0", "0") == "1":   # diagnostic: explicitly zero the PhysX velocity targets
                robot.root_physx_view.set_dof_velocity_targets(torch.zeros_like(robot.data.joint_pos), robot._ALL_INDICES)
            physx_diag("lock")
        env._set_context()
        return env.get_context().to(dev).clone()

    zero_mask = torch.zeros((n, 1), device=dev)
    kp_orig = legs.stiffness.clone(); kd_orig = legs.damping.clone()
    rmask = torch.ones((n, 1), device=dev) if getattr(ac, "act_inference_robust", False) else zero_mask   # DR models act with their robust actor
    # ---- ca_eval: action layout (columns of the 16-dim action), fall-rule bodies, mode parsing ----
    aterms = u.action_manager.active_terms; adims = u.action_manager.action_term_dim
    col_leg, col_kind, col_wheel, col_left = [], [], [], []
    for tn, td in zip(aterms, adims):
        tm = u.action_manager.get_term(tn)
        jids = tm._joint_ids if not isinstance(tm._joint_ids, slice) else list(range(robot.num_joints))
        for jid in list(jids)[:td]:
            nm = robot.joint_names[int(jid)]
            col_leg.append(LEGS.index(nm[:2])); col_left.append(nm[1] == "L")
            k_ = "hip" if "hip" in nm else "thigh" if "thigh" in nm else "calf" if "calf" in nm else "wheel"
            col_kind.append(k_); col_wheel.append(k_ == "wheel")
    col_leg = torch.tensor(col_leg, device=dev); col_wheel = torch.tensor(col_wheel, device=dev)
    col_left = torch.tensor(col_left, device=dev)
    MASKACT = E("W_MASK_ACTION", "0") == "1"   # 12-10 S7.37: actions of dead actuators set to 0 from the onset on (as in training)
    if MASKACT:
        assert MASK is not None and MFAULT == "dead", "W_MASK_ACTION needs W_DMASK with dead faults"
        _jl = []
        for tn, td in zip(aterms, adims):
            j_ = u.action_manager.get_term(tn)._joint_ids
            j_ = list(range(robot.num_joints)) if isinstance(j_, slice) else [int(x) for x in j_]
            _jl += j_[:td]
        MCOL = torch.zeros((n, len(_jl)), dtype=torch.bool, device=dev)
        for i_, j_ in enumerate(act_j.tolist()):
            MCOL[:, _jl.index(int(j_))] = MASK[:, i_]
        print(f"[CM] W_MASK_ACTION=1: masked action entries per env min/max {int(MCOL.sum(1).min())}/{int(MCOL.sum(1).max())}, from step {onset}", flush=True)
    crouch_vec = torch.tensor([0.0 if k_ == "wheel" else FB_CR[["hip", "thigh", "calf"].index(k_)] for k_ in col_kind], device=dev)
    # 12-07 step 4: mode "sw" = this model before onset, a second (specialist) policy from onset on (oracle switch).
    # W_SWITCH_CK = checkpoint of the specialist (same actor-critic class, i.e. both domain_rand); its own obs normaliser is used.
    ac2 = norm2 = None
    SWAP = os.environ.get("W_SWAP_CK", "")   # 12-10 S7.41 (default off)
    assert not (SWAP and os.environ.get("W_SWITCH_CK")), "W_SWAP_CK and W_SWITCH_CK are exclusive"
    if os.environ.get("W_SWITCH_CK") or SWAP:
        import copy
        sd2 = torch.load(os.environ.get("W_SWITCH_CK") or SWAP, map_location=dev, weights_only=False)
        # GramActorCritic keeps parameter iterators as attributes (ac_params / ac_adapt_params / ac_robust_params / opt_params =
        # itertools.chain(...), context_params / history_params = <module>.parameters() generators; gram_actor_critic.py ~l.383-428).
        # deepcopy cannot copy generators -> set every iterator attribute aside during the copy (only the training optimiser
        # uses them), then put them back on the original.
        import collections.abc
        held_ = {k_: v_ for k_, v_ in ac.__dict__.items() if isinstance(v_, collections.abc.Iterator)}
        for k_ in held_:
            del ac.__dict__[k_]
        print("[CA] switch: iterator attributes set aside for the copy:", sorted(held_), flush=True)
        try:
            ac2 = copy.deepcopy(ac)
        finally:
            ac.__dict__.update(held_)
        mk_ = ac2.load_state_dict(sd2["model_state_dict"], strict=False); ac2.eval()
        print("[CA] switch policy state dict: missing", list(mk_.missing_keys)[:8], "unexpected", list(mk_.unexpected_keys)[:8], flush=True)
        norm2 = copy.deepcopy(runner.obs_normalizer)
        if "obs_norm_state_dict" in sd2:
            norm2.load_state_dict(sd2["obs_norm_state_dict"])
        norm2.eval()
        if getattr(ac2, "legshare", False):   # 12-10 S7.41: the shared-leg actor de-normalises with its own normaliser
            ac2.actor._norm[0] = norm2
        if getattr(ac2, "mirror_avg", False):
            ac2._ma_norm[0] = norm2
        print("[CA] switch policy loaded:", os.environ.get("W_SWITCH_CK") or SWAP, "| own obs normaliser:", "obs_norm_state_dict" in sd2, flush=True)
    print("[CA] action columns:", list(zip(range(len(col_kind)), col_kind, col_leg.tolist(), col_left.tolist())), flush=True)
    if MASK is not None:
        deadleg = torch.zeros((n, 4), dtype=torch.bool, device=dev)
        for a_ in range(nact):
            deadleg[:, int(act_leg[a_])] |= MASK[:, a_]
    else:
        deadleg = torch.zeros((n, 4), dtype=torch.bool, device=dev)
        if ftype != "none":
            deadleg[ar, act_leg[fact]] = True
    dead_cols = deadleg[:, col_leg] & (~col_wheel)[None, :]       # (n, 16) leg columns of legs with a dead actuator
    fb_ids, fb_names = sensor.find_bodies("base|.*hip|.*thigh|Head_upper|Head_lower")
    rb_ids = torch.tensor([robot.find_bodies("^" + nm + "$")[0][0] for nm in fb_names], device=dev)
    fb_ids = torch.tensor(fb_ids, device=dev)
    print("[CA] fall-rule bodies:", fb_names, flush=True)
    WRAD = 0.086

    def parse_mode(m_):
        if m_.startswith("fb_"):
            return "gram", m_
        lat_, _, ov_ = m_.partition("+")
        return lat_, ov_

    def dims_of(s_):
        return [int(x) for x in s_.split(".") if x != ""]

    def safe(m_):
        return m_.replace(":", "_").replace(".", "d").replace("+", "P")
    res = {"checkpoint": ckpt, "task": args_cli.task, "fault": ftype, "set": fset, "onset": onset, "num_envs": n,
           "actuators": names, "kind": kind, "wrench": os.environ.get("WRENCH", ""), "extra": extra, "modes": {}}
    npz = {"fact": fact.cpu().numpy(), "act_leg": act_leg.cpu().numpy()}
    lim = robot.data.soft_joint_pos_limits[0, leg_j].cpu().numpy(); npz["jlim"] = lim; npz["jdefault"] = robot.data.default_joint_pos[0, leg_j].cpu().numpy()

    for mode in modes:
        lat_mode, ov_mode = parse_mode(mode)
        smode = safe(mode)
        with torch.inference_mode():
            random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)
            gstate["t"] = 0
            legs.stiffness[:] = kp_orig; legs.damping[:] = kd_orig
            if MIRK:   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE: mirror the startup draws of env i into env i + K
                mirp = mirp or MirrorPair(u, robot, legs, wheels, base_leg, base_wheel, MIRK)
                mirp.params()
            if PASSIVE:   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE / P0-7: no passive resistance before the fault onset
                assert onset > 0 and MASK is not None, "W_P0_PASSIVE needs W_DMASK and W_ONSET > 0"
                set_passive(robot, Mart, PASSIVE, False, verbose=(mode == modes[0]))
            ctx = set_fault(onset <= 0)
            ctx0 = ctx.clone()
            fall_link = torch.full((n,), -1, device=dev, dtype=torch.long); low_link = torch.full((n,), -1, device=dev, dtype=torch.long)
            TSON = CA_TS and (mode in CA_TSMODES or "all" in CA_TSMODES)
            TSKS = list(range(0, T, CA_TSK)); cats = {}
            if TSON:
                nz_ = ac.num_latent if hasattr(ac, "num_latent") else 8
                for k_, w_ in (("alpha", 1), ("zb", 8), ("zt", 8), ("cmd", 3), ("vel", 3), ("wxy", 2), ("g", 3), ("h", 1), ("sat", 1), ("val", 1), ("up", 1)):
                    cats[k_] = torch.zeros((n, len(TSKS), w_), device=dev, dtype=torch.float16)
            cwin = {k: torch.zeros(n, device=dev) for k in ("alpha", "terr", "wx", "wy", "tilt", "sat", "val", "adiff", "cnt")}
            val_ok = {"v": True}; cext = {}
            if CMDSET:
                cmd_fix["v"] = cmd_init.clone(); rgen.manual_seed(1000 + (int(RSCEN) if RSCEN else 7))
            if BWR:
                bw_F = torch.tensor(BWR[:3], device=dev).expand(n, 1, 3).contiguous(); bw_T = torch.tensor(BWR[3:], device=dev).expand(n, 1, 3).contiguous()
            alive = torch.ones(n, device=dev)
            ddiag = None
            if DIAG and mode == modes[0]:
                import sys as _sys
                _sys.path.insert(0, E("W_CMAP_DIR", "/path/to/ws/gram_innov/scripts/cmap"))
                from dead_diag import DeadDiag
                nf_ids, nf_names = sensor.find_bodies("^(?!.*_foot$).*")
                ddiag = DeadDiag(robot, sensor, Mart, act_j, kind, nf_ids, nf_names, onset, T, u.scene.env_origins[:, 2])
                print("[CM] W_DIAG on; non-wheel bodies sensed:", nf_names, "| W_ZEROACT", ZEROACT, flush=True)
            tot = torch.zeros(n, device=dev); post = torch.zeros(n, device=dev); steps = torch.zeros(n, device=dev)
            acc = {"height": torch.zeros(n, device=dev), "tilt": torch.zeros(n, device=dev),
                   "vel_err": torch.zeros(n, device=dev), "speed": torch.zeros(n, device=dev),
                   "wheel_speed": torch.zeros((n, len(wheel_j)), device=dev), "wheel_tau": torch.zeros((n, len(wheel_j)), device=dev),
                   "leg_tau": torch.zeros((n, nl), device=dev), "foot_fz": torch.zeros((n, 4), device=dev),
                   "foot_duty": torch.zeros((n, 4), device=dev), "alpha": torch.zeros(n, device=dev),
                   "cmd": torch.zeros((n, 3), device=dev), "vel": torch.zeros((n, 3), device=dev), "jpos": torch.zeros((n, nl), device=dev),
                   "jpos_sq": torch.zeros((n, nl), device=dev), "wheel_vel": torch.zeros((n, len(wheel_j)), device=dev),
                   "wheel_tau_s": torch.zeros((n, len(wheel_j)), device=dev), "leg_tau_s": torch.zeros((n, nl), device=dev),
                   "fj_dev": torch.zeros(n, device=dev),
                   "cmd_orig": torch.zeros((n, 3), device=dev), "verr_orig": torch.zeros(n, device=dev),
                   "werr_orig": torch.zeros(n, device=dev), "werr": torch.zeros(n, device=dev),
                   "ex": torch.zeros(n, device=dev), "ey": torch.zeros(n, device=dev), "ez": torch.zeros(n, device=dev),
                   "wx2": torch.zeros(n, device=dev), "wy2": torch.zeros(n, device=dev), "gx": torch.zeros(n, device=dev),
                   "gy": torch.zeros(n, device=dev), "gx2": torch.zeros(n, device=dev), "gy2": torch.zeros(n, device=dev),
                   "jdev": torch.zeros(n, device=dev), "sat": torch.zeros(n, device=dev), "jlim": torch.zeros(n, device=dev),
                   "arate": torch.zeros(n, device=dev)}
            a_prev = None
            xc_buf = None; xc_last_a = None; xc_cnt = None; moe_h = None; moe_f = None; moe_lc = None; xc_ffw = None   # mode xc (EXP-I closed loop): rolling [raw obs, previous action] history
            dets = None   # 12-11 S7.50 detector instances of this mode (W_DET=1 and mode det / detv / deto only)
            TS_K = list(range(249, T - 1, 250))
            ts = {k: torch.zeros((n, len(TS_K)), device=dev) for k in ("disp", "yaw", "jdev", "h", "wcreep", "wvel", "znorm", "zdrift", "alpha", "up")} if TSER else {}
            z0 = None
            wcreep = torch.zeros(n, device=dev); p0 = None; yaw_0 = None
            cc["on"] = False
            cmd_onset = torch.zeros((n, 3), device=dev)
            onst = torch.zeros((n, 29), device=dev)
            sums = {k: torch.zeros(n, device=dev) for k in ("trk_orig", "trk_clip", "prog")}
            lat_s, lat_v, lat_c = None, torch.zeros(n, device=dev), torch.zeros(n, device=dev)
            fj_dev_max = torch.zeros(n, device=dev)
            q0 = torch.zeros(n, device=dev)
            # mechanism sums (divided by their own counts at the end, not by steps)
            ms = {}
            if MECH:
                z4 = lambda: torch.zeros((n, 4), device=dev)
                ms = {k: z4() for k in ["fx_h", "fy_h", "fz", "c", "rm", "rm2", "rabs", "rhor", "pt", "pt2", "rm_pt", "pc", "pc2", "rm_pc",
                                        "miss_t", "miss_c", "tau", "fxr", "tau2", "fxr2", "tau_fxr", "dxt", "dzt", "dxc", "dzc",
                                        "fx_c", "fz_c", "tau_c"]}
                for th in THR:
                    ms[f"rabs_gt{th}"] = z4()
                for k in ["g_sfx", "g_ax", "g_sfx_ax", "g_sfx2", "g_ax2", "g_n"]:
                    ms[k] = torch.zeros(n, device=dev)
            vprev = torch.zeros(n, device=dev)
            rtrace, atrace = [], []
            # capability-map per-mode state
            tfall = torch.full((n,), -1, device=dev, dtype=torch.long)
            fail_pg = torch.zeros((n, 3), device=dev); fail_h = torch.zeros(n, device=dev); fail_v = torch.zeros((n, 3), device=dev)
            fail_fn = torch.zeros((n, 4), device=dev)
            power = torch.zeros(n, device=dev)
            # (12-06 fix) the last step T-1 is the time-out step: the env is reset inside step(), so its robot state is the
            # reset pose and wl is 0 -> 'upright at 20 s' was always 0. Record the end value at T-2 (19.96 s) instead.
            up_at = {250: torch.zeros(n, device=dev), 500: torch.zeros(n, device=dev), T - 2: torch.zeros(n, device=dev)}
            up_run = torch.zeros(n, device=dev); t_rec = torch.full((n,), -1, device=dev, dtype=torch.long)
            win = {k: torch.zeros(n, device=dev) for k in ("verr_5_10", "n_5_10", "verr_10_20", "n_10_20", "prog_5_20", "upfrac")}
            p0r = P0Rec(n, T, onset, dev, int(E("W_P0_B2", "550"))) if P0 else None   # 12-11 P0-2 W_P0
            q0a = torch.zeros((n, robot.num_joints), device=dev)
            if TERMBASE:   # §7.13 per-robot logging (alive, non-reset steps)
                tb = {k: torch.zeros((n, 4), device=dev) for k in ("hipc", "thighc", "calfc", "footc")}
                tb["headc"] = torch.zeros(n, device=dev)
                if "_tb_ids2" not in globals():
                    _cid = [sensor.find_bodies(f"{L}_calf")[0][0] for L in LEGS]; _fid = [sensor.find_bodies(f"{L}_foot")[0][0] for L in LEGS]
                    _hd = sensor.find_bodies("Head_.*")[0]
                    globals()["_tb_ids2"] = (torch.tensor(_cid, device=dev), torch.tensor(_fid, device=dev), torch.tensor(_hd, device=dev))
                    print("[CM] W_TERMBASE logging bodies calf", [sensor.body_names[i] for i in _cid], "foot", [sensor.body_names[i] for i in _fid],
                          "head", [sensor.body_names[i] for i in _hd], flush=True)
                tb.update({k: torch.zeros(n, device=dev) for k in ("anyc", "nf", "h820", "g820", "n820", "hend", "tiltend", "v520", "n520")})
                tb["tevalfall"] = torch.full((n,), -1, device=dev, dtype=torch.long)
                if "_tb_ids" not in globals():
                    _hid = [sensor.find_bodies(f"{L}_hip")[0][0] for L in LEGS]; _tid = [sensor.find_bodies(f"{L}_thigh")[0][0] for L in LEGS]
                    globals()["_tb_ids"] = (torch.tensor(_hid, device=dev), torch.tensor(_tid, device=dev))
                    print("[CM] W_TERMBASE logging bodies hip", [sensor.body_names[i] for i in _hid], "thigh", [sensor.body_names[i] for i in _tid],
                          "| eval fall bodies", fb_names, flush=True)
            aq = []   # action delay queue
            obs, _ = env.reset()
            if MIRK:   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE: mirrored post-reset state / command, fresh observation for the mirrored envs
                mirp.state()
                _jm = torch.zeros(n, dtype=torch.bool, device=dev); _jm[mirp.jj] = True
                obs = torch.where(_jm[:, None], u.observation_manager.compute()["policy"].to(obs.device), obs)
                print(f"[P0] mirror pair check {mode}: pairs {len(mirp.ii)} K {MIRK} | max abs diff after write {mirp.check(ctx)}", flush=True)
            if INIT:
                from isaaclab.utils.math import quat_from_euler_xyz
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
                cy_, sy_ = torch.cos(yaw0), torch.sin(yaw0)
                vx_, vy_ = init_spec.get("vx", 0.0), init_spec.get("vy", 0.0)
                vel[:, 0] = cy_ * vx_ - sy_ * vy_; vel[:, 1] = sy_ * vx_ + cy_ * vy_
                robot.write_root_pose_to_sim(pose); robot.write_root_velocity_to_sim(vel)
                u.scene.write_data_to_sim(); u.sim.forward(); u.scene.update(dt=0.0)
                if mode == modes[0]:
                    print("[CM] init written: pg_z env0..3", robot.data.projected_gravity_b[:4, 2].tolist(), "z", robot.data.root_pos_w[:4, 2].tolist(),
                          "| frac pg_z>-0.866 (tilted >30deg):", (robot.data.projected_gravity_b[:, 2] > -0.866).float().mean().item(),
                          "| v_w env0", robot.data.root_lin_vel_w[0].tolist(), flush=True)
            obs = corrupt(obs)
            obs_raw = obs
            obs = runner.obs_normalizer(obs).to(dev)
            oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
            oh = runner._update_observation_history(oh, obs, ar)
            unc = ac.calculate_uncertainty_metric(oh)
            for t in range(T):
                if FRAMES and (t in FRAMES or (min(FRAMES) - 100 <= t < min(FRAMES) and t % 5 == 0)) and mode == os.environ.get("W_FRAME_MODE", mode):   # 12-08: warm-up renders (the first render calls come out black / over-exposed)
                    import imageio
                    _vc = getattr(u, "viewport_camera_controller", None)
                    if _vc is not None:
                        _vc.update_view_to_asset_root("robot")
                    _img = u.render()
                    _fd = os.environ.get("W_FRAME_DIR", out + "_frames"); os.makedirs(_fd, exist_ok=True)
                    if t in FRAMES:
                        imageio.imwrite(os.path.join(_fd, f"{mode}_t{t:04d}.png"), _img)
                        print(f"[FRAME] {mode} t={t} env {os.environ.get('W_FRAME_ENV', '0')} -> {_fd}", flush=True)
                if t == onset:
                    if onset > 0:
                        ctx = set_fault(True)
                    if PASSIVE:   # 12-11 P0-2b W_P0_MIRPAIR/W_P0_PASSIVE / P0-7: passive resistance on the dead joints from the onset on
                        set_passive(robot, Mart, PASSIVE, True, verbose=(mode == modes[0]))
                    q0 = robot.data.joint_pos[ar, fj].clone()
                    q0a = robot.data.joint_pos.clone()
                    onst = torch.cat([cmd_term.get_command("base_velocity")[:, :3], robot.data.root_lin_vel_b, robot.data.root_ang_vel_b,
                                      (robot.data.root_pos_w[:, 2] - u.scene.env_origins[:, 2])[:, None], robot.data.projected_gravity_b,
                                      robot.data.joint_pos[:, act_j[:12]], sensor.data.net_forces_w[:, foot_ids, 2]], 1).clone()
                    if ftype == "hardlock":
                        if MASK is not None:
                            hardlock_engage_mask(q0a); physx_diag("hardlock-mask")
                        else:
                            hardlock_engage(q0)
                if MASK is not None and t == onset + 20 and mode == modes[0]:
                    tq = robot.data.applied_torque.abs(); dqm = (robot.data.joint_pos - q0a).abs()
                    print(f"[CM] mask check t={t}: |applied tau| masked {tq[Mart].mean().item():.4f} unmasked {tq[~Mart].mean().item():.3f}"
                          f" | |q-q0| masked mean {dqm[Mart].mean().item():.4f} | strength legs masked {legs._effort_scale[MASK[:, :nl]].mean().item() if MASK[:, :nl].any() else -1:.3f}", flush=True)
                if t == push_t:
                    v_ = robot.data.root_vel_w.clone()
                    qw, qx, qy, qz = robot.data.root_quat_w.unbind(-1)
                    yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                    v_[:, 0] += torch.cos(yw) * push_v[0] - torch.sin(yw) * push_v[1]
                    v_[:, 1] += torch.sin(yw) * push_v[0] + torch.cos(yw) * push_v[1]
                    v_[:, 5] += push_v[2]
                    if mode == modes[0]:
                        print(f"[CM] push t={t} v_w before env0 {robot.data.root_vel_w[0].tolist()} after {v_[0].tolist()}", flush=True)
                    robot.write_root_velocity_to_sim(v_)
                if t in CMDSEQ and t != min(CMDSEQ):
                    cmd_fix["v"][:] = torch.tensor(CMDSEQ[t], device=dev); vterm.vel_command_b[:] = cmd_fix["v"]
                    if mode == modes[0]:
                        print(f"[CM] command sequence t={t}: {vterm.vel_command_b[0].tolist()}", flush=True)
                if CMDRAND and t > 0 and t % CMDRAND == 0:
                    cmd_fix["v"] = rand_cmd(n); vterm.vel_command_b[:] = cmd_fix["v"]
                if t == DOFF:
                    if BWR:
                        bw_F = torch.zeros_like(bw_F); bw_T = torch.zeros_like(bw_T)
                    if MASK is not None or ftype != "none":
                        ctx = set_fault(False)
                    if mode == modes[0]:
                        print(f"[CM] disturbance removed at t={t} (wrench 0, faults healed); strength legs min {legs._effort_scale.min().item():.2f}", flush=True)
                if RSCEN:
                    pm_ = rs["push_t"] == t
                    if pm_.any():
                        v_ = robot.data.root_vel_w.clone()
                        qw, qx, qy, qz = robot.data.root_quat_w.unbind(-1)
                        yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                        v_[pm_, 0] += (torch.cos(yw) * rs["push"][:, 0] - torch.sin(yw) * rs["push"][:, 1])[pm_]
                        v_[pm_, 1] += (torch.sin(yw) * rs["push"][:, 0] + torch.cos(yw) * rs["push"][:, 1])[pm_]
                        robot.write_root_velocity_to_sim(v_)
                if CMDSET and t == CMDSTOP:
                    cmd_fix["v"] = torch.zeros_like(cmd_fix["v"]); vterm.vel_command_b[:] = cmd_fix["v"]
                    if mode == modes[0]:
                        print(f"[CM] command stopped at t={t}: {vterm.vel_command_b[0].tolist()}", flush=True)
                if CMDSET and t == CMDREV:
                    cmd_fix["v"] = -cmd_fix["v"]; vterm.vel_command_b[:] = cmd_fix["v"]
                    if mode == modes[0]:
                        print(f"[CM] command reversed at t={t}: {vterm.vel_command_b[0].tolist()}", flush=True)
                    cmd_onset = (cc_orig if CCLIP else cmd_term.get_command("base_velocity")).clone()
                    if CCLIP:
                        cc["on"] = True
                        _apply_cc()   # obs of this step was built with the unclipped command; reward/obs from here on see the clip
                if (CCLIP or GRID) and t in (onset, onset + 100) and mode == modes[0]:
                    cv = cmd_term.get_command("base_velocity")
                    print(f"[W] cmdclip t={t}: orig |v| mean/max", cc_orig.abs().mean(0).tolist(), cc_orig.abs().max(0)[0].tolist(),
                          "| clipped |v| mean/max", cv.abs().mean(0).tolist(), cv.abs().max(0)[0].tolist(), flush=True)
                if t == onset + 50 and ftype in ("lock", "hardlock"):
                    physx_diag(f"{ftype} t=onset+50")
                gstate["t"] = t
                # one randn call per step in every mode (paired rollouts): history latent, its epinet variance -> alpha
                zt = ac.encode_context(ctx)
                if ac.history_epinet:
                    la_all, zb, _ = ac.encode_history_epinet(oh)
                    var_ = la_all.var(dim=0).sum(dim=-1)
                    alpha = torch.exp(-ac.history_epinet_scale_param * (var_ - ac.history_epinet_shift_param).clamp(min=0))
                else:   # domain_rand / robust_rl models (M0, M3): single robust policy, latent unused
                    zb = torch.zeros_like(zt); alpha = torch.ones(n, device=dev)
                zg = alpha[:, None] * zb
                # mode sw = switch to the specialist at onset; swdN = switch N steps (0.02 s each) after onset (M3 drives until then)
                sw_at = onset if lat_mode == "sw" else (onset + int(lat_mode[3:]) if lat_mode.startswith("swd") else None)
                if lat_mode in ("gram", "gram2", "sw") or lat_mode.startswith("swd"):
                    z = zg
                elif lat_mode.startswith("td:"):     # teacher latent, but only from onset + N steps (identification delay)
                    z = zg if t < onset + int(lat_mode[3:]) else zt
                elif lat_mode.startswith("xc"):
                    # EXP-I closed loop: context with the 16 motor entries from the classifier (dead -> -5 like the true context;
                    # predicted ok -> the true value if that motor is ok, else 0 = strength 1.0); other context entries stay true.
                    if xc_last_a is None:
                        xc_last_a = torch.zeros((n, nact), device=dev)
                    f_ = torch.cat([obs_raw.to(dev).float(), xc_last_a], -1)
                    xc_buf = f_[:, None].repeat(1, XC["H"], 1) if xc_buf is None else torch.cat([xc_buf[:, 1:], f_[:, None]], 1)
                    if XC["gru"]:
                        pr_ = torch.sigmoid(XC["net"](((xc_buf[:, -min(t + 1, XC["H"]):] - XC["mu"]) / XC["sd"])))
                    else:
                        pr_ = torch.sigmoid(XC["net"](((xc_buf - XC["mu"]) / XC["sd"]).reshape(n, -1)))
                    praw_ = pr_ > 0.5
                    if xc_ffw is None:
                        xc_ffw = torch.zeros(n, dtype=torch.bool, device=dev)
                    if t < XC["H"]:
                        xc_ffw |= praw_.any(-1) & ~(ctx[:, -nact:] < -1.5).any(-1) & (alive > 0)
                    if t < XC["H"]:   # warm-up: no decision until the history holds H real steps
                        praw_ = torch.zeros_like(praw_); pr_ = torch.zeros_like(pr_)
                    cm_ = ctx[:, -nact:]
                    if xc_cnt is None:
                        xc_cnt = torch.zeros((n, nact), dtype=torch.long, device=dev); xc_lat = torch.zeros((n, nact), dtype=torch.bool, device=dev)
                        xc_tc = torch.full((n,), -1, dtype=torch.long, device=dev); xc_tff = torch.full((n,), -1, dtype=torch.long, device=dev)
                        xc_fin = torch.zeros((n, nact), dtype=torch.bool, device=dev)
                    NL_ = int(lat_mode[3:]) if lat_mode.startswith("xcl") else 0
                    if NL_ > 0:
                        xc_cnt = (xc_cnt + 1) * praw_.long(); xc_lat |= xc_cnt >= NL_; pdead = xc_lat
                    else:
                        pdead = praw_
                    tdt_ = cm_ < -1.5; al_ = alive > 0
                    nc_ = (xc_tc < 0) & al_ & (pdead == tdt_).all(-1) & (t >= onset); xc_tc[nc_] = t - onset
                    nf_ = (xc_tff < 0) & al_ & (pdead & ~tdt_).any(-1); xc_tff[nf_] = t
                    xc_fin = torch.where(al_[:, None], pdead, xc_fin)
                    ctx_hat = ctx.clone()
                    ctx_hat[:, -nact:] = torch.where(pdead, torch.full_like(cm_, -5.0), torch.where(cm_ < -1.5, torch.zeros_like(cm_), cm_))
                    if lat_mode == "xcp":   # 12-08 P6: classifier probabilities (same mapping as the P6 training rollouts)
                        ctx_hat[:, -nact:] = pr_ * (-5.0) + (1 - pr_) * torch.where(cm_ < -1.5, torch.zeros_like(cm_), cm_)
                    z = ac.encode_context(ctx_hat)
                    if lat_mode == "xcv":   # 12-08 P6b step 1: classifier runs and is logged, but the policy gets the TRUE context
                        z = zt
                    if t in (50, 150, onset - 1, onset + 10, onset + 50, T - 1):
                        td_ = cm_ < -1.5
                        print(f"[CA] {mode} t={t}: whole vector right {(pdead == td_).all(-1).float().mean().item():.3f}, "
                              f"false alarm on faultless robots {pdead[~td_.any(-1)].any(-1).float().mean().item() if (~td_.any(-1)).any() else float('nan'):.3f}", flush=True)
                elif DET and (lat_mode in ("det", "detv", "deto", "fa") or lat_mode.startswith("deto:")):   # 12-11 S7.50 torque-residual detector (v2: deto:D)
                    if dets is None:
                        _ll = torch.as_tensor(legs.effort_limit, device=dev).float().reshape(-1, nl).expand(n, nl)
                        _lim = torch.cat([_ll, torch.as_tensor(wheels.effort_limit, device=dev).float().reshape(-1, nact - nl).expand(n, nact - nl)], -1) if wheels is not None else _ll
                        if DETP["stat"] == "cusum" and lat_mode != "fa":   # 12-11 S7.50 v2
                            _acts = [legs] + ([wheels] if wheels is not None else [])
                            _clipf = lambda c_: dc_clip(c_, _acts)
                            _chkf = lambda c_: dc_clip(c_, _acts, scale=torch.cat([a_._effort_scale for a_ in _acts], -1))
                            _sc0 = torch.cat([a_._effort_scale for a_ in _acts], -1)
                            assert lat_mode == "detv" or (len(DETNL) == 1 and DET2["h"] > 0), "det / deto with cusum: one noise / lag setting and W_DET_H"
                            dets = [Cusum(n, nact, _lim, DET2["sigma"], DETNL, DET2["mlag"], DET2["hs"] if lat_mode == "detv" else [DET2["h"]], onset, _clipf,
                                          dead_mask=MASK, seed=DETP["seed"], dev=dev, h_close=(DET2["h"] if DET2["h"] > 0 else None), n_legs=nl, scale0=_sc0, chkf=_chkf)]
                            if lat_mode == "detv" and DETP["grid"]:
                                dets.append(DetGrid(n, nact, _lim, DETP["grid"], DETP["grid_f"], DETP["grid_s"], DETNL[:1], onset, ratio=DETP["ratio"],
                                                    seed=DETP["seed"] + 7, dev=dev, aligns=DETP["align"]))
                        elif lat_mode == "fa":
                            dets = [FalseAlarm(n, nact, DETP["fa"][0], DETP["fa"][1], seed=DETP["seed"], dev=dev, mask=MASK)]
                        elif lat_mode == "detv" and DETP["grid"]:
                            dets = [DetGrid(n, nact, _lim, DETP["grid"], DETP["grid_f"], DETP["grid_s"], DETNL, onset, ratio=DETP["ratio"], seed=DETP["seed"], dev=dev, aligns=DETP["align"])]
                        else:
                            assert lat_mode == "detv" or len(DETNL) == 1, "det / deto take one noise / lag setting"
                            dets = [DetRule(n, nact, _lim, DETP["win"], DETP["floor"], DETP["ratio"], nz_, lg_, onset, dead_mask=MASK, seed=DETP["seed"] + 1000 * i_,
                                            dev=dev, floor_w=DETP["floor_w"], n_legs=nl, cal_wins=DETP["cal_wins"], stat=DETP["stat"], align=DETP["align"][0]) for i_, (nz_, lg_) in enumerate(DETNL)]
                        print(f"[DET] {mode}: {type(dets[0]).__name__} x{len(dets)} | step_dt {u.step_dt} s | effort limit legs {_lim[0, :nl].tolist()} wheels {_lim[0, nl:].tolist()}", flush=True)
                    cm_ = ctx[:, -nact:]
                    ctx_hat = ctx.clone()
                    if DEPDET:   # 12-12 D1 W_P0_DEPDET: start from the deployable input (mass / friction / joint bias nominal)
                        ctx_hat = deploy_context(env, ctx, nact)
                        if t == 0:
                            print(f"[P0] W_P0_DEPDET {mode}: ctx_hat non-motor entries env 0 {[round(x, 3) for x in ctx_hat[0, :3].tolist()]}, "
                                  f"spread over envs {(ctx_hat[:, :-nact] - ctx_hat[:1, :-nact]).abs().max().item():.1e}; true spread "
                                  f"{(ctx[:, :-nact] - ctx[:1, :-nact]).abs().max().item():.3f}", flush=True)
                    if lat_mode == "det":
                        ctx_hat[:, -nact:] = dets[0].context_entries()
                    elif lat_mode == "deto":
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t)
                    elif lat_mode.startswith("deto:"):   # 12-11 S7.50 P1-6: true dead flags from onset + D policy steps, healthy nominal
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t - int(lat_mode[5:]))
                    elif lat_mode == "fa":
                        ctx_hat = dets[0].apply(ctx_hat, t, nact)
                    z = ac.encode_context(ctx_hat)
                    if t in (0, onset - 1, onset + 10, onset + 50, T - 2):
                        _td = cm_ < -1.5
                        print(f"[DET] {mode} t={t}: flagged frac {dets[0].flag.float().mean().item():.4f} | whole vector right {(dets[0].flag == _td).all(-1).float().mean().item():.3f}"
                              f" | |true healthy ctx| max {(cm_[~_td].abs().max().item() if (~_td).any() else 0.0):.3f} | ctx_hat motor entries != true "
                              f"{(ctx_hat[:, -nact:] != cm_).float().mean().item():.4f}", flush=True)
                elif lat_mode == "hist":   # 12-11 S7.47 RJF: deployment latent from the student history estimator (Kim et al.)
                    z = ac.encode_history(oh)
                elif lat_mode == "moe":
                    z = zg   # placeholder: the GRAM action is replaced below
                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)
                elif lat_mode in ("mlr", "mfb", "mlrfb", "mll"):
                    z = zt   # replaced below by the mirrored context latent
                elif P0 and lat_mode == "dep":   # 12-11 P0-2 W_P0: deployable input
                    ctx_hat = deploy_context(env, ctx, nact); z = ac.encode_context(ctx_hat)
                    if t in (0, onset - 1, onset + 1, onset + 50):
                        _dd = (ctx[:, -nact:] < -1.5)
                        print(f"[P0] dep t={t}: entries != true ctx {(ctx_hat != ctx).float().mean().item():.4f} | motor entries == true where dead "
                              f"{bool((ctx_hat[:, -nact:][_dd] == ctx[:, -nact:][_dd]).all())} | distinct motor values {torch.unique(ctx_hat[:, -nact:]).tolist()}"
                              f" | ctx_hat[0, :2] {ctx_hat[0, :2].tolist()}", flush=True)
                elif lat_mode == "full":
                    z = zt
                elif lat_mode == "a1":
                    z = zb
                elif lat_mode.startswith("po:"):
                    z = zg.clone(); dd_ = dims_of(lat_mode[3:]); z[:, dd_] = zt[:, dd_]
                elif lat_mode.startswith("pox:"):
                    z = zt.clone(); dd_ = dims_of(lat_mode[4:]); z[:, dd_] = zg[:, dd_]
                else:
                    raise ValueError(mode)
                if lat_mode in ("mlr", "mfb", "mlrfb", "mll"):
                    _seq = {"mlr": ["lr"], "mfb": ["fb"], "mlrfb": ["lr", "fb"], "mll": ["lr", "lr"]}[lat_mode]
                    _MR = globals().setdefault("_MIRROR_MAPS", {})
                    if not _MR:
                        def _jm(lp, sg):
                            pm = [T * 4 + lp[L] for T in range(4) for L in range(4)]; sv = [sg[T] for T in range(4) for L in range(4)]
                            return pm, sv
                        for nm_, lp_, sg_, ang_, grav_, cmd_ in (("lr", [1, 0, 3, 2], [-1, 1, 1, 1], [-1, 1, -1], [1, -1, 1], [1, -1, -1]),
                                                               ("fb", [2, 3, 0, 1], [1, -1, -1, -1], [1, -1, -1], [-1, 1, 1], [-1, 1, -1])):
                            pm, sv = _jm(lp_, sg_)
                            op = list(range(9)) + [9 + i for i in pm[:12]] + [21 + i for i in pm] + [37 + i for i in pm]
                            os_ = ang_ + grav_ + cmd_ + sv[:12] + sv + sv
                            cp = [0, 1] + [2 + i for i in pm[:12]] + [14 + i for i in pm]
                            cs = [1, 1] + sv[:12] + [1] * 16
                            T_ = lambda v: torch.tensor(v, device=dev)
                            _MR[nm_] = {"op": T_(op), "os": T_(os_).float(), "ap": T_(pm), "as": T_(sv).float(), "cp": T_(cp), "cs": T_(cs).float()}
                        print(f"[CA] P8 mirror maps built; obs dim {obs_raw.shape[-1]} ctx dim {ctx.shape[-1]} act dim {nact}", flush=True)
                        assert obs_raw.shape[-1] == 53 and ctx.shape[-1] == 30 and nact == 16
                    om_ = obs_raw.to(dev).float(); cm2_ = ctx.float()
                    for k_ in _seq:
                        om_ = om_[:, _MR[k_]["op"]] * _MR[k_]["os"]; cm2_ = cm2_[:, _MR[k_]["cp"]] * _MR[k_]["cs"]
                    ac.update_distribution(runner.obs_normalizer(om_).to(dev), ac.encode_context(cm2_), rmask)
                    a = ac.action_mean.clone()
                    for k_ in _seq[::-1]:
                        a = a[:, _MR[k_]["ap"]] * _MR[k_]["as"]
                    if t in (onset - 1, onset + 50) and mode in ("mll",):
                        ac.update_distribution(obs, zt, rmask)
                        print(f"[CA] P8 check {mode} t={t}: |a(double mirror) - a(plain)| max {(a - ac.action_mean).abs().max().item():.2e}", flush=True)
                else:
                    if getattr(ac, "legshare", False):   # 12-08 S2: shared-leg actor reads the raw context; true info only
                        _xcls = (os.environ.get("W_XC_LS", "0") == "1" and lat_mode in ("xc", "xcp")) or (DET and (lat_mode in ("det", "detv", "deto", "fa") or lat_mode.startswith("deto:"))) or (P0 and lat_mode == "dep")   # 12-11 S7.47 E2: estimated context; S7.50 detector
                        assert lat_mode == "full" or _xcls, lat_mode
                        ac._ls_ctx = (ctx_hat if _xcls else ctx).float()
                        if _xcls and t in (onset - 1, onset + 50):
                            print(f"[CA] E2 W_XC_LS t={t}: shared-leg actor reads the estimated context; entries differing from the true context "
                                  f"{(ctx_hat != ctx).float().mean().item():.4f}", flush=True)
                    if getattr(ac, "mirror_avg", False):   # 12-09 S7.23: averaged actor needs the raw context; true info only
                        _madep = os.environ.get("W_P0_MAVG_DEP", "0") == "1" and P0 and lat_mode == "dep"   # 12-13: deployable (estimated) context, as legshare
                        assert lat_mode == "full" or _madep, lat_mode
                        ac._ma_ctx = (ctx_hat if _madep else ctx).float(); ac._ma_fromctx = True
                        if _madep and t in (onset - 1, onset + 50):
                            print(f"[CA] W_P0_MAVG_DEP t={t}: mirror-averaged actor reads the deployable context; entries differing from the true context "
                                  f"{(ctx_hat != ctx).float().mean().item():.4f}", flush=True)
                    ac.update_distribution(obs, z, rmask)
                    a = ac.action_mean.clone()
                    if lat_mode in ("moe", "xcmoe"):
                        assert MOE is not None, "set W_MOE_JIT"
                        if lat_mode == "moe":
                            dead_now = (MASK & (t >= onset)) if MASK is not None else torch.zeros((n, nact), dtype=torch.bool, device=dev)
                        else:
                            dead_now = pdead
                        hl_ = (~dead_now).float()
                        o_ = obs_raw.to(dev).float()
                        moe_pipe = MOE_CLIP > 0 or MOE_EMA > 0
                        if moe_pipe:   # 12-10 parity: the policy saw the CLAMPED previous action as its last action (0 at start)
                            if moe_lc is None:
                                moe_lc = torch.zeros((n, nact), device=dev); moe_f = torch.zeros((n, nact), device=dev)
                            o_ = o_.clone(); o_[:, -nact:] = moe_lc
                        if MOE_LV:     # 12-10 parity: true base linear velocity in front of the observation (moe_ft_env._build)
                            o_ = torch.cat([robot.data.root_lin_vel_b.to(dev).float(), o_], -1)
                        fr_ = torch.cat([o_.clamp(-100.0, 100.0), hl_], -1)
                        if moe_h is None:
                            moe_h = torch.zeros((n, MOE_H, fr_.shape[1]), device=dev)
                        moe_h = torch.cat([moe_h[:, 1:], fr_[:, None]], 1)
                        ix_ = moe_idx(hl_, act_leg)
                        a = MOE(torch.cat([moe_h.reshape(n, -1), ix_.float()[:, None]], -1)).clone()
                        if moe_pipe:   # 12-10 parity: authors' order clamp -> EMA; the env gets the filtered action
                            a_c_ = torch.clamp(a, -MOE_CLIP, MOE_CLIP) if MOE_CLIP > 0 else a
                            moe_f = MOE_EMA * a_c_ + (1.0 - MOE_EMA) * moe_f if MOE_EMA > 0 else a_c_
                            moe_lc = a_c_.clone(); a = moe_f.clone()
                        if t in (onset - 1, onset, onset + 50, T - 2):
                            print(f"[MOE] {mode} t={t}: expert-index histogram (alive envs) {torch.bincount(ix_[alive > 0], minlength=6).tolist()}"
                                  f" | |a| mean {a.abs().mean().item():.3f}", flush=True)
                    if os.environ.get("W_MIRCHK", "0") == "1" and lat_mode == "full":   # 12-08 S1 H1/H2 test: |mu(M o, M c) - M mu(o, c)|^2 per action dim
                        _MC = globals().setdefault("_MIRCHK", {})
                        if "op" not in _MC:
                            _lp = [1, 0, 3, 2]; _pm = [T * 4 + _lp[L] for T in range(4) for L in range(4)]; _sv = [[-1, 1, 1, 1][T] for T in range(4) for L in range(4)]
                            _MC["pm"] = torch.tensor(_pm, device=dev); _MC["sv"] = torch.tensor(_sv, device=dev).float()
                            _MC["op"] = torch.tensor(list(range(9)) + [9 + i for i in _pm[:12]] + [21 + i for i in _pm] + [37 + i for i in _pm], device=dev)
                            _MC["os"] = torch.tensor([-1, 1, -1, 1, -1, 1, 1, -1, -1] + _sv[:12] + _sv + _sv, device=dev).float()
                            _MC["cp"] = torch.tensor([0, 1] + [2 + i for i in _pm[:12]] + [14 + i for i in _pm], device=dev)
                            _MC["cs"] = torch.tensor([1, 1] + _sv[:12] + [1] * 16, device=dev).float()
                            assert obs_raw.shape[-1] == 53 and ctx.shape[-1] == 30 and a.shape[-1] == 16
                        if t == 0:
                            _MC["s"] = torch.zeros((2, n, 16), device=dev); _MC["c"] = torch.zeros((2, n), device=dev)
                        _om = obs_raw.to(dev).float()[:, _MC["op"]] * _MC["os"]; _cm = ctx.float()[:, _MC["cp"]] * _MC["cs"]
                        ac.update_distribution(runner.obs_normalizer(_om).to(dev), ac.encode_context(_cm), rmask)
                        _d = (ac.action_mean - a[:, _MC["pm"]] * _MC["sv"]).pow(2)
                        _w = (alive > 0).float(); _k = 0 if t < onset else 1
                        _MC["s"][_k] += _d * _w[:, None]; _MC["c"][_k] += _w
                        _VS = os.environ.get("W_MIRVARS", "")   # 12-08: alternative sign conventions, name:hip,thigh,calf,wheel:ang3:grav3:cmd3:perm(lr|id)|...
                        if _VS and t < onset:
                            _MV = globals().setdefault("_MIRVAR", {})
                            for _v in _VS.split("/"):
                                _nm, _js, _an, _gr, _cmv, _pr = _v.split(":")
                                if _nm not in _MV:
                                    _lp = [1, 0, 3, 2] if _pr == "lr" else [0, 1, 2, 3]; _sg = [float(x) for x in _js.split(",")]
                                    _pm = [T * 4 + _lp[L] for T in range(4) for L in range(4)]; _sv = [_sg[T] for T in range(4) for L in range(4)]
                                    _o3 = [float(x) for x in (_an + "," + _gr + "," + _cmv).split(",")]
                                    _MV[_nm] = dict(pm=torch.tensor(_pm, device=dev), sv=torch.tensor(_sv, device=dev).float(),
                                                    op=torch.tensor(list(range(9)) + [9 + i for i in _pm[:12]] + [21 + i for i in _pm] + [37 + i for i in _pm], device=dev),
                                                    os=torch.tensor(_o3 + _sv[:12] + _sv + _sv, device=dev).float(),
                                                    cp=torch.tensor([0, 1] + [2 + i for i in _pm[:12]] + [14 + i for i in _pm], device=dev),
                                                    cs=torch.tensor([1, 1] + _sv[:12] + [1] * 16, device=dev).float(), s=torch.zeros(16, device=dev), c=0.0)
                                _q = _MV[_nm]
                                ac.update_distribution(runner.obs_normalizer(obs_raw.to(dev).float()[:, _q["op"]] * _q["os"]).to(dev), ac.encode_context(ctx.float()[:, _q["cp"]] * _q["cs"]), rmask)
                                _q["s"] += ((ac.action_mean - a[:, _q["pm"]] * _q["sv"]).pow(2) * _w[:, None]).sum(0); _q["c"] += _w.sum().item()
                            if t == onset - 1:
                                for _nm, _q in _MV.items():
                                    _e = _q["s"] / max(_q["c"], 1)
                                    print(f"[MIRVAR] {_nm}: mean {_e.mean().item():.4f} | hip {_e[0:4].mean().item():.4f} thigh {_e[4:8].mean().item():.4f} calf {_e[8:12].mean().item():.4f} wheel {_e[12:16].mean().item():.4f}", flush=True)
                        if t in (1, onset + 1):
                            print(f"[MIR] {mode} t={t}: mean |mu(Mo)-M mu(o)|^2 {(_d.mean(-1) * _w).sum().item() / _w.sum().clamp(min=1).item():.4f}", flush=True)
                        ac.update_distribution(obs, z, rmask)
                if os.environ.get("W_SAMPLE", "0") == "1":   # 12-08 P6b: sampled (training-style, noisy) actions
                    a = ac.distribution.sample()
                if sw_at is not None and (t >= sw_at or SW_CHECK):
                    o2_ = norm2(obs_raw).to(dev)
                    ac2.update_distribution(o2_, torch.zeros_like(z), torch.ones((n, 1), device=dev))
                    a2_ = ac2.action_mean.clone()
                    if SW_CHECK and t in (sw_at - 2, sw_at - 1, sw_at, sw_at + 1, sw_at + 50):
                        ac.update_distribution(obs, z, rmask); a1_ = ac.action_mean.clone()
                        a_used = a2_ if t >= sw_at else a
                        print(f"[CA] SW_CHECK {mode} t={t} switch_at={sw_at}: |used - M3| max {(a_used - a1_).abs().max().item():.2e}"
                              f" | |used - specialist| max {(a_used - a2_).abs().max().item():.2e} | |M3 - specialist| mean {(a1_ - a2_).abs().mean().item():.3f}", flush=True)
                    if t >= sw_at:
                        a = a2_
                if SWAP:   # 12-10 S7.41: policy B wherever the context shows a dead actuator
                    assert lat_mode == "full", lat_mode
                    if getattr(ac2, "legshare", False):
                        ac2._ls_ctx = ctx.float()
                    if getattr(ac2, "mirror_avg", False):
                        ac2._ma_ctx = ctx.float(); ac2._ma_fromctx = True
                    ac2.update_distribution(norm2(obs_raw).to(dev), ac2.encode_context(ctx), rmask)
                    a2s_ = ac2.action_mean.clone()
                    dnow_ = (ctx[:, -nact:] < -1.5).any(-1)
                    if mode == modes[0] and t in (1, onset - 1, onset, onset + 1, onset + 50):
                        print(f"[SWAP] t={t}: envs on B {int(dnow_.sum())}/{n} | |a_A - a_B| mean {(a - a2s_).abs().mean().item():.4f}", flush=True)
                    a = torch.where(dnow_[:, None], a2s_, a)
                # 12-07 EXP-I: W_DUMP=<path.npz> -> first mode only, steps [onset - W_DUMP_PRE, onset + W_DUMP_POST): raw policy
                # observation, the action sent, alive flag; plus the true health vector (1 ok, 0 dead from onset) per env.
                if lat_mode.startswith("xch") and ac2 is not None:
                    if t == 0:
                        hy_td = torch.full((n,), -1, dtype=torch.long, device=dev); hy_n = torch.zeros(n, device=dev); hy_d = torch.zeros(n, device=dev)
                    al2_ = alive > 0
                    nd_ = (hy_td < 0) & al2_ & praw_.any(-1) & (t >= onset); hy_td[nd_] = t
                    if lat_mode in ("xch03", "xch10"):
                        T_ = 15 if lat_mode == "xch03" else 50
                        use_ = (hy_td >= 0) & (t < hy_td + T_)
                    elif lat_mode == "xchu":
                        use_ = (t >= onset) & ((pr_ > 0.2) & (pr_ < 0.8)).any(-1)
                    elif lat_mode == "xchd":
                        use_ = hy_td >= 0
                    else:
                        raise ValueError(mode)
                    o2_ = norm2(obs_raw).to(dev)
                    ac2.update_distribution(o2_, torch.zeros_like(z), torch.ones((n, 1), device=dev))
                    a2_ = ac2.action_mean.clone()
                    a1_ = a
                    a = torch.where(use_[:, None], a2_, a1_)
                    if t >= onset:
                        hy_n += al2_.float(); hy_d += (al2_ & use_).float()
                    if os.environ.get("W_HY_CHECK") == "1" and t in (onset - 1, onset + 5, onset + 20, onset + 60, T - 1):
                        u_ = use_ & al2_; v_ = ~use_ & al2_
                        print(f"[CA] HY_CHECK {mode} t={t}: on P2 {int(u_.sum())} envs |a - P2| max {((a - a2_)[u_].abs().max().item() if u_.any() else 0):.2e}"
                              f" | on EXP-P {int(v_.sum())} envs |a - EXP-P| max {((a - a1_)[v_].abs().max().item() if v_.any() else 0):.2e}"
                              f" | |EXP-P - P2| mean {(a1_ - a2_).abs().mean().item():.3f}", flush=True)
                if lat_mode.startswith("xc"):
                    xc_last_a = a.float().clone()
                if DUMP and mode == modes[0] and onset - DUMP_PRE <= t < onset + DUMP_POST:
                    if t == onset - DUMP_PRE:
                        dmp = {"obs": torch.zeros((n, DUMP_PRE + DUMP_POST, obs_raw.shape[-1]), dtype=torch.float16, device=dev),
                               "act": torch.zeros((n, DUMP_PRE + DUMP_POST, a.shape[-1]), dtype=torch.float16, device=dev),
                               "alive": torch.zeros((n, DUMP_PRE + DUMP_POST), dtype=torch.bool, device=dev)}
                    k_ = t - (onset - DUMP_PRE)
                    dmp["obs"][:, k_] = obs_raw.to(dev).half(); dmp["act"][:, k_] = a.half(); dmp["alive"][:, k_] = alive > 0
                    if t == onset + DUMP_POST - 1:
                        hl_ = (~MASK).float() if MASK is not None else torch.ones((n, nact), device=dev)
                        np.savez_compressed(DUMP, obs=dmp["obs"].cpu().numpy(), act=dmp["act"].cpu().numpy(), alive=dmp["alive"].cpu().numpy(),
                                            health=hl_.cpu().numpy().astype(np.uint8), onset=onset, pre=DUMP_PRE, post=DUMP_POST)
                        print(f"[CA] EXP-I dump saved: {DUMP} obs {tuple(dmp['obs'].shape)}", flush=True)
                if CA_CHECK and t == 3:
                    ac.update_distribution(obs, zg, zero_mask); a_g = ac.action_mean.clone()
                    a_ref = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
                    print(f"[CA] check t=3 mode {mode}: |a(z_gram) - act_inference| max {(a_g - a_ref).abs().max().item():.2e} (epinet noise differs per call, so ~1e-2 is expected)", flush=True)
                need_adiff = CA_WIN >= 0 and CA_WIN <= t < CA_WIN + 50
                if need_adiff:
                    ac.update_distribution(obs, zg, zero_mask); a_zg = ac.action_mean.clone()
                    ac.update_distribution(obs, torch.zeros_like(zg), zero_mask); a_z0 = ac.action_mean.clone()
                if t == onset:
                    a_freeze = a.clone()
                    if ov_mode in ("fb_def", "fb_crouch"):   # stiffer leg PD for the fallback (restored at the start of every mode)
                        legs.stiffness[:] = FB_KP; legs.damping[:] = FB_KD
                        if mode == modes[0] or True:
                            print(f"[CA] {mode}: leg PD set to Kp {FB_KP} Kd {FB_KD} at t={t}", flush=True)   # the policy's own leg targets at fault onset (what kept it standing)
                if t >= onset and ov_mode:
                    if ov_mode == "legs0":
                        a[:, ~col_wheel] = 0.0
                    elif ov_mode == "legs0w0":
                        a[:] = 0.0
                    elif ov_mode == "w0":
                        a[:, col_wheel] = 0.0
                    elif ov_mode == "deadleg0":
                        a = torch.where(dead_cols, torch.zeros_like(a), a)
                    elif ov_mode in ("fb_def", "fb_crouch"):
                        d_ = robot.data; cm_ = cmd_term.get_command("base_velocity")
                        v_eff = cm_[:, 0] + FB_K * (cm_[:, 0] - d_.root_lin_vel_b[:, 0])
                        w_eff = cm_[:, 2] + FB_K * (cm_[:, 2] - d_.root_ang_vel_b[:, 2])
                        om = torch.where(col_left[None, :], (v_eff - w_eff * FB_B)[:, None], (v_eff + w_eff * FB_B)[:, None]) / WRAD
                        ramp_ = min(1.0, (t - onset + 1) / 25.0)   # crouch ramped in over 0.5 s
                        legs_ = (a_freeze if FB_HOLD == "policy" else torch.zeros_like(a)) + (ramp_ * crouch_vec[None, :] if ov_mode == "fb_crouch" else 0.0)
                        a = torch.where(col_wheel[None, :], FB_SIGN * om / 5.0, legs_)
                        a = a.clamp(-8, 8)
                    else:
                        raise ValueError(ov_mode)
                wrench.apply()
                if BWR:
                    on_ = 1.0 if t >= BWR_ON else 0.0
                    robot.permanent_wrench_composer.set_forces_and_torques(forces=bw_F * on_, torques=bw_T * on_, body_ids=bw_body, is_global=False)
                if RSCEN:
                    rF = (rs["force"] * (t >= rs["force_on"]).float()[:, None])[:, None, :].contiguous()
                    robot.permanent_wrench_composer.set_forces_and_torques(forces=rF, torques=torch.zeros_like(rF), body_ids=bw_body, is_global=False)
                if t == 100 and mode == modes[0]:
                    try:   # quasi-static lateral tip-over force: F = m g (half track) / h_CoM, from the simulated pose
                        d_ = robot.data; ms_all = d_.default_mass.to(dev)                     # (n, bodies)
                        bp = body_pos(); M_ = ms_all.sum(-1)
                        com = (bp * ms_all[..., None]).sum(1) / M_[:, None]
                        hc = com[:, 2] - u.scene.env_origins[:, 2]
                        fp = bp[:, bid_feet] - d_.root_pos_w[:, None, :]
                        qw, qx, qy, qz = d_.root_quat_w.unbind(-1); yw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                        ylat = -torch.sin(yw)[:, None] * fp[..., 0] + torch.cos(yw)[:, None] * fp[..., 1]     # lateral offset in heading frame
                        half = (ylat[:, [0, 2]].mean(-1) - ylat[:, [1, 3]].mean(-1)) / 2
                        hct = hc - 0.0   # wheel contact is at ground level
                        ftip = M_ * 9.81 * half / hct
                        fn_ = sensor.data.net_forces_w[:, foot_ids, 2]
                        print(f"[CM] geometry t=100 (mean over envs): total mass {M_.mean().item():.2f} kg | CoM height {hc.mean().item():.3f} m | "
                              f"half track (wheel centres, heading frame) {half.mean().item():.4f} m | quasi-static lateral tip-over force {ftip.mean().item():.1f} N "
                              f"(p10/p90 {ftip.quantile(0.1).item():.1f}/{ftip.quantile(0.9).item():.1f}) | wheel normal forces FL FR RL RR {fn_.mean(0).tolist()}", flush=True)
                        npz["geom_ftip"] = ftip.cpu().numpy(); npz["geom_hcom"] = hc.cpu().numpy(); npz["geom_half"] = half.cpu().numpy(); npz["geom_mass"] = M_.cpu().numpy()
                    except Exception as ex_:
                        print("[CM] geometry readout failed:", ex_, flush=True)
                if t in (100, 400) and mode == modes[0]:
                    d_ = robot.data
                    print(f"[CM] t={t} state check: base z mean {d_.root_pos_w[:, 2].mean().item():.3f} | v_b mean {d_.root_lin_vel_b.mean(0).tolist()}"
                          f" | w_b mean {d_.root_ang_vel_b.mean(0).tolist()} | pg mean {d_.projected_gravity_b.mean(0).tolist()}"
                          f" | cmd mean {cmd_term.get_command('base_velocity').mean(0).tolist()} | alive {alive.mean().item():.3f}", flush=True)
                if ZEROACT:
                    a = torch.zeros_like(a)
                a_pol = a
                if ANOISE > 0:
                    nz_a = ANOISE * torch.randn_like(a)   # drawn every step (same RNG use in all modes), applied from W_ANOISE_ON
                    if t >= AN_ON:
                        a = a + nz_a
                if ADELAY > 0:
                    aq.append(a.clone())
                    a = aq.pop(0) if len(aq) > ADELAY else torch.zeros_like(a)   # first ADELAY steps: zero action (= default pose / zero wheel speed)
                if t in (5, 6) and mode == modes[0] and (ANOISE > 0 or ADELAY > 0):
                    print(f"[CM] t={t} applied vs policy action |diff| mean {(a - a_pol).abs().mean().item():.4f} (delay {ADELAY}, noise {ANOISE})", flush=True)
                d_ = robot.data
                pre_fn = sensor.data.net_forces_w[:, foot_ids, 2].clone()   # wheel normal forces (FL FR RL RR) the step before
                pre_pg = d_.projected_gravity_b.clone(); pre_h = (d_.root_pos_w[:, 2] - u.scene.env_origins[:, 2]).clone()
                pre_v = torch.cat([d_.root_lin_vel_b[:, :2], d_.root_ang_vel_b[:, 2:3]], -1).clone()
                if t == 50 and mode == modes[0] and TLIM != 1.0:
                    print(f"[CM] t=50 max |applied tau| legs {d_.applied_torque[:, leg_j].abs().max().item():.2f}"
                          f" wheels {d_.applied_torque[:, wheel_j].abs().max().item():.2f}", flush=True)
                pre_low = (body_pos()[:, rb_ids, 2] - u.scene.env_origins[:, 2:3]).argmin(-1)
                # value estimate of the adaptive critic with the deployed latent (deterministic, no extra RNG)
                if (TSON or need_adiff) and val_ok["v"]:
                    try:
                        cobs = runner.critic_obs_normalizer(cext["critic"]) if cext.get("critic") is not None else obs
                        vnow = ac.critic(torch.cat([cobs, zg], dim=-1)).reshape(n)
                    except Exception as ex_:
                        print("[CA] value estimate unavailable:", ex_, flush=True); val_ok["v"] = False; vnow = torch.zeros(n, device=dev)
                else:
                    vnow = torch.zeros(n, device=dev)
                if MASKACT and t >= onset:   # 12-10 S7.37
                    a = a.masked_fill(MCOL, 0.0)
                obs, rew, dones, ext_ = env.step(a)
                gstate["t"] = t + 1
                try:
                    cext = ext_["observations"]
                except Exception:
                    cext = {}
                a_prev = a_pol.clone()
                if t == 3 and mode == modes[0] and (Rg is not None or gyro_b is not None or enc_vec is not None):
                    o2 = corrupt(obs)
                    print(f"[CM] obs corruption env0: max |diff| {(o2 - obs)[0].abs().max().item():.4f} at cols {torch.nonzero((o2 - obs)[0].abs() > 1e-6).flatten().tolist()}", flush=True)
                obs = corrupt(obs)
                obs_raw = obs
                obs = runner.obs_normalizer(obs).to(dev)
                rid = u.reset_buf.nonzero(as_tuple=False).squeeze(-1)
                oh = runner._update_observation_history(oh, obs, rid)
                unc = ac.calculate_uncertainty_metric(oh)
                if dets is not None:   # 12-11 S7.50: detector reads the torques of the step just simulated; its flags act from the next step
                    for _dt in dets:
                        _dt.update(t, robot.data.computed_torque[:, act_j], robot.data.applied_torque[:, act_j], alive > 0)
                tot += rew * alive
                rtrace.append(((rew * alive).sum() / alive.sum().clamp(min=1)).item())
                atrace.append(((alpha * alive).sum() / alive.sum().clamp(min=1)).item())
                if t >= onset:
                    post += rew * alive
                    w = alive * (1 - dones.float())           # log only steps that did not end in reset
                    steps += w
                    d = robot.data
                    cmd = cmd_term.get_command("base_velocity")
                    fz = sensor.data.net_forces_w[:, foot_ids, 2]
                    acc["height"] += d.root_pos_w[:, 2] * w
                    acc["tilt"] += d.projected_gravity_b[:, :2].norm(dim=-1) * w
                    acc["vel_err"] += (cmd[:, :2] - d.root_lin_vel_b[:, :2]).norm(dim=-1) * w
                    co = cc_orig if (CCLIP or GRID) else cmd
                    acc["cmd_orig"] += co[:, :3] * w[:, None]
                    vxy, wzb = d.root_lin_vel_b[:, :2], d.root_ang_vel_b[:, 2]
                    for key, cm in (("trk_orig", co), ("trk_clip", cmd)):
                        sums[key] += (torch.exp(-((cm[:, :2] - vxy) ** 2).sum(-1) / 0.25)
                                      + 0.5 * torch.exp(-(cm[:, 2] - wzb) ** 2 / 0.25)) * u.step_dt * w
                    sums["prog"] += (vxy * co[:, :2]).sum(-1) / co[:, :2].norm(dim=-1).clamp(min=1e-6) * u.step_dt * w
                    if GRID and ac.history_epinet and onset + 50 <= t < onset + 200:
                        la, _, _ = ac.encode_history_epinet(oh)
                        lm = la.mean(0)
                        lat_s = lm * w[:, None] if lat_s is None else lat_s + lm * w[:, None]
                        lat_v += unc * w; lat_c += w
                    acc["verr_orig"] += (co[:, :2] - d.root_lin_vel_b[:, :2]).norm(dim=-1) * w
                    acc["werr_orig"] += (co[:, 2] - d.root_ang_vel_b[:, 2]).abs() * w
                    acc["werr"] += (cmd[:, 2] - d.root_ang_vel_b[:, 2]).abs() * w
                    acc["speed"] += d.root_lin_vel_b[:, :2].norm(dim=-1) * w
                    acc["ex"] += (co[:, 0] - d.root_lin_vel_b[:, 0]).abs() * w; acc["ey"] += (co[:, 1] - d.root_lin_vel_b[:, 1]).abs() * w
                    acc["ez"] += (co[:, 2] - d.root_ang_vel_b[:, 2]).abs() * w
                    acc["wx2"] += d.root_ang_vel_b[:, 0] ** 2 * w; acc["wy2"] += d.root_ang_vel_b[:, 1] ** 2 * w
                    acc["gx"] += d.projected_gravity_b[:, 0] * w; acc["gy"] += d.projected_gravity_b[:, 1] * w
                    acc["gx2"] += d.projected_gravity_b[:, 0] ** 2 * w; acc["gy2"] += d.projected_gravity_b[:, 1] ** 2 * w
                    acc["jdev"] += (d.joint_pos[:, leg_j] - d.default_joint_pos[:, leg_j]).abs().mean(-1) * w
                    acc["sat"] += (d.applied_torque[:, leg_j].abs() >= 0.95 * legs.effort_limit.reshape(-1)[0] * legs._effort_scale.clamp(min=1e-3)).float().mean(-1) * w
                    sl_ = d.soft_joint_pos_limits[:, leg_j]
                    acc["jlim"] += torch.minimum(d.joint_pos[:, leg_j] - sl_[..., 0], sl_[..., 1] - d.joint_pos[:, leg_j]).min(-1)[0] * w
                    acc["arate"] += ((a_pol - a_prev).abs().mean(-1) if a_prev is not None else torch.zeros(n, device=dev)) * w
                    acc["alpha"] += alpha * w
                    if len(wheel_j):
                        acc["wheel_speed"] += d.joint_vel[:, wheel_j].abs() * w[:, None]
                        acc["wheel_tau"] += d.applied_torque[:, wheel_j].abs() * w[:, None]
                    acc["leg_tau"] += d.applied_torque[:, leg_j].abs() * w[:, None]
                    acc["foot_fz"] += fz.clamp(min=0) * w[:, None]
                    acc["foot_duty"] += (fz > 1.0).float() * w[:, None]
                    acc["cmd"] += cmd[:, :3] * w[:, None]
                    acc["vel"] += torch.cat([d.root_lin_vel_b[:, :2], d.root_ang_vel_b[:, 2:3]], dim=-1) * w[:, None]
                    acc["jpos"] += d.joint_pos[:, leg_j] * w[:, None]
                    acc["jpos_sq"] += d.joint_pos[:, leg_j] ** 2 * w[:, None]
                    if len(wheel_j):
                        acc["wheel_vel"] += d.joint_vel[:, wheel_j] * w[:, None]
                        acc["wheel_tau_s"] += d.applied_torque[:, wheel_j] * w[:, None]
                    acc["leg_tau_s"] += d.applied_torque[:, leg_j] * w[:, None]
                    dq = d.joint_pos[ar, fj] - q0
                    dv = torch.atan2(torch.sin(dq), torch.cos(dq)).abs()   # wrapped: PhysX reports continuous wheel angles modulo 2*pi
                    acc["fj_dev"] += dv * w
                    fj_dev_max = torch.maximum(fj_dev_max, dv * w)
                    if MECH:
                        Ff = torch.nan_to_num(fsen.data.friction_forces_w[:, fric_ids].sum(2))   # tangential (n,4,3)
                        if t == onset + 100 and mode == modes[0]:
                            print("[W] fric dbg env0: normal", sensor.data.net_forces_w[0, foot_ids].tolist(), "fric", Ff[0].tolist(),
                                  "force_matrix", None if fsen.data.force_matrix_w is None else fsen.data.force_matrix_w[0].tolist(), flush=True)
                        F = sensor.data.net_forces_w[:, foot_ids, :] + Ff                # normal + friction, world, FL FR RL RR
                        qw, qx, qy, qz = d.root_quat_w.unbind(-1)
                        yaw = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                        cy, sy = torch.cos(yaw)[:, None], torch.sin(yaw)[:, None]
                        fx = cy * F[..., 0] + sy * F[..., 1]; fy = -sy * F[..., 0] + cy * F[..., 1]; fz = F[..., 2]
                        bp = body_pos()
                        P = bp[:, bid["foot"]].clone(); P[..., 2] -= WR                 # contact point below wheel centre
                        dT = bp[:, bid["thigh"]] - P; dC = bp[:, bid["calf"]] - P
                        dxt = cy * dT[..., 0] + sy * dT[..., 1]; dzt = dT[..., 2]
                        dxc = cy * dC[..., 0] + sy * dC[..., 1]; dzc = dC[..., 2]
                        c = (fz > FZ_MIN).float() * w[:, None]
                        fzs = fz.clamp(min=FZ_MIN)
                        rm = fx / fzs; pt = dxt / dzt; pc = dxc / dzc
                        fn = torch.sqrt(fx ** 2 + fz ** 2).clamp(min=1e-6)
                        tau = d.applied_torque[:, wheel_j][:, wperm] if len(wheel_j) else torch.zeros_like(fx)
                        fxr = fx * WR
                        upd = {"fx_h": fx * w[:, None], "fy_h": fy * w[:, None], "fz": fz * w[:, None], "c": c,
                               "rm": rm * c, "rm2": rm ** 2 * c, "rabs": rm.abs() * c, "rhor": torch.sqrt(fx ** 2 + fy ** 2) / fzs * c,
                               "pt": pt * c, "pt2": pt ** 2 * c, "rm_pt": rm * pt * c, "pc": pc * c, "pc2": pc ** 2 * c, "rm_pc": rm * pc * c,
                               "miss_t": (dxt * fz - dzt * fx).abs() / fn * c, "miss_c": (dxc * fz - dzc * fx).abs() / fn * c,
                               "tau": tau * c, "fxr": fxr * c, "tau2": tau ** 2 * c, "fxr2": fxr ** 2 * c, "tau_fxr": tau * fxr * c,
                               "dxt": dxt * c, "dzt": dzt * c, "dxc": dxc * c, "dzc": dzc * c,
                               "fx_c": fx * c, "fz_c": fz * c, "tau_c": tau * c}
                        for th in THR:
                            upd[f"rabs_gt{th}"] = (rm.abs() > th).float() * c
                        # sign check of the friction data: total horizontal foot force vs mass * forward acceleration
                        vh = cy[:, 0] * d.root_lin_vel_w[:, 0] + sy[:, 0] * d.root_lin_vel_w[:, 1]
                        ax = (vh - vprev) / u.step_dt; vprev.copy_(vh)
                        sfx = fx.sum(-1)
                        wv = w * (t > onset)
                        upd.update({"g_sfx": sfx * wv, "g_ax": ax * wv, "g_sfx_ax": sfx * ax * wv, "g_sfx2": sfx ** 2 * wv,
                                    "g_ax2": ax ** 2 * wv, "g_n": wv})
                        for k, v in upd.items():
                            ms[k] += v
                term = u.termination_manager.terminated.float() if t == T - 1 else dones.float()   # final time-out is not a fall
                # capability-map logging: first fall (state of the step before), power, recovery / upright metrics
                newf = (term > 0) & (alive > 0)
                if newf.any():
                    tfall[newf] = t; fail_pg[newf] = pre_pg[newf]; fail_h[newf] = pre_h[newf]; fail_v[newf] = pre_v[newf]; fail_fn[newf] = pre_fn[newf]
                    ffn = sensor.data.net_forces_w[:, fb_ids].norm(dim=-1)
                    fl_ = torch.where(ffn.max(-1)[0] > 1.0, ffn.argmax(-1), torch.full_like(fall_link, -2))
                    fall_link[newf] = fl_[newf]; low_link[newf] = pre_low[newf]
                # ca_eval time series and 0-1 s window signals (alive, non-reset steps only)
                wl_ = alive * (1 - term)
                if TSON and t % CA_TSK == 0:
                    k_ = t // CA_TSK; d_ = robot.data; cm_ = cmd_term.get_command("base_velocity")
                    sat_ = (d_.applied_torque[:, leg_j].abs() >= 0.95 * legs.effort_limit.reshape(-1)[0] * legs._effort_scale.clamp(min=1e-3)).float().mean(-1)
                    vals = {"alpha": alpha[:, None], "zb": zb, "zt": zt, "cmd": cm_[:, :3],
                            "vel": torch.cat([d_.root_lin_vel_b[:, :2], d_.root_ang_vel_b[:, 2:3]], -1), "wxy": d_.root_ang_vel_b[:, :2],
                            "g": d_.projected_gravity_b, "h": (d_.root_pos_w[:, 2] - u.scene.env_origins[:, 2])[:, None],
                            "sat": sat_[:, None], "val": vnow[:, None], "up": wl_[:, None]}
                    for kk, vv in vals.items():
                        cats[kk][:, k_] = vv.to(torch.float16)
                if need_adiff:
                    d_ = robot.data; cm_ = cmd_term.get_command("base_velocity")
                    w2 = wl_
                    cwin["alpha"] += alpha * w2
                    cwin["terr"] += ((cm_[:, :2] - d_.root_lin_vel_b[:, :2]).norm(dim=-1) + (cm_[:, 2] - d_.root_ang_vel_b[:, 2]).abs()) * w2
                    cwin["wx"] += d_.root_ang_vel_b[:, 0].abs() * w2; cwin["wy"] += d_.root_ang_vel_b[:, 1].abs() * w2
                    cwin["tilt"] += d_.projected_gravity_b[:, :2].norm(dim=-1) * w2
                    cwin["sat"] += (d_.applied_torque[:, leg_j].abs() >= 0.95 * legs.effort_limit.reshape(-1)[0] * legs._effort_scale.clamp(min=1e-3)).float().mean(-1) * w2
                    cwin["val"] += vnow * w2; cwin["adiff"] += (a_zg - a_z0).abs().mean(-1) * w2; cwin["cnt"] += w2
                dd = robot.data
                wl = alive * (1 - dones.float())
                power += (dd.applied_torque * dd.joint_vel).abs().sum(-1) * wl
                if TERMBASE:
                    _fh = sensor.data.net_forces_w_history.norm(dim=-1).max(dim=1)[0]          # (n, bodies), as illegal_contact
                    _hc = (_fh[:, _tb_ids[0]] > 1.0).float(); _tc = (_fh[:, _tb_ids[1]] > 1.0).float()
                    _ef = (_fh[:, fb_ids] > 1.0).any(-1) & (wl > 0) & (tb["tevalfall"] < 0)       # eval-mode fall rule
                    tb["tevalfall"][_ef] = t
                    _h = dd.root_pos_w[:, 2] - u.scene.env_origins[:, 2]
                    _tl = torch.rad2deg(torch.acos((-dd.projected_gravity_b[:, 2]).clamp(-1, 1)))
                    if t >= onset:
                        tb["hipc"] += _hc * wl[:, None]; tb["thighc"] += _tc * wl[:, None]
                        tb["anyc"] += torch.maximum(_hc.max(-1)[0], _tc.max(-1)[0]) * wl; tb["nf"] += wl
                        tb["calfc"] += (_fh[:, _tb_ids2[0]] > 1.0).float() * wl[:, None]; tb["footc"] += (_fh[:, _tb_ids2[1]] > 1.0).float() * wl[:, None]
                        tb["headc"] += (_fh[:, _tb_ids2[2]] > 1.0).any(-1).float() * wl
                    if t >= 400:
                        tb["h820"] += _h * wl; tb["g820"] += _tl * wl; tb["n820"] += wl
                    if t >= 250:
                        _cm = cmd_term.get_command("base_velocity")
                        tb["v520"] += (dd.root_lin_vel_b[:, :2] * _cm[:, :2]).sum(-1) / _cm[:, :2].norm(dim=-1).clamp(min=1e-6) * wl; tb["n520"] += wl
                    if t == T - 2:
                        tb["hend"] = _h * wl; tb["tiltend"] = _tl * wl + 180.0 * (1 - wl)
                upr = ((dd.projected_gravity_b[:, 2] < -0.866) & (dd.root_pos_w[:, 2] - u.scene.env_origins[:, 2] > 0.25)).float() * wl
                up_run = (up_run + 1) * upr
                t_rec = torch.where((t_rec < 0) & (up_run >= 25), torch.full_like(t_rec, t - 24), t_rec)
                if t in up_at:
                    up_at[t] = upr.clone()
                cmdn = cmd_term.get_command("base_velocity")
                ve = (cmdn[:, :2] - dd.root_lin_vel_b[:, :2]).norm(dim=-1)
                if 250 <= t < 500:
                    win["verr_5_10"] += ve * upr; win["n_5_10"] += upr
                if t >= 500:
                    win["verr_10_20"] += ve * upr; win["n_10_20"] += upr
                if t >= 250:
                    win["prog_5_20"] += (dd.root_lin_vel_b[:, :2] * cmdn[:, :2]).sum(-1) / cmdn[:, :2].norm(dim=-1).clamp(min=1e-6) * upr * u.step_dt
                    win["upfrac"] += upr
                if P0 and t < T - 1:   # 12-11 P0-2 W_P0
                    p0r.step(t, cmdn, dd.root_lin_vel_b[:, :2], dd.root_ang_vel_b[:, 2], wl_)
                if TRACE and mode == modes[0]:   # 12-10 §7.35 per-step trace
                    if t == 0:
                        _fb = lambda p: [sensor.find_bodies(p)[0][0] for p in p]
                        _tri = torch.tensor(list(sensor.find_bodies("Head_.*")[0]) + _fb([f"{L}_hip" for L in LEGS]) + _fb([f"{L}_thigh" for L in LEGS])
                                            + _fb([f"{L}_calf" for L in LEGS]), device=dev)
                        print("[TRACE] contact bodies", [sensor.body_names[i] for i in _tri.tolist()], "| head bodies", sensor.find_bodies("Head_.*")[1],
                              "| actuators", names, "| feet", [robot.body_names[i] for i in bid_feet.tolist()], flush=True)
                        _TW = dict(h=1, rp=2, wz=1, v=2, cmd=3, q=nact, dq=nact, tau=nact, act=a.shape[-1], fz=4, cont=len(_tri), feet=8, com=2)
                        TRd = {k: torch.zeros((n, T, w_), dtype=torch.float16, device=dev) for k, w_ in _TW.items()}
                        TRd["wl"] = torch.zeros((n, T), dtype=torch.uint8, device=dev); TRd["term"] = torch.zeros((n, T), dtype=torch.uint8, device=dev)
                        _tms = robot.data.default_mass.to(dev)
                    _d = robot.data; _g = _d.projected_gravity_b
                    TRd["h"][:, t, 0] = (_d.root_pos_w[:, 2] - u.scene.env_origins[:, 2]).half()
                    TRd["rp"][:, t] = torch.stack([torch.atan2(_g[:, 1], -_g[:, 2]), torch.atan2(-_g[:, 0], -_g[:, 2])], -1).half()
                    TRd["wz"][:, t, 0] = _d.root_ang_vel_b[:, 2].half(); TRd["v"][:, t] = _d.root_lin_vel_b[:, :2].half()
                    TRd["cmd"][:, t] = cmd_term.get_command("base_velocity")[:, :3].half()
                    TRd["q"][:, t] = _d.joint_pos[:, act_j].half(); TRd["dq"][:, t] = _d.joint_vel[:, act_j].half()
                    TRd["tau"][:, t] = _d.applied_torque[:, act_j].half(); TRd["act"][:, t] = a.half()
                    TRd["fz"][:, t] = sensor.data.net_forces_w[:, foot_ids, 2].half()
                    TRd["cont"][:, t] = (sensor.data.net_forces_w_history.norm(dim=-1).max(dim=1)[0][:, _tri] > 1.0).half()
                    _bp = body_pos(); _r = _d.root_pos_w
                    _qw, _qx, _qy, _qz = _d.root_quat_w.unbind(-1); _yw = torch.atan2(2 * (_qw * _qz + _qx * _qy), 1 - 2 * (_qy * _qy + _qz * _qz))
                    _c, _s = torch.cos(_yw)[:, None], torch.sin(_yw)[:, None]
                    _fp = _bp[:, bid_feet, :2] - _r[:, None, :2]
                    TRd["feet"][:, t] = torch.stack([_c * _fp[..., 0] + _s * _fp[..., 1], -_s * _fp[..., 0] + _c * _fp[..., 1]], -1).reshape(n, 8).half()
                    _cm = (_bp * _tms[..., None]).sum(1) / _tms.sum(-1)[:, None] - _r
                    TRd["com"][:, t] = torch.stack([_c[:, 0] * _cm[:, 0] + _s[:, 0] * _cm[:, 1], -_s[:, 0] * _cm[:, 0] + _c[:, 0] * _cm[:, 1]], -1).half()
                    TRd["wl"][:, t] = (wl > 0).to(torch.uint8); TRd["term"][:, t] = (term > 0).to(torch.uint8)
                    if t == T - 1:
                        _hl = (~MASK).to(torch.uint8).cpu().numpy() if MASK is not None else np.ones((n, nact), dtype=np.uint8)
                        np.savez_compressed(TRACE, **{k: v_.cpu().numpy() for k, v_ in TRd.items()}, health=_hl, onset=onset, step_dt=u.step_dt,
                                            actuators=np.array(names), feet_bodies=np.array([robot.body_names[i] for i in bid_feet.tolist()]),
                                            cont_bodies=np.array([sensor.body_names[i] for i in _tri.tolist()]))
                        print(f"[TRACE] saved {TRACE}: {n} robots x {T} steps", flush=True)
                if os.environ.get("W_BEHAV", "0") == "1" and t >= 400:   # 12-08 §6.12: 8-20 s, weighted by upright & alive
                    if "bh" not in globals() or t == 400:
                        globals()["bh"] = {k: torch.zeros((n, w_), device=dev) for k, w_ in (("fz", 4), ("cont", 4), ("jpos", 12), ("wv", 4), ("sc", 6))}
                    _b = globals()["bh"]; _fz = sensor.data.net_forces_w[:, foot_ids, 2].clamp(min=0)
                    _b["fz"] += _fz * upr[:, None]; _b["cont"] += (_fz > 1.0).float() * upr[:, None]
                    _b["jpos"] += dd.joint_pos[:, leg_j] * upr[:, None]
                    if len(wheel_j):
                        _b["wv"] += dd.joint_vel[:, wheel_j] * upr[:, None]
                    _g = dd.projected_gravity_b
                    _b["sc"] += torch.stack([dd.root_pos_w[:, 2] - u.scene.env_origins[:, 2], torch.atan2(_g[:, 1], -_g[:, 2]), torch.atan2(-_g[:, 0], -_g[:, 2]),
                                             dd.root_lin_vel_b[:, 0], dd.root_ang_vel_b[:, 2], torch.ones_like(upr)], -1) * upr[:, None]
                if TSER:
                    qw, qx, qy, qz = dd.root_quat_w.unbind(-1)
                    yw_ = torch.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
                    if p0 is None or t == onset:
                        p0 = dd.root_pos_w[:, :2].clone(); yaw_0 = yw_.clone(); wcreep.zero_()
                        if ac.history_epinet:
                            z0 = ac.encode_history_epinet(oh)[0].reshape(n, -1).clone()
                    if len(wheel_j):
                        wcreep += dd.joint_vel[:, wheel_j].mean(-1) * u.step_dt   # signed mean wheel rotation (rad)
                    if t in TS_K:
                        k_ = TS_K.index(t); wl2 = alive * (1 - term)
                        dyw = torch.atan2(torch.sin(yw_ - yaw_0), torch.cos(yw_ - yaw_0))
                        ts["disp"][:, k_] = (dd.root_pos_w[:, :2] - p0).norm(dim=-1) * wl2
                        ts["yaw"][:, k_] = dyw.abs() * wl2
                        ts["jdev"][:, k_] = (dd.joint_pos[:, leg_j] - dd.default_joint_pos[:, leg_j]).abs().mean(-1) * wl2
                        ts["h"][:, k_] = (dd.root_pos_w[:, 2] - u.scene.env_origins[:, 2]) * wl2
                        ts["wcreep"][:, k_] = wcreep.abs() * wl2
                        if len(wheel_j):
                            ts["wvel"][:, k_] = dd.joint_vel[:, wheel_j].abs().mean(-1) * wl2   # instantaneous wheel speed (rad/s)
                        if ac.history_epinet and z0 is not None:   # history-estimated latent (what 'gram' mode uses) and its gate
                            zh = ac.encode_history_epinet(oh)[0].reshape(n, -1)
                            ts["znorm"][:, k_] = zh.norm(dim=-1) * wl2; ts["zdrift"][:, k_] = (zh - z0).norm(dim=-1) * wl2
                            ts["alpha"][:, k_] = alpha * wl2
                        ts["up"][:, k_] = wl2
                alive = alive * (1 - term)
                if ddiag is not None:
                    ddiag.step(t, alive, q0a)
            sc = steps.clamp(min=1)
            m = {"norm_return_mean": (tot / 30).mean().item(), "norm_return_sem": ((tot / 30).std() / n ** 0.5).item(),
                 "survival_rate": alive.mean().item(), "post_return_mean": (post / 30).mean().item(),
                 "reward_trace": [round(x, 5) for x in rtrace], "alpha_trace": [round(x, 4) for x in atrace]}
            # capability-map summaries (always)
            tf = tfall.cpu().numpy(); fell = tf >= 0
            m["fall"] = {"frac": float(fell.mean()), "t_median_s": float(np.median(tf[fell]) * u.step_dt) if fell.any() else None,
                         "hist_s": np.histogram(tf[fell] * u.step_dt, bins=[0, 1, 2, 5, 10, 15, 20.1])[0].tolist()}
            m["upright"] = {str(k): float(v.mean().item()) for k, v in up_at.items()}
            m["power_mean"] = float((power / sc).mean().item())
            sv_ = alive > 0
            if sv_.any():
                ga = lambda k: (acc[k] / sc)[sv_]
                m["extra"] = {"ex": float(ga("ex").mean()), "ey": float(ga("ey").mean()), "ez": float(ga("ez").mean()),
                              "roll_rate_rms": float(ga("wx2").mean().sqrt()), "pitch_rate_rms": float(ga("wy2").mean().sqrt()),
                              "roll_std": float((ga("gy2") - ga("gy") ** 2).clamp(min=0).sqrt().mean()),   # g_y ~ roll
                              "pitch_std": float((ga("gx2") - ga("gx") ** 2).clamp(min=0).sqrt().mean()),
                              "jdev": float(ga("jdev").mean()), "power_surv": float((power / sc)[sv_].mean()), "n_surv": int(sv_.sum()),
                              "sat_frac": float(ga("sat").mean()), "jlim_margin": float(ga("jlim").mean()), "act_rate": float(ga("arate").mean()),
                              "height": float(ga("height").mean()), "foot_duty": [float(x) for x in (acc["foot_duty"] / sc[:, None])[sv_].mean(0)]}
            if RSCEN and mode == modes[0]:
                for k_, v_ in rs.items():
                    npz["rs_" + k_] = v_.cpu().numpy()
                npz["rs_ctx0"] = ctx0.cpu().numpy()
                try:
                    ms_ = robot.root_physx_view.get_masses()[:, base_id] - robot.data.default_mass[:, base_id].cpu()
                    mt_ = robot.root_physx_view.get_material_properties()   # (n, shapes, 3): static, dynamic, restitution
                    fb_ = robot.find_bodies("FL_foot")[0][0]
                    nsh_ = [robot._physics_sim_view.create_rigid_body_view(lp).max_shapes for lp in robot.root_physx_view.link_paths[0]]
                    npz["rs_mass_add"] = ms_.numpy(); npz["rs_mu_static"] = mt_[:, sum(nsh_[:fb_]), 0].numpy()
                    print("[CM] random scenarios: mass add env0..3", ms_[:4].tolist(), "| FL wheel static mu env0..3", mt_[:4, sum(nsh_[:fb_]), 0].tolist(), flush=True)
                except Exception as ex_:
                    print("[CM] random scenarios: mass / friction readout failed:", ex_, flush=True)
            if TSER:
                m["tseries"] = {"t_s": [round((k + 1) * u.step_dt, 2) for k in TS_K]}
                for k_, v_ in ts.items():
                    npz[mode + "_ts_" + k_] = v_.cpu().numpy()
                    if k_ != "up":
                        m["tseries"][k_] = [float(v_[:, i].sum() / ts["up"][:, i].sum().clamp(min=1)) for i in range(len(TS_K))]
                m["tseries"]["alive"] = [float(ts["up"][:, i].mean()) for i in range(len(TS_K))]
                print(f"[CM] {mode} tseries (survivors) disp m {[round(x, 3) for x in m['tseries']['disp']]} | yaw rad "
                      f"{[round(x, 3) for x in m['tseries']['yaw']]} | jdev rad {[round(x, 3) for x in m['tseries']['jdev']]} | h "
                      f"{[round(x, 3) for x in m['tseries']['h']]}", flush=True)
            # ca_eval outputs (key prefix = sanitised mode name)
            npz[smode + "_fall_link"] = fall_link.cpu().numpy(); npz[smode + "_low_link"] = low_link.cpu().numpy()
            npz["fall_link_names"] = np.array(fb_names); npz["ctx0"] = ctx0.cpu().numpy(); npz[smode + "_ctx_end"] = ctx.cpu().numpy()
            if CELLS:
                npz["cell"] = (np.arange(n) % len(CELLS)); npz["cells"] = np.array(CELLS)
            if TSON:
                for kk, vv in cats.items():
                    npz[smode + "_ts_" + kk] = vv.cpu().numpy()
                npz["ts_steps"] = np.array(TSKS)
            if CA_WIN >= 0:
                for kk, vv in cwin.items():
                    npz[smode + "_win2_" + kk] = (vv / (cwin["cnt"].clamp(min=1) if kk != "cnt" else 1)).cpu().numpy()
            m["fall_link"] = {fb_names[i]: float(((fall_link == i) & (tfall >= 0)).float().sum().item()) for i in range(len(fb_names))}
            m["fall_link"]["unknown"] = float(((fall_link < 0) & (tfall >= 0)).float().sum().item())
            mode = smode   # npz / json keys below use the sanitised name
            npz[mode + "_fail_fn"] = fail_fn.cpu().numpy()
            npz[mode + "_tfall"] = tf; npz[mode + "_fail_pg"] = fail_pg.cpu().numpy(); npz[mode + "_fail_h"] = fail_h.cpu().numpy()
            npz[mode + "_fail_v"] = fail_v.cpu().numpy(); npz[mode + "_power"] = (power / sc).cpu().numpy()
            npz[mode + "_trec"] = t_rec.cpu().numpy()
            for k, v in up_at.items():
                npz[mode + f"_up{k}"] = v.cpu().numpy()
            for k, v in win.items():
                npz[mode + "_win_" + k] = v.cpu().numpy()
            if P0:   # 12-11 P0-2 W_P0
                p0r.save(npz, mode)
            if os.environ.get("W_BEHAV", "0") == "1" and "bh" in globals():
                for k, v in globals()["bh"].items():
                    npz[mode + "_bh_" + k] = v.cpu().numpy()
                npz["bh_leg_names"] = np.array([robot.joint_names[i] for i in leg_j.tolist()])
                npz["bh_wheel_names"] = np.array([robot.joint_names[i] for i in wheel_j.tolist()])
                del globals()["bh"]
            if MASK is not None:
                npz["fmask"] = MASK.cpu().numpy(); npz["fgrp"] = fgrp.cpu().numpy()
            if TERMBASE:
                _nf = tb["nf"].clamp(min=1)
                npz[mode + "_tb_hipc"] = (tb["hipc"] / _nf[:, None]).cpu().numpy(); npz[mode + "_tb_thighc"] = (tb["thighc"] / _nf[:, None]).cpu().numpy()
                npz[mode + "_tb_anyc"] = (tb["anyc"] / _nf).cpu().numpy(); npz[mode + "_tb_nf"] = tb["nf"].cpu().numpy()
                npz[mode + "_tb_calfc"] = (tb["calfc"] / _nf[:, None]).cpu().numpy(); npz[mode + "_tb_footc"] = (tb["footc"] / _nf[:, None]).cpu().numpy()
                npz[mode + "_tb_headc"] = (tb["headc"] / _nf).cpu().numpy()
                npz[mode + "_tb_h820"] = (tb["h820"] / tb["n820"].clamp(min=1)).cpu().numpy(); npz[mode + "_tb_tilt820"] = (tb["g820"] / tb["n820"].clamp(min=1)).cpu().numpy()
                npz[mode + "_tb_n820"] = tb["n820"].cpu().numpy()
                npz[mode + "_tb_hend"] = tb["hend"].cpu().numpy(); npz[mode + "_tb_tiltend"] = tb["tiltend"].cpu().numpy()
                npz[mode + "_tb_v520"] = (tb["v520"] / tb["n520"].clamp(min=1)).cpu().numpy(); npz[mode + "_tb_n520"] = tb["n520"].cpu().numpy()
                npz[mode + "_tb_tevalfall"] = tb["tevalfall"].cpu().numpy()
                _sv = alive > 0
                print(f"[CM] {mode} W_TERMBASE: survived {_sv.float().mean().item():.3f} | eval-rule contact ever {(tb['tevalfall'] >= 0).float().mean().item():.3f}"
                      f" | survivors: hip/thigh contact >10 % {((tb['anyc'] / _nf) > 0.1)[_sv].float().mean().item() if _sv.any() else float('nan'):.3f}", flush=True)
            if INIT or NOTERM:
                print(f"[CM] {mode} upright@5s {m['upright']['250']:.3f} @10s {m['upright']['500']:.3f} @end {m['upright'][str(T - 2)]:.3f}"
                      f" | recovered (0.5 s upright) {(t_rec >= 0).float().mean().item():.3f}", flush=True)
            # breakdown by faulted actuator kind and by actuator
            if ftype != "none" and MASK is None:
                kt = np.array(kind)[fact.cpu().numpy()]
                r = (tot / 30).cpu().numpy(); s = alive.cpu().numpy(); p = (post / 30).cpu().numpy()
                m["by_kind"] = {k: {"ret": float(r[kt == k].mean()), "surv": float(s[kt == k].mean()), "post": float(p[kt == k].mean())}
                                for k in sorted(set(kt))}
                fa = fact.cpu().numpy()
                m["by_act"] = {names[a]: {"ret": float(r[fa == a].mean()), "surv": float(s[fa == a].mean())} for a in sorted(set(fa))}
            if ddiag is not None:
                m["diag"] = ddiag.result()
                print("[CM] DIAG", json.dumps(m["diag"]), flush=True)
            res["modes"][mode] = m
            npz[mode + "_ret"] = (tot / 30).cpu().numpy(); npz[mode + "_surv"] = alive.cpu().numpy()
            npz[mode + "_steps"] = steps.cpu().numpy()
            if "_MIRCHK" in globals() and "s" in globals()["_MIRCHK"]:
                npz[mode + "_mir_sum"] = globals()["_MIRCHK"]["s"].cpu().numpy(); npz[mode + "_mir_cnt"] = globals()["_MIRCHK"]["c"].cpu().numpy()
            npz[mode + "_fj_dev_max"] = fj_dev_max.cpu().numpy(); npz[mode + "_q0"] = q0.cpu().numpy()
            npz[mode + "_cmd_onset"] = cmd_onset.cpu().numpy()
            npz[mode + "_onst"] = onst.cpu().numpy()
            if lat_mode.startswith("xch") and ac2 is not None:
                npz[mode + "_hy_frac"] = (hy_d / hy_n.clamp(min=1)).cpu().numpy(); npz[mode + "_hy_td"] = hy_td.cpu().numpy()
            if dets is not None:   # 12-11 S7.50
                m["det"] = []
                for i_, _dt in enumerate(dets):
                    _dt.save(npz, mode if i_ == 0 else f"{mode}_v{i_}"); m["det"].append(_dt.summary(u.step_dt))
                print(f"[DET] {mode}:", json.dumps(m["det"]), flush=True)
            if xc_cnt is not None:
                npz[mode + "_xc_tc"] = xc_tc.cpu().numpy(); npz[mode + "_xc_tff"] = xc_tff.cpu().numpy(); npz[mode + "_xc_fin"] = xc_fin.cpu().numpy()
                if xc_ffw is not None:
                    npz[mode + "_xc_ffw"] = xc_ffw.cpu().numpy()
            for k, v in sums.items():
                npz[mode + "_sum_" + k] = v.cpu().numpy()
            if lat_s is not None:
                cnt = lat_c.clamp(min=1)
                npz[mode + "_lat_mean"] = (lat_s / cnt[:, None]).cpu().numpy(); npz[mode + "_lat_var"] = (lat_v / cnt).cpu().numpy()
                npz[mode + "_lat_cnt"] = lat_c.cpu().numpy()
            if GRID:
                npz["grid_cmd"] = cc["grid"].cpu().numpy()
            for k, v in ms.items():
                npz[mode + "_m_" + k] = v.cpu().numpy()                      # raw sums (n,4), FL FR RL RR
            sv = alive.bool().cpu().numpy()
            fdm = fj_dev_max.cpu().numpy(); fdv = (acc["fj_dev"] / sc).cpu().numpy()
            m["fj_dev"] = {"mean_all": float(fdv.mean()), "max_all": float(fdm.max()),
                           "max_surv_p50": float(np.median(fdm[sv])) if sv.any() else None,
                           "max_surv_p99": float(np.percentile(fdm[sv], 99)) if sv.any() else None}
            if ftype != "none" and MASK is None:
                kt_ = np.array(kind)[fact.cpu().numpy()]
                m["fj_dev_by_kind"] = {k: {"mean": float(fdv[kt_ == k].mean()), "max": float(fdm[kt_ == k].max()),
                                           "max_p95": float(np.percentile(fdm[kt_ == k], 95))} for k in sorted(set(kt_))}
                print(f"[W] {mode} fj_dev_max by kind:", {k: round(v["max"], 4) for k, v in m["fj_dev_by_kind"].items()}, flush=True)
            for k, v in acc.items():
                npz[mode + "_" + k] = (v / (sc[:, None] if v.dim() == 2 else sc)).cpu().numpy()
            bk = "" if (ftype == "none" or MASK is not None) else " " + " ".join(f"{k}={v['ret']:.3f}/{v['surv']:.2f}" for k, v in m["by_kind"].items())
            print(f"[W] {mode} return={m['norm_return_mean']:.3f} surv={m['survival_rate']:.3f} post={m['post_return_mean']:.3f}{bk}", flush=True)
    res["cmap_env"] = {k: v for k, v in os.environ.items() if k.startswith("W_") or k == "WRENCH"}
    if MOE is not None:   # 12-13 S7.70 ca_eval_moe: which input the MoE read (privileged) + its switches
        res["moe_input"] = ("PRIVILEGED (特权输入下的读数): true base linear velocity (MOEFT_LINVEL=1) + health mask (mode moe: true "
                            "failure mask from the onset on; xcmoe: classifier); no GRAM context. GRAM runner = bookkeeping only")
        res["moe_env"] = {k: v for k, v in os.environ.items() if k.startswith("MOEFT_") or k.startswith("GRAM_")}
    json.dump(res, open(out + ".json", "w"))
    np.savez_compressed(out + ".npz", **npz)
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
