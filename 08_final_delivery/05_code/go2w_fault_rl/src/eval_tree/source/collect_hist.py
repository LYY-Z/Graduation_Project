# Collect 16-step observation histories under different causes (identifiability check). New file, no algorithm change.
# Env vars: HIST_LABEL (int), HIST_OUT (.npz path), HIST_SEVERITY (static fault strength replacing 0, default 0),
#           HIST_EVERY (sample every k steps, default 10), HIST_START (first step to sample, default 100)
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

    label = int(os.environ["HIST_LABEL"])
    out_path = os.environ["HIST_OUT"]
    severity = float(os.environ.get("HIST_SEVERITY", "0"))
    every = int(os.environ.get("HIST_EVERY", "10"))
    start = int(os.environ.get("HIST_START", "100"))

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

    hists, envs, steps = [], [], []
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)
    with torch.inference_mode():
        alive = torch.ones(n, device=dev)
        obs, _ = env.reset()
        obs = runner.obs_normalizer(obs).to(dev)
        oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        oh = runner._update_observation_history(oh, obs, torch.arange(n, device=dev))
        unc = ac.calculate_uncertainty_metric(oh)
        for t in range(T):
            if t >= start and (t - start) % every == 0:
                idx = alive.nonzero(as_tuple=False).squeeze(-1)
                hists.append(oh[idx].half().cpu().numpy())
                envs.append(idx.cpu().numpy())
                steps.append(np.full(len(idx), t))
            a = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
            obs, _, dones, _ = env.step(a)
            obs = runner.obs_normalizer(obs).to(dev)
            rid = env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
            oh = runner._update_observation_history(oh, obs, rid)
            unc = ac.calculate_uncertainty_metric(oh)
            alive = alive * (1 - dones.float())
    H = np.concatenate(hists); E = np.concatenate(envs); St = np.concatenate(steps)
    np.savez_compressed(out_path, hist=H, env=E, step=St, label=np.full(len(E), label),
                        faulty=faulty.cpu().numpy()[E])
    print(f"[HIST] label={label} samples={len(E)} shape={H.shape} saved {out_path}", flush=True)
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
