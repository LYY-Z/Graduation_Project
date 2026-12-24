# Evaluation script for the innovation experiments (gram_innov only; no algorithm file is modified).
#
# Ways of forming the latent / acting (SCREEN_MODES, comma list):
#   full           : teacher with the true 26-dim context
#   selective      : teacher, context of SCREEN_FAULT_GROUP set to 0 (middle of training range)
#   nominal        : teacher, whole context set to 0
#   zero           : latent z = 0 (GRAM robust point)
#   motor_hidden   : teacher, the 12 motor-strength dims set to 0 (fault information removed at test time)
#   motor_shuffled : teacher, motor-strength dims rolled by one joint (wrong fault identification)
#   gram           : deployed policy (GRAM: history encoder + alpha; contextual RL: student)
# Context layout: [mass(1), friction(1), joint_bias(12) = dims 2..13, motor_strength(12) = dims 14..25].
#
# Fault options (applied after the env is built, by editing the actuator's effort scale):
#   SCREEN_FAULT_SEVERITY = s   static faults created by --motor_fault_indices get strength s instead of 0
#   SCREEN_MIDRUN_STEP   = k    at step k every env loses one random motor (strength = severity, default 0);
#                               teacher modes receive the updated context immediately (oracle identification)
# Output (SCREEN_OUT): JSON with per-mode summary and per-env arrays (returns, faulty motor, survival).

import json
import os
import random


