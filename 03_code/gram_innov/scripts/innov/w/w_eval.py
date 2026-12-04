"""Go2-W / Go2 evaluation with per-actuator faults, fault types, onset time and behaviour logging (new file, no algorithm change).
Env vars:
  W_FAULT  none | dead | lock | weak:<s>        fault type applied to ONE actuator per env
  W_SET    all | legs | wheels | "0,5,13"        candidate actuators (0-11 legs in actuator order, 12-15 wheels); env i gets set[i % len]
  W_ONSET  step at which the fault starts (default 0 = from the first step)
  W_MODES  comma list of gram,zero,full            W_OUT  output prefix (<prefix>.json summary, <prefix>.npz per-env data)
  WRENCH   sustained base wrench spec (see wrench_util)
lock = actuator torque zeroed + very large PhysX joint damping (viscous lock at ~zero velocity)."""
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

    cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=True)
    create_custom_env(args_cli.task, **cfg_in.to_dict())
    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs,
                            use_fabric=not args_cli.disable_fabric)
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
    base_leg = legs._effort_scale.clone()
    base_wheel = wheels._effort_scale.clone() if wheels is not None else None
    nl = len(leg_j)
    zero_damp = torch.zeros((n, robot.num_joints), device=dev)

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
                   "wheel_tau_s": torch.zeros((n, len(wheel_j)), device=dev), "leg_tau_s": torch.zeros((n, nl), device=dev)}
            rtrace, atrace = [], []
            obs, _ = env.reset()
            obs = runner.obs_normalizer(obs).to(dev)
            oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
            oh = runner._update_observation_history(oh, obs, ar)
            unc = ac.calculate_uncertainty_metric(oh)
            for t in range(T):
                if t == onset and onset > 0:
                    ctx = set_fault(True)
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
