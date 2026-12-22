# Zero-training screening for "selective fallback" (hypothesis H1). Not part of the original GRAM code.
#
# Loads a trained GRAM checkpoint and runs the same environments under five ways of forming the latent:
#   full      : teacher with the true 26-dim context                      (upper bound: knows everything)
#   selective : teacher, true context except the faulty group set to 0     (knows only the healthy part)
#   nominal   : teacher with all context set to 0 (= middle of training range)
#   zero      : latent z = 0 (GRAM's robust point, i.e. total fallback)
#   gram      : GRAM as deployed (history encoder + epinet + alpha blend)
# Context layout (context_env_wrapper._set_context): [mass(1), friction(1), joint_bias(12), motor_strength(12)],
# each normalized to [-1, 1] over the training range, so 0 = middle of the training range.
#
# Settings come from environment variables (the GRAM CLI is left untouched):
#   SCREEN_FAULT_GROUP = none | env | act      which group is treated as untrusted in "selective"
#   SCREEN_OUT         = path of the JSON result file
#   SCREEN_MODES       = comma list (default: full,selective,nominal,zero,gram)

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
    fault_group = os.environ.get("SCREEN_FAULT_GROUP", "none")
    out_path = os.environ["SCREEN_OUT"]
    modes = os.environ.get("SCREEN_MODES", "full,selective,nominal,zero,gram").split(",")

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
    ctx = runner.alg.context.to(dev).clone()
    assert ctx.shape[1] == 26, f"unexpected context dim {ctx.shape}"
    n = env.num_envs
    T = env.unwrapped.max_episode_length
    zero_mask = torch.zeros((n, 1), device=dev)

    ctx_sel = ctx.clone()
    if groups[fault_group]:
        ctx_sel[:, groups[fault_group]] = 0.0

    results = {
        "fault_group": fault_group,
        "checkpoint": ckpt,
        "num_envs": n,
        "params": {k: str(v) for k, v in eval_inputs_dict.items()},
        "context_mean": ctx.mean(dim=0).tolist(),
        "modes": {},
    }

    def run_mode(mode):
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.cuda.manual_seed(seed)

        alive = torch.ones(n, device=dev)
        total_rewards = torch.zeros(n, device=dev)
        alpha_sum = torch.zeros(n, device=dev)
        var_sum = torch.zeros((n, ac.history_encoder[-1].out_features), device=dev)
        steps = torch.zeros(n, device=dev)

        obs, _ = env.reset()
        obs = runner.obs_normalizer(obs).to(dev)
        obs_history = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        obs_history = runner._update_observation_history(obs_history, obs, torch.arange(n, device=dev))
        unc = ac.calculate_uncertainty_metric(obs_history)

        for _t in range(T):
            latent_all, _, _ = ac.encode_history_epinet(obs_history)
            var_sum += latent_all.var(dim=0) * alive.unsqueeze(-1)
            _, _, _, alpha_t = ac.calculate_epinet_metrics(obs_history)
            alpha_sum += alpha_t * alive
            steps += alive

            if mode == "gram":
                actions = ac.act_inference(obs, ctx, obs_history, unc, deterministic=True)
            else:
                if mode == "full":
                    latent = ac.encode_context(ctx)
                elif mode == "selective":
                    latent = ac.encode_context(ctx_sel)
                elif mode == "nominal":
                    latent = ac.encode_context(torch.zeros_like(ctx))
                elif mode == "zero":
                    latent = torch.zeros_like(ac.encode_context(ctx))
                else:
                    raise ValueError(mode)
                ac.update_distribution(obs, latent, zero_mask)
                actions = ac.action_mean

            obs, rewards, dones, _ = env.step(actions)
            obs = runner.obs_normalizer(obs).to(dev)
            reset_ids = env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
            obs_history = runner._update_observation_history(obs_history, obs, reset_ids)
            unc = ac.calculate_uncertainty_metric(obs_history)

            total_rewards += rewards * alive
            alive = alive * (1 - dones.float())

        norm = total_rewards / 30.0
        steps_c = steps.clamp(min=1)
        res = {
            "norm_return_mean": norm.mean().item(),
            "norm_return_std_over_envs": norm.std().item(),
            "survival_rate": (steps >= T - 1).float().mean().item(),
            "alpha_mean": (alpha_sum / steps_c).mean().item(),
            "epinet_var_per_dim": (var_sum / steps_c.unsqueeze(-1)).mean(dim=0).tolist(),
        }
        results["modes"][mode] = res
        print(f"[SCREEN] {mode:9s} return={res['norm_return_mean']:.3f} survive={res['survival_rate']:.3f} "
              f"alpha={res['alpha_mean']:.3f}", flush=True)

    for mode in modes:
        # env buffers become inference tensors after stepping, so reset must also run in inference mode
        with torch.inference_mode():
            run_mode(mode)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"[SCREEN] saved {out_path}", flush=True)

    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
