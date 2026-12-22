# Collect (history, teacher latent target) pairs under the deployed policy, for offline re-training of the history
# encoder (7.24). New file, no algorithm change. Only the first episode of each env is recorded (context fixed).
# Env vars: ENC_OUT (.npz), ENC_LABEL (int), ENC_EVERY (default 10), ENC_START (default 20), WRENCH (see wrench_util)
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

    out_path = os.environ["ENC_OUT"]
    label = int(os.environ.get("ENC_LABEL", "0"))
    every = int(os.environ.get("ENC_EVERY", "10"))
    start = int(os.environ.get("ENC_START", "20"))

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
    wrench = Wrench(env, dev)
    ctx = env.get_context().to(dev).clone()
    rec = {k: [] for k in ["hist", "tgt", "slat", "wr", "env", "step", "ret"]}
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)
    with torch.inference_mode():
        tgt_all = ac.encode_context(ctx)
        alive = torch.ones(n, device=dev)
        ret = torch.zeros(n, device=dev)
        obs, _ = env.reset()
        obs = runner.obs_normalizer(obs).to(dev)
        oh = torch.zeros((n, runner.obs_history_length, obs.shape[1]), device=dev)
        oh = runner._update_observation_history(oh, obs, torch.arange(n, device=dev))
        unc = ac.calculate_uncertainty_metric(oh)
        for t in range(T):
            if t >= start and (t - start) % every == 0:
                idx = (alive > 0).nonzero(as_tuple=False).squeeze(-1)
                rec["hist"].append(oh[idx].reshape(len(idx), -1).half().cpu().numpy())
                rec["tgt"].append(tgt_all[idx].float().cpu().numpy())
                rec["slat"].append(ac.history_encoder(oh)[idx].float().cpu().numpy())
                rec["wr"].append(wrench.state()[idx].float().cpu().numpy())
                rec["env"].append(idx.cpu().numpy())
                rec["step"].append(np.full(len(idx), t))
            a = ac.act_inference(obs, ctx, oh, unc, deterministic=True)
            wrench.apply()
            obs, r, dones, _ = env.step(a)
            obs = runner.obs_normalizer(obs).to(dev)
            ret += r * alive
            rid = env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
            oh = runner._update_observation_history(oh, obs, rid)
            unc = ac.calculate_uncertainty_metric(oh)
            alive = alive * (1 - dones.float())
    out = {k: np.concatenate(v) for k, v in rec.items() if k != "ret"}
    out["label"] = np.full(len(out["env"]), label)
    out["ctx"] = ctx.cpu().numpy()[out["env"], :26].astype(np.float32)
    out["env_return"] = (ret / 30.0).cpu().numpy()
    out["env_survived"] = alive.cpu().numpy()
    np.savez_compressed(out_path, **out)
    print(f"[ENC] label={label} samples={len(out['env'])} return={float((ret/30).mean()):.3f} "
          f"survive={float(alive.mean()):.3f} saved {out_path}", flush=True)
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
