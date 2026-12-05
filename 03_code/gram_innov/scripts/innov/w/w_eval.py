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
  Also logs per-env history-epinet latent mean (lat_mean) and variance (lat_var), averaged over steps onset+50..onset+200."""
import json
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

    cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=True)
    create_custom_env(args_cli.task, **cfg_in.to_dict())
    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs,
                            use_fabric=not args_cli.disable_fabric)
    if MECH:
        # net_forces_w of Isaac Lab's contact sensor holds NORMAL forces only; friction (tangential) forces need a
        # separate sensor with a filter prim and track_friction_forces (extra sensor, existing sensor untouched)
        from isaaclab.sensors import ContactSensorCfg
        env_cfg.scene.foot_fric = ContactSensorCfg(
            prim_path="{ENV_REGEX_NS}/Robot/.*_foot", filter_prim_paths_expr=[os.environ.get("W_GROUND", "/World/ground/terrain/GroundPlane/CollisionPlane")],
            track_friction_forces=True, max_contact_data_count_per_prim=int(os.environ.get("W_MAXC", "8")), history_length=0)
    agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=True)
    seed = agent_cfg.seed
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

    def set_fault(active):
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
    res = {"checkpoint": ckpt, "task": args_cli.task, "fault": ftype, "set": fset, "onset": onset, "num_envs": n,
           "actuators": names, "kind": kind, "wrench": os.environ.get("WRENCH", ""), "extra": extra, "modes": {}}
    npz = {"fact": fact.cpu().numpy(), "act_leg": act_leg.cpu().numpy()}
    lim = robot.data.soft_joint_pos_limits[0, leg_j].cpu().numpy(); npz["jlim"] = lim; npz["jdefault"] = robot.data.default_joint_pos[0, leg_j].cpu().numpy()

    for mode in modes:
        with torch.inference_mode():
            random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)
            ctx = set_fault(onset <= 0)
            alive = torch.ones(n, device=dev)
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
                   "werr_orig": torch.zeros(n, device=dev), "werr": torch.zeros(n, device=dev)}
            cc["on"] = False
            cmd_onset = torch.zeros((n, 3), device=dev)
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
            obs, _ = env.reset()
            obs = runner.obs_normalizer(obs).to(dev)
            oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
            oh = runner._update_observation_history(oh, obs, ar)
            unc = ac.calculate_uncertainty_metric(oh)
            for t in range(T):
                if t == onset:
                    if onset > 0:
                        ctx = set_fault(True)
                    q0 = robot.data.joint_pos[ar, fj].clone()
                    if ftype == "hardlock":
                        hardlock_engage(q0)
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
                if mode == "gram":
                    a = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
                else:
                    lat = ac.encode_context(ctx)
                    if mode == "zero":
                        lat = torch.zeros_like(lat)
                    ac.update_distribution(obs, lat, zero_mask)
                    a = ac.action_mean
                if ac.history_epinet:
                    _, _, _, alpha = ac.calculate_epinet_metrics(oh)
                    alpha = alpha.reshape(n, -1).mean(-1)
                else:
                    alpha = torch.ones(n, device=dev)
                wrench.apply()
                obs, rew, dones, _ = env.step(a)
                obs = runner.obs_normalizer(obs).to(dev)
                rid = u.reset_buf.nonzero(as_tuple=False).squeeze(-1)
                oh = runner._update_observation_history(oh, obs, rid)
                unc = ac.calculate_uncertainty_metric(oh)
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
                alive = alive * (1 - term)
            sc = steps.clamp(min=1)
            m = {"norm_return_mean": (tot / 30).mean().item(), "norm_return_sem": ((tot / 30).std() / n ** 0.5).item(),
                 "survival_rate": alive.mean().item(), "post_return_mean": (post / 30).mean().item(),
                 "reward_trace": [round(x, 5) for x in rtrace], "alpha_trace": [round(x, 4) for x in atrace]}
            # breakdown by faulted actuator kind and by actuator
            if ftype != "none":
                kt = np.array(kind)[fact.cpu().numpy()]
                r = (tot / 30).cpu().numpy(); s = alive.cpu().numpy(); p = (post / 30).cpu().numpy()
                m["by_kind"] = {k: {"ret": float(r[kt == k].mean()), "surv": float(s[kt == k].mean()), "post": float(p[kt == k].mean())}
                                for k in sorted(set(kt))}
                fa = fact.cpu().numpy()
                m["by_act"] = {names[a]: {"ret": float(r[fa == a].mean()), "surv": float(s[fa == a].mean())} for a in sorted(set(fa))}
            res["modes"][mode] = m
            npz[mode + "_ret"] = (tot / 30).cpu().numpy(); npz[mode + "_surv"] = alive.cpu().numpy()
            npz[mode + "_steps"] = steps.cpu().numpy()
            npz[mode + "_fj_dev_max"] = fj_dev_max.cpu().numpy(); npz[mode + "_q0"] = q0.cpu().numpy()
            npz[mode + "_cmd_onset"] = cmd_onset.cpu().numpy()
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
            if ftype != "none":
                kt_ = np.array(kind)[fact.cpu().numpy()]
                m["fj_dev_by_kind"] = {k: {"mean": float(fdv[kt_ == k].mean()), "max": float(fdm[kt_ == k].max()),
                                           "max_p95": float(np.percentile(fdm[kt_ == k], 95))} for k in sorted(set(kt_))}
                print(f"[W] {mode} fj_dev_max by kind:", {k: round(v["max"], 4) for k, v in m["fj_dev_by_kind"].items()}, flush=True)
            for k, v in acc.items():
                npz[mode + "_" + k] = (v / (sc[:, None] if v.dim() == 2 else sc)).cpu().numpy()
            bk = "" if ftype == "none" else " " + " ".join(f"{k}={v['ret']:.3f}/{v['surv']:.2f}" for k, v in m["by_kind"].items())
            print(f"[W] {mode} return={m['norm_return_mean']:.3f} surv={m['survival_rate']:.3f} post={m['post_return_mean']:.3f}{bk}", flush=True)
    json.dump(res, open(out + ".json", "w"))
    np.savez_compressed(out + ".npz", **npz)
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
