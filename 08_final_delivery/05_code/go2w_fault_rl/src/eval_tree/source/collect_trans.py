# Collect one-step transitions for the consistency-residual feasibility check (method v2). New file, no algorithm change.
# Per sampled step: obs (normalized, 45), action (12), next obs (normalized, 45), student latent before alpha scaling
# (base output, 8 = env 0-3 / act 4-7), epinet per-dim variance (8), scalar alpha, scenario label, env id, step.
# Env vars: TR_LABEL (int), TR_OUT (.npz), TR_SEVERITY (static fault strength replacing 0, default 0),
#           TR_EVERY (default 5), TR_START (default 100)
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

    label = int(os.environ["TR_LABEL"])
    out_path = os.environ["TR_OUT"]
    severity = float(os.environ.get("TR_SEVERITY", "0"))
    every = int(os.environ.get("TR_EVERY", "5"))
    start = int(os.environ.get("TR_START", "100"))

    cfg_in = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=True)
    create_custom_env(args_cli.task, **cfg_in.to_dict())
    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs,
                            use_fabric=not args_cli.disable_fabric)
    agent_cfg = parse_agent_cfg(args_cli.task, args_cli, eval_mode=True)
    seed = agent_cfg.seed
    env = ContextRslRlVecEnvWrapper(gym.make(args_cli.task, cfg=env_cfg), cfg_in)
    tmp = os.path.join(os.path.dirname(os.path.abspath(out_path)), "_runner_tmp")
    runner = GRAMOnPolicyRunner(env, legacy_runner_cfg(agent_cfg.to_dict()), log_dir=tmp, device=agent_cfg.device)
    runner.load(get_checkpoint_path(os.path.abspath(os.path.join("logs", agent_cfg.experiment_name)),
                                    agent_cfg.load_run, agent_cfg.load_checkpoint))
    env.seed(seed)
    runner.eval_mode()
    ac = runner.alg.actor_critic
    dev = runner.device
    n = env.num_envs
    T = env.unwrapped.max_episode_length

    act = env.unwrapped.scene["robot"].actuators["base_legs"]
    scale = act._effort_scale.clone()
    faulty = torch.where((scale == 0).any(-1), (scale == 0).float().argmax(-1), torch.full((n,), -1, device=dev))
    if severity > 0:
        scale = torch.where(scale == 0, torch.full_like(scale, severity), scale)
    act._effort_scale[:] = scale
    env._set_context()
    ctx = env.get_context().to(dev)

    rec = {k: [] for k in ["obs", "act", "nobs", "lat", "var", "alpha", "env", "step"]}
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)
    with torch.inference_mode():
        alive = torch.ones(n, device=dev)
        obs, _ = env.reset()
        obs = runner.obs_normalizer(obs).to(dev)
        oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        oh = runner._update_observation_history(oh, obs, torch.arange(n, device=dev))
        unc = ac.calculate_uncertainty_metric(oh)
        for t in range(T):
            a = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
            take = t >= start and (t - start) % every == 0
            if take:
                latent_all, latent_base, _ = ac.encode_history_epinet(oh)
                var = latent_all.var(dim=0)
                _, _, _, alpha = ac.calculate_epinet_metrics(oh)
                obs_t = obs.clone(); a_t = a.clone()
            nobs, _, dones, _ = env.step(a)
            nobs = runner.obs_normalizer(nobs).to(dev)
            if take:
                ok = (alive > 0) & (dones == 0)
                idx = ok.nonzero(as_tuple=False).squeeze(-1)
                rec["obs"].append(obs_t[idx].half().cpu().numpy())
                rec["act"].append(a_t[idx].half().cpu().numpy())
                rec["nobs"].append(nobs[idx].half().cpu().numpy())
                rec["lat"].append(latent_base[idx].float().cpu().numpy())
                rec["var"].append(var[idx].float().cpu().numpy())
                rec["alpha"].append(alpha[idx].float().cpu().numpy())
                rec["env"].append(idx.cpu().numpy())
                rec["step"].append(np.full(len(idx), t))
            obs = nobs
            rid = env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
            oh = runner._update_observation_history(oh, obs, rid)
            unc = ac.calculate_uncertainty_metric(oh)
            alive = alive * (1 - dones.float())
    out = {k: np.concatenate(v) for k, v in rec.items()}
    out["label"] = np.full(len(out["env"]), label)
    out["faulty"] = faulty.cpu().numpy()[out["env"]]
    # true per-env actuator strength (12) and teacher context (first 26 dims: mass, friction, bias12, motor12)
    out["mstr"] = scale.cpu().numpy()[out["env"]].astype(np.float32)
    out["ctx"] = ctx.cpu().numpy()[out["env"], :26].astype(np.float32)
    np.savez_compressed(out_path, **out)
    print(f"[TRANS] label={label} samples={len(out['env'])} saved {out_path}", flush=True)
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
