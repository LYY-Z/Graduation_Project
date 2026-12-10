"""MoE-FT baseline port (12-08): train the authors' moe-rsl-rl (unchanged, rsl-rl 5.5.1 from a private folder) on our
GRAM Go2-W env with the kdead fault family. New file; GRAM code is only imported, never modified.

Run through run_moe_ft.sh (sets PYTHONPATH = moe_ws/pylib : moe_ws/src/moe-rsl-rl : moe_ws/moe_ft : gram_wfam root).
CLI = GRAM's parser (source.utils.cli_utils) so the env is built exactly like EXP-P (`--alg_name contextual_rl` only
selects "no adversary" for the env inputs; the GRAM algorithm itself is not used). MoE options come from env vars:
  MOEFT_NUM_EXPERTS (6)  MOEFT_HIDDEN ("128,128,128")  MOEFT_PCGRAD (1)  MOEFT_SAVE_EVERY (500)  MOEFT_LOGROOT
  MOEFT_EXPORT (1: export TorchScript policy + a check batch at the end)
Agent hyper-parameters = the authors' released Go2 policy (tested_policies/go2/moe_blind/params/agent.yaml).
"""
import os
import random
from datetime import datetime


def main():
    from source.launcher import args_cli, simulation_app

    import gymnasium as gym
    import isaaclab_tasks  # noqa: F401
    import numpy as np
    import torch
    from isaaclab.utils.io import dump_yaml
    from isaaclab_tasks.utils import parse_env_cfg

    import rsl_rl
    from moe_rsl_rl.runners import MoEOnPolicyRunner

    from source.envs import CUSTOM_ENVS, create_custom_env
    from source.envs.context_env_wrapper import ContextRslRlVecEnvWrapper
    from source.utils.cli_utils import parse_custom_inputs_cfg

    from moe_ft_env import MoeFtVecEnv

    print("[MOEFT] rsl_rl from", rsl_rl.__file__, flush=True)
    assert "moe_ws/pylib" in rsl_rl.__file__, "rsl-rl 5.5.1 must come from the private pylib"
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True

    E = os.environ.get
    seed = args_cli.seed
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed); torch.cuda.manual_seed(seed)

    assert args_cli.task in CUSTOM_ENVS
    inputs_cfg = parse_custom_inputs_cfg(args_cli.task, args_cli.id_context, args_cli, eval_mode=False)
    create_custom_env(args_cli.task, **inputs_cfg.to_dict())
    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs,
                            use_fabric=not args_cli.disable_fabric)
    env_cfg.seed = seed
    # 12-10 S7.43 MOEFT_LEG_SCALE=<s> (default unset = GRAM Go2-W leg scale 0.25 with hips x0.5): the authors' Go2 uses
    # target = action_scale * a + default with action_scale 0.5 for every leg joint (go2_env_cfg.py). Sets the leg position
    # action scale to s for all 12 leg joints (hip multiplier 1.0). Wheels keep our velocity scale 5.0 (no author value exists).
    if E("MOEFT_LEG_SCALE", ""):
        env_cfg.actions.joint_pos.scale = float(E("MOEFT_LEG_SCALE"))
        env_cfg.actions.joint_pos.hip_scale_mult = 1.0
        print(f"[MOEFT] MOEFT_LEG_SCALE={env_cfg.actions.joint_pos.scale}: leg action scale for all 12 leg joints (hip mult 1.0)", flush=True)
    raw = gym.make(args_cli.task, cfg=env_cfg)
    try:
        am_ = raw.unwrapped.action_manager
        print("[MOEFT] action terms: joint_pos scale per joint", [round(float(x), 4) for x in am_.get_term("joint_pos")._scale.flatten()[:12]],
              "| joint_vel scale", am_.get_term("joint_vel")._scale, flush=True)
    except Exception as ex_:
        print("[MOEFT] action scale print failed:", ex_, flush=True)
    inner = ContextRslRlVecEnvWrapper(raw, inputs_cfg)
    inner.seed(seed)
    env = MoeFtVecEnv(inner)

    hidden = [int(x) for x in E("MOEFT_HIDDEN", "128,128,128").split(",")]
    n_exp = int(E("MOEFT_NUM_EXPERTS", "6"))
    cfg = {
        # ---- values of the authors' released Go2 policy (agent.yaml), except logger / save interval / iterations
        "seed": seed, "device": "cuda:0", "num_steps_per_env": 24, "max_iterations": args_cli.max_iterations,
        "save_interval": int(E("MOEFT_SAVE_EVERY", "500")), "check_for_nan": True,
        "obs_groups": {"actor": ["policy"], "critic": ["critic"]},
        "logger": "tensorboard", "run_name": args_cli.run_name or "", "experiment_name": "moe_ft_go2w",
        "class_name": "OnPolicyRunner",
        "actor": {"class_name": "MLPModel", "hidden_dims": hidden, "activation": "elu", "obs_normalization": False,
                  "distribution_cfg": {"class_name": "GaussianDistribution", "init_std": 1.0, "std_type": "scalar"}},
        "critic": {"class_name": "MLPModel", "hidden_dims": hidden, "activation": "elu", "obs_normalization": False,
                   "distribution_cfg": None},
        "algorithm": {"class_name": "PPO", "num_learning_epochs": 5, "num_mini_batches": 4, "learning_rate": 1.0e-3,
                      "schedule": "adaptive", "gamma": 0.99, "lam": 0.95, "entropy_coef": 0.005, "desired_kl": 0.01,
                      "max_grad_norm": 1.0, "optimizer": "adam", "value_loss_coef": 1.0, "use_clipped_value_loss": True,
                      "clip_param": 0.2, "normalize_advantage_per_mini_batch": False, "share_cnn_encoders": False,
                      "rnd_cfg": None, "symmetry_cfg": None},
        "moe_cfg": {"class_name": "MixtureOfExpert", "decomposition": "state",
                    "state_decomposition_cfg": {"who": "actor+critic", "num_experts": n_exp, "gate_hidden_dims": [128],
                                                "top_k": None, "use_gate_loss": False, "use_load_balance_loss": False,
                                                "use_explicit_expert": True, "use_shared_layers": "backbone",
                                                "use_pcgrad": E("MOEFT_PCGRAD", "1") == "1",
                                                "expert_output_dims": None},   # all 16 actions for every expert (deviation)
                    "reward_decomposition_cfg": None},
    }
    root = os.path.abspath(E("MOEFT_LOGROOT", "logs/moe_ft_go2w"))
    log_dir = os.path.join(root, datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + ("_" + args_cli.run_name if args_cli.run_name else ""))
    os.makedirs(os.path.join(log_dir, "params"), exist_ok=True)
    dump_yaml(os.path.join(log_dir, "params", "env.yaml"), env_cfg)
    dump_yaml(os.path.join(log_dir, "params", "agent.yaml"), cfg)
    with open(os.path.join(log_dir, "params", "moeft_env_vars.txt"), "w") as f:
        for k in sorted(os.environ):
            if k.startswith(("GRAM_", "MOEFT_")):
                f.write(f"{k}={os.environ[k]}\n")

    runner = MoEOnPolicyRunner(env, cfg, log_dir=log_dir, device="cuda:0")
    env.runner = runner
    if args_cli.load_run is not None:
        ck = args_cli.load_run if args_cli.load_run.endswith(".pt") else os.path.join(root, args_cli.load_run, args_cli.checkpoint)
        print("[MOEFT] resume from", ck, flush=True)
        runner.load(ck)
    print("[MOEFT] actor:", runner.alg.actor, flush=True)
    runner.learn(num_learning_iterations=args_cli.max_iterations, init_at_random_ep_len=True)

    if E("MOEFT_EXPORT", "1") == "1":
        # TorchScript export (the eval script runs in the GRAM interpreter WITHOUT rsl-rl 5.5.1) + a check batch
        runner.export_policy_to_jit(os.path.join(log_dir, "exported"), "policy.pt")
        pol = runner.alg.get_policy()
        pol.eval()
        obs = env.get_observations()
        with torch.no_grad():
            a_model = pol(obs).detach()
            jit = torch.jit.load(os.path.join(log_dir, "exported", "policy.pt"), map_location="cuda:0")
            a_jit = jit(obs["policy"]).detach()
        print(f"[MOEFT] export check in-process: max |jit - model| {(a_jit - a_model).abs().max().item():.2e}; "
              f"idx histogram of the check batch {torch.bincount(obs['policy'][:, -1].long(), minlength=n_exp).tolist()}", flush=True)
        torch.save({"obs": obs["policy"].cpu(), "act": a_model.cpu()}, os.path.join(log_dir, "exported", "check_batch.pt"))
    env.close()
    simulation_app.close()


if __name__ == "__main__":
    main()