def main():
    from source.launcher import args_cli, simulation_app

    import gymnasium as gym
    import isaaclab_tasks  # noqa: F401
    import numpy as np
    import torch
    from isaaclab_tasks.utils import get_checkpoint_path, parse_env_cfg

    from source.algs import GRAMOnPolicyRunner
    from source.compat.runner_config import legacy_runner_cfg
    from source.envs import create_custom_env
    from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper
    from source.utils.cli_utils import parse_agent_cfg, parse_custom_inputs_cfg

    groups = {"none": [], "env": [0, 1], "act": list(range(2, 26))}
    motor_dims = list(range(14, 26))
    fault_group = os.environ.get("SCREEN_FAULT_GROUP", "none")
    out_path = os.environ["SCREEN_OUT"]
    modes = os.environ.get("SCREEN_MODES", "full,selective,nominal,zero,gram").split(",")
    severity = float(os.environ.get("SCREEN_FAULT_SEVERITY", "0"))
    midrun_step = int(os.environ.get("SCREEN_MIDRUN_STEP", "-1"))
    gate_path = os.environ.get("SCREEN_PLAUS_GATE", "")
    gate_start = int(os.environ.get("SCREEN_GATE_START", "100"))
    gate_win = int(os.environ.get("SCREEN_GATE_WINDOW", "50"))
    soft_hi = float(os.environ.get("SCREEN_SOFT_HI", "1.5"))

    eval_inputs_cfg = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=True)
    eval_inputs_dict = eval_inputs_cfg.to_dict()
    create_custom_env(args_cli.task, **eval_inputs_dict)
    env_cfg = parse_env_cfg(
        args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs, use_fabric=not args_cli.disable_fabric
    )
    agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=True)
    seed = agent_cfg.seed

    log_root = os.path.abspath(os.path.join("logs", agent_cfg.experiment_name))
    env = gym.make(args_cli.task, cfg=env_cfg)
    env = ContextRslRlVecEnvWrapper(env, eval_inputs_cfg)
    scratch_dir = os.path.join(os.path.dirname(os.path.abspath(out_path)), "_runner_tmp")
    runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=scratch_dir, device=agent_cfg.device)
    ckpt = get_checkpoint_path(log_root, agent_cfg.load_run, agent_cfg.load_checkpoint)
    print(f"[SCREEN] checkpoint: {ckpt}")
    runner.load(ckpt)
    env.seed(seed)
    runner.eval_mode()

    ac = runner.alg.actor_critic
    dev = runner.device
    enc_path = os.environ.get("SCREEN_ENC", "")
    if enc_path:
        ac.history_encoder.load_state_dict(torch.load(enc_path, map_location=dev)["state_dict"])
        print(f"[SCREEN] history encoder replaced by {enc_path}", flush=True)
    from source.wrench_util import Wrench
    wrench = Wrench(env, dev)
    n = env.num_envs
    T = env.unwrapped.max_episode_length
    zero_mask = torch.zeros((n, 1), device=dev)
    gate = None
    if gate_path:
        g = torch.load(gate_path, map_location=dev)
        gnet = torch.nn.Sequential(torch.nn.Linear(8, 128), torch.nn.ELU(), torch.nn.Linear(128, 128),
                                   torch.nn.ELU(), torch.nn.Linear(128, 12)).to(dev)
        gnet.load_state_dict(g["state_dict"])
        gnet.eval()
        gate = {"net": gnet, "mu": g["mu"].to(dev), "sd": g["sd"].to(dev), "ref": g["ref"].to(dev),
                "thr": float(g["thr"]), "low": float(g["low"]), "k": int(g["k"])}
        print(f"[SCREEN] plaus gate loaded: thr={gate['thr']:.4f} low={gate['low']:.4f} k={gate['k']}", flush=True)
    actuator = env.unwrapped.scene["robot"].actuators["base_legs"]
    base_scale = actuator._effort_scale.clone()

    # static fault severity: replace the zeroed motor by the requested strength
    static_fault = (base_scale == 0).any(dim=-1)
    static_motor = torch.where(static_fault, (base_scale == 0).float().argmax(dim=-1), torch.full((n,), -1, device=dev))
    if severity > 0:
        base_scale = torch.where(base_scale == 0, torch.full_like(base_scale, severity), base_scale)

    def apply_scale(scale):
        actuator._effort_scale[:] = scale
        env._set_context()
        return env.get_context().to(dev).clone()

    # mid-run fault: one random motor per env (fixed by seed, same for every mode)
    gen = torch.Generator(device="cpu").manual_seed(1234)
    midrun_motor = torch.randint(0, 12, (n,), generator=gen).to(dev)
    midrun_scale = base_scale.clone()
    if midrun_step >= 0:
        midrun_scale[torch.arange(n, device=dev), midrun_motor] = severity

    results = {
        "fault_group": fault_group,
        "severity": severity,
        "midrun_step": midrun_step,
        "checkpoint": ckpt,
        "num_envs": n,
        "params": {k: str(v) for k, v in eval_inputs_dict.items()},
        "wrench": os.environ.get("WRENCH", ""),
        "encoder": os.environ.get("SCREEN_ENC", ""),
        "static_faulty_motor": static_motor.tolist(),
        "midrun_faulty_motor": midrun_motor.tolist() if midrun_step >= 0 else None,
        "modes": {},
    }

    def transform(ctx, mode):
        c = ctx.clone()
        if mode == "selective" and groups[fault_group]:
            c[:, groups[fault_group]] = 0.0
        elif mode == "nominal":
            c[:] = 0.0
        elif mode == "motor_hidden":
            c[:, motor_dims] = 0.0
        elif mode == "motor_shuffled":
            c[:, motor_dims] = torch.roll(c[:, motor_dims], shifts=1, dims=1)
        return c

    def run_mode(mode):
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.manual_seed(seed)
        ctx = apply_scale(base_scale)

        alive = torch.ones(n, device=dev)
        total_rewards = torch.zeros(n, device=dev)
        post_rewards = torch.zeros(n, device=dev)
        alpha_sum = torch.zeros(n, device=dev)
        var_sum = torch.zeros((n, ac.history_encoder[-1].out_features), device=dev)
        steps = torch.zeros(n, device=dev)
        alive_at_fault = torch.ones(n, device=dev)
        alpha_trace = []   # mean alpha over alive envs at each step (detection latency)
        reward_trace = []  # mean per-step reward over alive envs (recovery curve)
        group = getattr(ac, "group_uncertainty", False)
        ga_env_trace, ga_act_trace = [], []
        ga_env_sum = torch.zeros(n, device=dev)
        ga_act_sum = torch.zeros(n, device=dev)
        gbuf = torch.zeros((n, gate_win), device=dev)
        gcnt = torch.zeros(n, device=dev)
        gated = torch.zeros(n, dtype=torch.bool, device=dev)
        gate_steps = torch.zeros(n, device=dev)
        first_trig = torch.full((n,), -1.0, device=dev)
        soft_sum = torch.zeros(n, device=dev)

        obs, _ = env.reset()
        obs = runner.obs_normalizer(obs).to(dev)
        obs_history = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        obs_history = runner._update_observation_history(obs_history, obs, torch.arange(n, device=dev))
        unc = ac.calculate_uncertainty_metric(obs_history)

        for t in range(T):
            if t == midrun_step:
                ctx = apply_scale(midrun_scale)
                alive_at_fault = alive.clone()
            if ac.history_epinet:  # only GRAM has an epinet; contextual RL / others skip these statistics
                latent_all, _, _ = ac.encode_history_epinet(obs_history)
                var_sum += latent_all.var(dim=0) * alive.unsqueeze(-1)
                _, _, _, alpha_t = ac.calculate_epinet_metrics(obs_history)
                alpha_sum += alpha_t * alive
                alpha_trace.append(((alpha_t * alive).sum() / alive.sum().clamp(min=1)).item())
            if group:
                a_env, a_act = ac.calculate_group_alphas(obs_history)
                ga_env_sum += a_env * alive
                ga_act_sum += a_act * alive
                ga_env_trace.append(((a_env * alive).sum() / alive.sum().clamp(min=1)).item())
                ga_act_trace.append(((a_act * alive).sum() / alive.sum().clamp(min=1)).item())
            steps += alive

            if mode == "gram":
                actions = ac.act_inference(obs, ctx, obs_history, unc, deterministic=True)
            elif mode in ("plaus_gate", "gateall"):
                a_gram = ac.act_inference(obs, ctx, obs_history, unc, deterministic=True).clone()
                lat_raw = ac.history_encoder(obs_history).clone()
                if t >= gate_start:
                    m = gate["net"]((lat_raw - gate["mu"]) / gate["sd"])
                    dist = torch.cdist(m, gate["ref"]).topk(gate["k"], largest=False).values.mean(1)
                    gbuf[:, (t - gate_start) % gate_win] = dist
                    gcnt = (gcnt + 1).clamp(max=gate_win)
                    gmean = gbuf.sum(1) / gcnt.clamp(min=1)
                    gated = torch.where(gated, gmean > gate["low"], gmean > gate["thr"])
                lat0 = lat_raw.clone()
                if mode == "gateall":
                    lat0[:] = 0.0
                else:
                    lat0[..., lat0.shape[-1] // 2:] = 0.0
                ac.update_distribution(obs, lat0, zero_mask)
                actions = torch.where(gated.unsqueeze(-1), ac.action_mean, a_gram)
                newly = gated & (first_trig < 0) & (alive > 0)
                first_trig[newly] = float(t)
                gate_steps += gated.float() * alive
            elif mode == "plaus_soft":
                lat_raw = ac.history_encoder(obs_history).clone()
                a_soft = torch.ones(n, device=dev)
                if t >= gate_start:
                    m = gate["net"]((lat_raw - gate["mu"]) / gate["sd"])
                    dist = torch.cdist(m, gate["ref"]).topk(gate["k"], largest=False).values.mean(1)
                    gbuf[:, (t - gate_start) % gate_win] = dist
                    gcnt = (gcnt + 1).clamp(max=gate_win)
                    gmean = gbuf.sum(1) / gcnt.clamp(min=1)
                    hi = gate["thr"] * soft_hi
                    a_soft = ((hi - gmean) / (hi - gate["thr"])).clamp(0.0, 1.0)
                h = lat_raw.shape[-1] // 2
                lat_raw[..., h:] = lat_raw[..., h:] * a_soft.unsqueeze(-1)
                ac.update_distribution(obs, lat_raw, zero_mask)
                actions = ac.action_mean
                soft_sum += a_soft * alive
            elif mode.startswith("scaledg_"):
                _, sx, sd = mode.split("_")
                if t < int(sd):
                    actions = ac.act_inference(obs, ctx, obs_history, unc, deterministic=True)
                else:
                    lat_s = ac.history_encoder(obs_history).clone()
                    hh = lat_s.shape[-1] // 2
                    lat_s[..., hh:] = lat_s[..., hh:] * float(sx)
                    ac.update_distribution(obs, lat_s, zero_mask)
                    actions = ac.action_mean
            elif mode in ("teacher_act", "teacher_env", "shuffle_act"):
                lat_s = ac.history_encoder(obs_history).clone()
                hh = lat_s.shape[-1] // 2
                if mode == "shuffle_act":
                    lat_s[..., hh:] = torch.roll(lat_s[..., hh:], shifts=1, dims=0)
                else:
                    lat_t = ac.encode_context(ctx)
                    if mode == "teacher_act":
                        lat_s[..., hh:] = lat_t[..., hh:]
                    else:
                        lat_s[..., :hh] = lat_t[..., :hh]
                ac.update_distribution(obs, lat_s, zero_mask)
                actions = ac.action_mean
            elif mode.startswith("scaled_"):
                _, sx, sd = mode.split("_")
                lat_s = ac.history_encoder(obs_history).clone()
                hh = lat_s.shape[-1] // 2
                if t >= int(sd):
                    lat_s[..., hh:] = lat_s[..., hh:] * float(sx)
                ac.update_distribution(obs, lat_s, zero_mask)
                actions = ac.action_mean
            elif mode.startswith("scaleact_"):
                lat_s = ac.history_encoder(obs_history).clone()
                hh = lat_s.shape[-1] // 2
                lat_s[..., hh:] = lat_s[..., hh:] * float(mode.split("_", 1)[1])
                ac.update_distribution(obs, lat_s, zero_mask)
                actions = ac.action_mean
            elif mode in ("zero_env", "zero_act", "student_raw"):
                # student estimate from history BEFORE alpha scaling (base output = deployed default)
                latent = ac.history_encoder(obs_history).clone()
                h = latent.shape[-1] // 2
                if mode == "zero_env":
                    latent[..., :h] = 0.0
                elif mode == "zero_act":
                    latent[..., h:] = 0.0
                ac.update_distribution(obs, latent, zero_mask)
                actions = ac.action_mean
            else:
                if mode == "zero":
                    latent = torch.zeros_like(ac.encode_context(ctx))
                else:
                    latent = ac.encode_context(transform(ctx, mode))
                ac.update_distribution(obs, latent, zero_mask)
                actions = ac.action_mean

            wrench.apply()
            obs, rewards, dones, _ = env.step(actions)
            obs = runner.obs_normalizer(obs).to(dev)
            reset_ids = env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
            if mode in ("plaus_gate", "plaus_soft", "gateall") and len(reset_ids) > 0:
                gbuf[reset_ids] = 0.0
                gcnt[reset_ids] = 0.0
                gated[reset_ids] = False
            obs_history = runner._update_observation_history(obs_history, obs, reset_ids)
            unc = ac.calculate_uncertainty_metric(obs_history)

            reward_trace.append(((rewards * alive).sum() / alive.sum().clamp(min=1)).item())
            total_rewards += rewards * alive
            if midrun_step >= 0 and t >= midrun_step:
                post_rewards += rewards * alive
            alive = alive * (1 - dones.float())

        norm = total_rewards / 30.0
        steps_c = steps.clamp(min=1)
        survived = (steps >= T - 1).float()
        res = {
            "norm_return_mean": norm.mean().item(),
            "norm_return_sem": (norm.std() / n**0.5).item(),
            "survival_rate": survived.mean().item(),
            "alpha_mean": (alpha_sum / steps_c).mean().item(),
            "epinet_var_per_dim": (var_sum / steps_c.unsqueeze(-1)).mean(dim=0).tolist(),
            "per_env_return": [round(x, 4) for x in norm.tolist()],
            "per_env_survived": survived.tolist(),
            "alpha_trace": [round(x, 4) for x in alpha_trace],
            "reward_trace": [round(x, 5) for x in reward_trace],
            "alive_frac_end": alive.mean().item(),
        }
        if group:
            res["alpha_env_mean"] = (ga_env_sum / steps_c).mean().item()
            res["alpha_act_mean"] = (ga_act_sum / steps_c).mean().item()
            res["alpha_env_trace"] = [round(x, 4) for x in ga_env_trace]
            res["alpha_act_trace"] = [round(x, 4) for x in ga_act_trace]
        if mode == "plaus_soft":
            res["soft_alpha_act_mean"] = (soft_sum / steps_c).mean().item()
            res["soft_hi_factor"] = soft_hi
        if mode in ("plaus_gate", "gateall"):
            res["gate_frac_alive_steps"] = (gate_steps / steps_c).mean().item()
            res["gate_ever_frac"] = (first_trig >= 0).float().mean().item()
            ft = first_trig[first_trig >= 0]
            res["gate_first_step_mean"] = ft.mean().item() if len(ft) else -1.0
            res["gate_thr"] = gate["thr"]
            res["per_env_gate_frac"] = [round(x, 4) for x in (gate_steps / steps_c).tolist()]
        if midrun_step >= 0:
            post_norm = post_rewards / (0.03 * (T - midrun_step))
            res["post_fault_return_mean"] = post_norm.mean().item()
            res["alive_at_fault_rate"] = alive_at_fault.mean().item()
            res["survive_given_alive_at_fault"] = (
                (survived * alive_at_fault).sum() / alive_at_fault.sum().clamp(min=1)
            ).item()
        results["modes"][mode] = res
        extra = f" post={res['post_fault_return_mean']:.3f}" if midrun_step >= 0 else ""
        if group:
            extra += f" a_env={res['alpha_env_mean']:.3f} a_act={res['alpha_act_mean']:.3f}"
        if mode == "plaus_gate":
            extra += f" gate_frac={res['gate_frac_alive_steps']:.3f} ever={res['gate_ever_frac']:.3f}"
        print(f"[SCREEN] {mode:14s} return={res['norm_return_mean']:.3f} survive={res['survival_rate']:.3f} "
              f"alpha={res['alpha_mean']:.3f}{extra}", flush=True)

    for mode in modes:
        with torch.inference_mode():
            run_mode(mode)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f)
    print(f"[SCREEN] saved {out_path}", flush=True)

    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
