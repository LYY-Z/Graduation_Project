# Copyright (C) 2024-2025 Mitsubishi Electric Research Laboratories (MERL)
# Copyright (C) 2021 ETH Zurich, NVIDIA CORPORATION
#
# SPDX-License-Identifier: BSD-3-Clause

"""GRAM on-policy runner."""


from __future__ import annotations

import copy
import os
import statistics
import time
from collections import deque

import torch
from rsl_rl.env import VecEnv
from rsl_rl.modules import EmpiricalNormalization
from rsl_rl.runners import OnPolicyRunner
from rsl_rl.utils import store_code_state
from torch.utils.tensorboard import SummaryWriter as TensorboardSummaryWriter

from source.algs.gram.gram_actor_critic import GRAMActorCritic
from source.algs.gram.gram_adversary import GRAMAdversary
from source.algs.gram.gram_ppo import GRAMPPO


class GRAMOnPolicyRunner(OnPolicyRunner):
    """GRAM on-policy runner for training and evaluation."""

    def __init__(self, env: VecEnv, train_cfg, log_dir=None, device="cpu"):
        self.cfg = train_cfg
        self.alg_cfg = train_cfg["algorithm"]
        self.policy_cfg = train_cfg["policy"]
        self.device = device
        self.env = env

        # context
        context = self.env.get_context()
        num_context = context.shape[1]

        obs, extras = self.env.get_observations()
        num_obs = obs.shape[1]
        if "critic" in extras["observations"]:
            num_critic_obs = extras["observations"]["critic"].shape[1]
        else:
            num_critic_obs = num_obs
        num_adversary_actions = 1
        self.obs_history_length = self.policy_cfg["obs_history_length"]
        actor_critic_class = eval(self.policy_cfg.pop("class_name"))  # GRAMActorCritic
        actor_critic: GRAMActorCritic = actor_critic_class(
            num_obs, num_critic_obs, self.env.num_actions, num_context, **self.policy_cfg
        ).to(self.device)
        alg_class = eval(self.alg_cfg.pop("class_name"))  # GRAMPPO
        self.alg: GRAMPPO = alg_class(actor_critic, device=self.device, **self.alg_cfg)
        self.num_steps_per_env = self.cfg["num_steps_per_env"]
        self.save_interval = int(os.environ.get("GRAM_SAVE_EVERY", self.cfg["save_interval"]))   # 12-08 T1: pure setting
        self._gram_save_at = {int(x) for x in os.environ.get("GRAM_SAVE_AT", "").split(",") if x.strip()}   # 12-14 (default off): extra save iterations
        if self._gram_save_at:
            print(f"[SAVEAT] GRAM_SAVE_AT: extra checkpoints at iterations {sorted(self._gram_save_at)} (plus every {self.save_interval})", flush=True)
        if os.environ.get("GRAM_LR_FIXED", ""):   # 12-11 S7.47 X1a: fixed learning rate, no adaptive-KL change (default off)
            self.alg.learning_rate = float(os.environ["GRAM_LR_FIXED"]); self.alg.schedule = "fixed"
            for _pg in self.alg.optimizer.param_groups:
                _pg["lr"] = self.alg.learning_rate
            print(f"[LRFIX] GRAM_LR_FIXED: lr {self.alg.learning_rate} fixed, schedule {self.alg.schedule}, optimizer lr "
                  f"{[g_['lr'] for g_ in self.alg.optimizer.param_groups]} (adaptive-KL lr change off)", flush=True)
        self._lrr = None
        if os.environ.get("GRAM_LR_REPLAY", ""):   # 12-12 S7.59: per-iteration lr replay from a log file (default off)
            self._lrr = {}
            for _ln in open(os.environ["GRAM_LR_REPLAY"]):
                if _ln.strip():
                    _i, _v = _ln.split(); self._lrr[int(_i)] = float(_v)
            self.alg.schedule = "fixed"
            print(f"[LRR] GRAM_LR_REPLAY {os.environ['GRAM_LR_REPLAY']}: {len(self._lrr)} iterations {min(self._lrr)}..{max(self._lrr)}; "
                  f"one lr per iteration for all its minibatches; schedule {self.alg.schedule} (adaptive-KL lr change off)", flush=True)
        self.empirical_normalization = self.cfg["empirical_normalization"]
        if self.empirical_normalization:
            self.obs_normalizer = EmpiricalNormalization(shape=[num_obs], until=None).to(self.device)
            self.critic_obs_normalizer = EmpiricalNormalization(shape=[num_critic_obs], until=None).to(self.device)
        else:
            self.obs_normalizer = torch.nn.Identity()  # no normalization
            self.critic_obs_normalizer = torch.nn.Identity()  # no normalization
        if getattr(self.alg.actor_critic, "legshare", False):   # 12-08 S2: the shared-leg actor needs the obs statistics
            self.alg.actor_critic.actor._norm[0] = self.obs_normalizer
            print("[LS] GRAM_LEGSHARE=1: shared-leg actor, 4 frames x (53 obs + 30 ctx + 1 bit) -> 4 actions; log std per joint type (4)", flush=True)
        if getattr(self.alg.actor_critic, "mirror_avg", False):   # 12-09 S7.23: mirrored obs are renormalized with these statistics
            self.alg.actor_critic._ma_norm[0] = self.obs_normalizer
        if os.environ.get("GRAM_SYM_AUG", "0") == "1":   # 12-08 S1: left-right symmetry data augmentation
            from source.algs.gram.gram_ppo import SymLR
            assert num_obs == 53 and num_critic_obs == 53 and num_context == 30 and self.env.num_actions == 16, (num_obs, num_critic_obs, num_context)
            assert self.policy_cfg.get("act_from_context", True) and not self.cfg["train_and_finetune"], "S1 only wired for contextual_rl"
            self.alg.sym = SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device)
            print(f"[SYM] GRAM_SYM_AUG=1: left-right mirrored copy appended to every PPO minibatch "
                  f"(num_mini_batches {self.alg.num_mini_batches} kept, minibatch doubles)", flush=True)
            if os.environ.get("GRAM_SYM_AUG_GROUP", "2") == "4":   # 12-09 S7.28: full group {I, M, S, MS}
                self.alg.sym_extra = [SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device, frame="S"),
                                      SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device, frame="MS")]
                print("[SYM] GRAM_SYM_AUG_GROUP=4: copies under M (left-right), S (front-rear leg swap from legshare _maps), "
                      "and M then S appended to every PPO minibatch (minibatch x4); KL / entropy on the original quarter", flush=True)
            if self.alg.sym.isfix:   # 12-09 §7.21 B (line restored 22:05; the aug4 patch had dropped it, print only)
                print("[SYM-ISFIX] GRAM_SYM_AUG_ISFIX=1: mirrored half's old log-prob = old policy (snapshot at update start) "
                      "at mirrored obs/context, mirrored action; everything else as GRAM_SYM_AUG", flush=True)
        elif os.environ.get("GRAM_SYM_AUG_ISFIX", "0") == "1" or os.environ.get("GRAM_SYM_AUG_GROUP", "2") != "2":
            raise RuntimeError("GRAM_SYM_AUG_ISFIX=1 / GRAM_SYM_AUG_GROUP require GRAM_SYM_AUG=1")
        if os.environ.get("GRAM_TEACH", ""):   # 12-09 S7.27 teacher guidance
            from source.algs.gram.gram_ppo import TeachLoss
            assert os.environ.get("GRAM_SYM_AUG", "0") != "1" and float(os.environ.get("GRAM_MIRROR_LOSS", "0")) == 0
            assert os.environ.get("GRAM_LEGSHARE_FR", "0") != "1"   # 12-10 S7.33 D: GRAM_MIRROR_AVG=1 student allowed (teachers built without it)
            assert num_obs == 53 and num_context == 30 and self.env.num_actions == 16 and self.empirical_normalization
            assert self.policy_cfg.get("act_from_context", True) and not self.cfg["train_and_finetune"], "S7.27 only wired for contextual_rl"
            _ents = []
            for _l in open(os.path.join(os.environ["GRAM_TEACH"], "teachers.txt")):
                if _l.strip() and not _l.startswith("#"):
                    _s, _p = _l.strip().split("|"); _ents.append(([int(a) for a in _s.split("+")], _p))
            _pc = copy.deepcopy(self.policy_cfg)

            def _mk(path, _pc=_pc):
                _keep = {k: os.environ.get(k) for k in ("GRAM_LEGSHARE", "GRAM_LS_NOBIT", "GRAM_MIRROR_AVG")}
                os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_LS_NOBIT", None); os.environ.pop("GRAM_MIRROR_AVG", None)
                try:
                    ac = GRAMActorCritic(num_obs, num_critic_obs, self.env.num_actions, num_context, **copy.deepcopy(_pc)).to(self.device)
                finally:
                    for k, v in _keep.items():
                        if v is None: os.environ.pop(k, None)
                        else: os.environ[k] = v
                d = torch.load(path, map_location=self.device)
                res = ac.load_state_dict(d["model_state_dict"], strict=False)
                bad = [k for k in list(res.missing_keys) + list(res.unexpected_keys) if k.startswith(("actor.", "log_std", "context_encoder"))]
                assert not bad, ("teacher checkpoint does not fit a shared-leg actor", bad[:5])
                ac.eval()
                for p_ in ac.parameters():
                    p_.requires_grad_(False)
                tn = EmpiricalNormalization(shape=[num_obs], until=None).to(self.device)
                tn.load_state_dict(d["obs_norm_state_dict"]); tn.eval()
                ac.actor._norm[0] = tn
                print(f"[TEACH]   teacher {path} (iter {d.get('iter')}): missing {len(res.missing_keys)} unexpected {len(res.unexpected_keys)} keys "
                      f"(none in actor / log_std / context_encoder)", flush=True)
                return ac, tn
            self.alg.teach = TeachLoss(_ents, self.obs_normalizer, self.device, float(os.environ.get("GRAM_TEACH_BETA", "1.0")), _mk)
            _ss = os.environ.get("GRAM_TEACH_SETS", "")
            if os.environ.get("GRAM_TEACH_HEALTHY", "0") == "1":   # 12-10 S7.40 (default off): no specialist teacher, healthy-only anchor
                assert not self.alg.teach.names and os.environ.get("GRAM_TEACH_ANCHOR", ""), "GRAM_TEACH_HEALTHY needs an empty teachers.txt and GRAM_TEACH_ANCHOR"
                self.alg.teach.healthy = True
                print("[TEACH-HEALTHY] GRAM_TEACH_HEALTHY=1: no specialist teacher; anchor term only on samples whose context shows no dead "
                      "actuator; anchor beta decays with GRAM_TEACH_DECAY_ITS", flush=True)
            else:
                assert sorted(_ss.split(";")) == sorted(self.alg.teach.names), ("GRAM_TEACH_SETS must list the teacher sets", _ss, self.alg.teach.names)
            print(f"[TEACH] GRAM_TEACH={os.environ['GRAM_TEACH']}: sets {self.alg.teach.names} (+ left-right mirrors), "
                  f"beta {self.alg.teach.beta}; loss += beta * mean ||mu_student - mu_teacher||^2 on samples whose context dead set "
                  f"is a teacher set or its mirror", flush=True)
            if os.environ.get("GRAM_TEACH_ANCHOR", ""):   # 12-10 S7.29 (e), default off
                _aac, _atn = _mk(os.environ["GRAM_TEACH_ANCHOR"])
                self.alg.teach.set_anchor(_aac, _atn, float(os.environ.get("GRAM_TEACH_ANCHOR_BETA", "1.0")))
                print(f"[TEACH-ANCHOR] GRAM_TEACH_ANCHOR={os.environ['GRAM_TEACH_ANCHOR']}: loss += anchor beta {self.alg.teach.abeta} * "
                      f"mean ||mu_student - mu_anchor||^2 over every sample NOT guided by a teacher (anchor frozen, own obs statistics)", flush=True)
            elif os.environ.get("GRAM_TEACH_ANCHOR_BETA", ""):
                raise RuntimeError("GRAM_TEACH_ANCHOR_BETA requires GRAM_TEACH_ANCHOR")
            if int(os.environ.get("GRAM_TEACH_DECAY_ITS", "0")) > 0:   # 12-10 S7.29 (f), default off
                self.alg.teach.decay_its = int(os.environ["GRAM_TEACH_DECAY_ITS"])
                print(f"[TEACH-DECAY] GRAM_TEACH_DECAY_ITS={self.alg.teach.decay_its}: beta = {self.alg.teach.beta0} * "
                      f"max(0, 1 - k / {self.alg.teach.decay_its}), k = iterations since the start of this run", flush=True)
        elif os.environ.get("GRAM_TEACH_ANCHOR", "") or int(os.environ.get("GRAM_TEACH_DECAY_ITS", "0")) > 0:
            raise RuntimeError("GRAM_TEACH_ANCHOR / GRAM_TEACH_DECAY_ITS require GRAM_TEACH")
        self._dist = None   # 12-10 S7.33 C1 (Parkour two-stage), default off
        if int(os.environ.get("GRAM_DISTILL_ITS", "0")) > 0:
            assert getattr(self.alg, "teach", None) is not None and self.alg.teach.anchor is not None, "GRAM_DISTILL_ITS needs GRAM_TEACH + GRAM_TEACH_ANCHOR"
            assert int(os.environ.get("GRAM_TEACH_DECAY_ITS", "0")) == 0
            _sd = None
            if os.environ.get("GRAM_DISTILL_STD_FROM", ""):
                _sd = torch.load(os.environ["GRAM_DISTILL_STD_FROM"], map_location=self.device)["model_state_dict"]["log_std"].clone()
                assert _sd.shape == self.alg.actor_critic.log_std.shape, (_sd.shape, self.alg.actor_critic.log_std.shape)
            ac_ = self.alg.actor_critic
            self.alg._dfrozen = list(ac_.actor.parameters()) + [ac_.log_std] + list(ac_.context_encoder.parameters())
            self._dist = dict(n=int(os.environ["GRAM_DISTILL_ITS"]), w=int(os.environ.get("GRAM_DISTILL_WARM_ITS", "0")), std=_sd)
            # 12-11 S7.47 C1c (default off): convergence-based end of distillation, conservative RL stage, fixed RL length
            self._dist.update(cap=self._dist["n"], conv=float(os.environ.get("GRAM_DISTILL_CONV", "0")), nmin=int(os.environ.get("GRAM_DISTILL_MIN", "0")),
                              win=int(os.environ.get("GRAM_DISTILL_CONV_WIN", "100")), rl=int(os.environ.get("GRAM_DISTILL_RL_ITS", "0")),
                              rl_lr=os.environ.get("GRAM_DISTILL_RL_LR", ""), rl_clip=os.environ.get("GRAM_DISTILL_RL_CLIP", ""), dl=[])
            if self._dist["conv"] > 0 or self._dist["rl"] > 0 or self._dist["rl_lr"] or self._dist["rl_clip"]:
                print(f"[DISTILL-C1C] cap {self._dist['cap']}, end rule: specialist-guided loss drop < {self._dist['conv']} per {self._dist['win']} it "
                      f"checked at k >= {self._dist['nmin']}; RL stage: lr {self._dist['rl_lr'] or 'unchanged'} fixed, clip {self._dist['rl_clip'] or 'unchanged'}, "
                      f"entropy unchanged, {self._dist['rl']} RL iterations then stop (0 = no stop)", flush=True)
            print(f"[DISTILL] GRAM_DISTILL_ITS={self._dist['n']} GRAM_DISTILL_WARM_ITS={self._dist['w']}: iterations k < N distillation only "
                  f"(MSE to expert mean on all samples: specialists on their sets + mirrors, anchor elsewhere; no RL loss, fixed lr), "
                  f"N <= k < N+W critic warm-up (value loss only, actor / log std / context encoder frozen, actor obs normaliser frozen), "
                  f"then plain PPO without teacher; log std from GRAM_DISTILL_STD_FROM = "
                  f"{None if _sd is None else [round(float(x), 4) for x in _sd.exp()]} (std); frozen params {sum(p_.numel() for p_ in self.alg._dfrozen)}", flush=True)
        elif os.environ.get("GRAM_DISTILL_WARM_ITS", "") or os.environ.get("GRAM_DISTILL_STD_FROM", ""):
            raise RuntimeError("GRAM_DISTILL_WARM_ITS / GRAM_DISTILL_STD_FROM require GRAM_DISTILL_ITS")
        elif any(os.environ.get(k_, "") for k_ in ("GRAM_DISTILL_CONV", "GRAM_DISTILL_MIN", "GRAM_DISTILL_RL_ITS", "GRAM_DISTILL_RL_LR", "GRAM_DISTILL_RL_CLIP")):
            raise RuntimeError("GRAM_DISTILL_CONV / MIN / RL_ITS / RL_LR / RL_CLIP require GRAM_DISTILL_ITS")
        if float(os.environ.get("GRAM_MIRROR_LOSS", "0")) > 0:   # 12-09 S7.24: mirror loss only (no augmentation)
            from source.algs.gram.gram_ppo import SymLR
            assert (os.environ.get("GRAM_SYM_AUG", "0") != "1" or os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1") and not getattr(self.alg.actor_critic, "legshare", False)   # 12-11 S7.47 X1e
            if os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1":
                print("[SYM-MLOSS] GRAM_SYM_AUG_MLOSS=1: augmentation + mirror loss together (rsl-rl Symmetry both on); mirror loss on the original half", flush=True)
            assert num_obs == 53 and num_context == 30 and self.env.num_actions == 16, (num_obs, num_context)
            assert self.policy_cfg.get("act_from_context", True) and not self.cfg["train_and_finetune"], "S7.24 only wired for contextual_rl"
            self.alg.mloss = SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device)
            self.alg.mloss.coeff = float(os.environ["GRAM_MIRROR_LOSS"])
            if os.environ.get("GRAM_MIRROR_LOSS_GROUP", "2") == "4":   # 12-09 S7.28 v2
                self.alg.mloss_extra = [SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device, frame="S"),
                                        SymLR(self.obs_normalizer, self.critic_obs_normalizer, self.device, frame="MS")]
                print("[MLOSS] GRAM_MIRROR_LOSS_GROUP=4: mirror loss = mean of the terms for M (left-right), S (front-rear leg swap, "
                      "legshare _maps) and M then S; same coefficient; no augmentation", flush=True)
            print(f"[MLOSS] GRAM_MIRROR_LOSS={self.alg.mloss.coeff}: loss += coeff * MSE(mean(M o, M c), M mean(o, c).detach()) "
                  f"per PPO minibatch (rsl_rl use_mirror_loss, no augmentation; maps from legshare M)", flush=True)
            if os.environ.get("GRAM_MIRROR_LOSS_NODETACH", "0") == "1":   # 12-10 S7.33 C2
                self.alg.mloss.nodetach = True
                print("[MLOSS] GRAM_MIRROR_LOSS_NODETACH=1: target M mean(o, c) NOT detached (gradient through both sides, as Yu et al.'s code)", flush=True)
        elif os.environ.get("GRAM_MIRROR_LOSS_NODETACH", "0") == "1":
            raise RuntimeError("GRAM_MIRROR_LOSS_NODETACH requires GRAM_MIRROR_LOSS")
        if os.environ.get("GRAM_SYM_AUG_MLOSS", "0") == "1" and not (os.environ.get("GRAM_SYM_AUG", "0") == "1" and float(os.environ.get("GRAM_MIRROR_LOSS", "0")) > 0):
            raise RuntimeError("GRAM_SYM_AUG_MLOSS requires GRAM_SYM_AUG=1 and GRAM_MIRROR_LOSS > 0")   # 12-11 S7.47 X1e

        if os.environ.get("GRAM_GSL", "") or os.environ.get("GRAM_GSL_COLLECT", ""):   # 12-10 S7.33 C3 GSL, default off
            assert (getattr(self.alg.actor_critic, "legshare", False) or getattr(self.alg.actor_critic, "mirror_avg", False)) and num_obs == 53 and num_context == 30 and self.env.num_actions == 16
            assert self.policy_cfg.get("act_from_context", True) and not self.cfg["train_and_finetune"] and self.empirical_normalization
            assert not os.environ.get("GRAM_TEACH", "") and os.environ.get("GRAM_SYM_AUG", "0") != "1" and float(os.environ.get("GRAM_MIRROR_LOSS", "0")) == 0
            assert int(os.environ.get("GRAM_DISTILL_ITS", "0")) == 0 and not (os.environ.get("GRAM_GSL", "") and os.environ.get("GRAM_GSL_COLLECT", ""))
        if os.environ.get("GRAM_GSL", ""):
            from source.algs.gram.gram_ppo import GSLDemo
            _ms = os.environ.get("GRAM_GSL_MINSTD", "")
            self.alg.gsl = GSLDemo(os.environ["GRAM_GSL"], self.obs_normalizer, self.device, float(os.environ.get("GRAM_GSL_COEF", "0.5")),
                                   int(os.environ.get("GRAM_GSL_BS", "64")), int(os.environ.get("GRAM_GSL_FREQ", "4")),
                                   float(_ms) if _ms else None, self.obs_history_length)
            print(f"[GSL] GRAM_GSL={os.environ['GRAM_GSL']}: {self.alg.gsl.n} demo samples ({self.alg.gsl.info.get('sources', '')}); "
                  f"loss -= {self.alg.gsl.coef} * max_adv * mean exp(log pi(a_demo|s_demo)) on one demo minibatch of {self.alg.gsl.bs} "
                  f"every {self.alg.gsl.freq} PPO minibatches (i % freq == 0); std floor {self.alg.gsl.minstd}", flush=True)
        elif os.environ.get("GRAM_GSL_MINSTD", "") or os.environ.get("GRAM_GSL_COEF", "") or os.environ.get("GRAM_GSL_BS", "") or os.environ.get("GRAM_GSL_FREQ", ""):
            raise RuntimeError("GRAM_GSL_MINSTD / COEF / BS / FREQ require GRAM_GSL")
        if not os.environ.get("GRAM_GSL_COLLECT", "") and (os.environ.get("GRAM_GSL_COLLECT_STEPS", "") or os.environ.get("GRAM_GSL_EXCLUDE", "")):
            raise RuntimeError("GRAM_GSL_COLLECT_STEPS / GRAM_GSL_EXCLUDE require GRAM_GSL_COLLECT")

        # settings
        self.robust_mask_update_every = self.cfg["robust_mask_update_every"]
        self.robust_mask_reset_update = self.cfg["robust_mask_reset_update"]

        self.collect_data_from_context = self.cfg["collect_data_from_context"]
        self.collect_data_deterministic = self.cfg["collect_data_deterministic"]
        self.collect_data_mix = self.cfg["collect_data_mix"]
        self.uncertainty_metric_full_only = self.cfg["uncertainty_metric_full_only"]
        self.uncertainty_metric_adapt_only = self.cfg["uncertainty_metric_adapt_only"]

        self.robust_train_only = self.cfg["robust_train_only"]
        self.adapt_train_only = self.cfg["adapt_train_only"]

        self.finetune_iterations = self.cfg["finetune_iterations"]
        self.finetune_fresh_start = self.cfg["finetune_fresh_start"]
        self.finetune_w_adversary = self.cfg["finetune_w_adversary"]

        self.print_stats = self.cfg["print_stats"]
        self.save_eval_detailed = self.cfg["save_eval_detailed"]

        # init storage and model
        self.alg.init_storage(
            self.env.num_envs,
            self.num_steps_per_env,
            self.obs_history_length,
            [num_obs],
            [num_critic_obs],
            [self.env.num_actions],
            [num_adversary_actions],
        )

        # load extras into alg
        adversary_policy = GRAMAdversary(num_obs, num_adversary_actions, **self.policy_cfg).to(self.device)
        self.alg.init_extras(
            context,
            adversary_policy,
            env,
            self.cfg["train_and_finetune"],
            self.cfg["num_learning_epochs_finetune"],
            self.cfg["history_loss_actions"],
            self.cfg["history_loss_robust_as_zeros"],
            self.cfg["history_loss_adapt_only"],
            self.cfg["history_loss_epinet_separate"],
            self.cfg["history_lr"],
            self.cfg["adversary_update_every"],
        )

        # Log
        self.log_dir = log_dir
        self.writer = None
        self.tot_timesteps = 0
        self.tot_time = 0
        self.current_learning_iteration = 0
        self.git_status_repos = list()

        # Actor critic config for saving
        self.actor_critic_cfg = copy.deepcopy(self.policy_cfg)
        self.actor_critic_cfg["num_actor_obs"] = num_obs
        self.actor_critic_cfg["num_critic_obs"] = num_critic_obs
        self.actor_critic_cfg["num_actions"] = self.env.num_actions
        self.actor_critic_cfg["num_context"] = num_context

        # Hardware config for saving
        self.hardware_cfg = dict()
        self.hardware_cfg["joint_pos_clamp"] = self.cfg["joint_pos_clamp"]
        self.hardware_cfg["hip_scale_mult"] = self.cfg["hip_scale_mult"]

    def load(self, path, load_optimizer=True):
        loaded_dict = torch.load(path)

        if self.finetune_fresh_start:
            pop_keys = []
            for key in loaded_dict["model_state_dict"].keys():
                if key.startswith("history_encoder") or key.startswith("history_epinet"):
                    pop_keys.append(key)

            for key in pop_keys:
                loaded_dict["model_state_dict"].pop(key)

        self.alg.actor_critic.load_state_dict(loaded_dict["model_state_dict"], strict=False)
        self.alg.actor_critic.set_uncertainty_params()

        if self.empirical_normalization:
            self.obs_normalizer.load_state_dict(loaded_dict["obs_norm_state_dict"])
            self.critic_obs_normalizer.load_state_dict(loaded_dict["critic_obs_norm_state_dict"])
            self.obs_normalizer.eval()
            self.critic_obs_normalizer.eval()
            if os.environ.get("GRAM_NORM_RESUME_COUNT", "0") == "1":   # 12-10 §7.29 fix, default off: the checkpoint has no count,
                # so a resumed run re-estimated the statistics from its first rollout; continue as if never interrupted instead
                _c = int(loaded_dict["iter"]) * int(self.num_steps_per_env) * int(self.env.num_envs)
                self.obs_normalizer.count = _c; self.critic_obs_normalizer.count = _c
                print(f"[NORM-RESUME] GRAM_NORM_RESUME_COUNT=1: obs / critic-obs normaliser count set to {_c} "
                      f"(= iter {loaded_dict['iter']} x {self.num_steps_per_env} steps x {self.env.num_envs} envs)", flush=True)
        if load_optimizer:
            self.alg.optimizer.load_state_dict(loaded_dict["optimizer_state_dict"])
        if os.environ.get("GRAM_RESUME_LR", "0") == "1":   # 12-14 §7.75 (default off): resume the adaptive lr from the checkpoint
            assert load_optimizer and not os.environ.get("GRAM_LR_FIXED"), "GRAM_RESUME_LR needs the optimizer state and no GRAM_LR_FIXED"
            _lrs = sorted(set(float(_g["lr"]) for _g in self.alg.optimizer.param_groups))
            assert len(_lrs) == 1, f"GRAM_RESUME_LR: param groups with different lr {_lrs}"
            _lr0 = self.alg.learning_rate; self.alg.learning_rate = _lrs[0]
            print(f"[RESUMELR] GRAM_RESUME_LR=1: adaptive-lr variable set to the checkpoint optimizer's param_group lr {_lrs[0]:.6g} "
                  f"(was the config initial value {_lr0}); schedule {self.alg.schedule}; iter {loaded_dict['iter']}", flush=True)
        self.current_learning_iteration = loaded_dict["iter"]
        return loaded_dict["infos"]

    def save(self, path, infos=None):
        saved_dict = {
            "model_state_dict": self.alg.actor_critic.state_dict(),
            "optimizer_state_dict": self.alg.optimizer.state_dict(),
            "iter": self.current_learning_iteration,
            "infos": infos,
            "alg_name": self.cfg["alg_name"],
            "hardware_cfg": self.hardware_cfg,
            "actor_critic_cfg": self.actor_critic_cfg,
            "empirical_normalization": self.empirical_normalization,
        }
        if self.empirical_normalization:
            saved_dict["obs_norm_state_dict"] = self.obs_normalizer.state_dict()
            saved_dict["critic_obs_norm_state_dict"] = self.critic_obs_normalizer.state_dict()

        torch.save(saved_dict, path)

        # Upload model to external logging service
        if self.logger_type in ["neptune", "wandb"]:
            self.writer.save_model(path, self.current_learning_iteration)

    def train_mode(self):
        self.alg.actor_critic.train()
        if self.empirical_normalization:
            self.obs_normalizer.train()
            self.critic_obs_normalizer.train()

    def eval_mode(self):
        self.alg.actor_critic.eval()
        if self.empirical_normalization:
            self.obs_normalizer.eval()
            self.critic_obs_normalizer.eval()

    def _update_observation_history(self, obs_history, obs, reset_env_ids):
        if len(reset_env_ids) > 0:
            obs_history[reset_env_ids] = 0.0

        return torch.cat((obs_history[:, 1:], obs.unsqueeze(dim=1)), dim=1)

    def _update_robust_masks(self, robust_masks):
        robust_masks += 1.0
        robust_masks %= 2

        if self.robust_train_only:
            robust_masks[:] = 1.0
        elif self.adapt_train_only:
            robust_masks[:] = 0.0

        return robust_masks

    def _update_robust_masks_on_reset(self, robust_masks, reset_env_ids):
        if len(reset_env_ids) > 0:
            robust_masks[reset_env_ids] += 1.0
            robust_masks %= 2

        if self.robust_train_only:
            robust_masks[:] = 1.0
        elif self.adapt_train_only:
            robust_masks[:] = 0.0

        return robust_masks

    def _gram_save_now(self, it):   # 12-14: original condition, or an extra GRAM_SAVE_AT iteration (empty set when off)
        return it % self.save_interval == 0 or it in getattr(self, "_gram_save_at", ())

    def learn(self, num_learning_iterations: int, init_at_random_ep_len: bool = False):
        # initialize writer
        if self.log_dir is not None and self.writer is None:
            # Launch either Tensorboard or Neptune & Tensorboard summary writer(s), default: Tensorboard.
            self.logger_type = self.cfg.get("logger", "tensorboard")
            self.logger_type = self.logger_type.lower()

            if self.logger_type == "neptune":
                from rsl_rl.utils.neptune_utils import NeptuneSummaryWriter

                self.writer = NeptuneSummaryWriter(log_dir=self.log_dir, flush_secs=10, cfg=self.cfg)
                self.writer.log_config(self.env.cfg, self.cfg, self.alg_cfg, self.policy_cfg)
            elif self.logger_type == "wandb":
                from rsl_rl.utils.wandb_utils import WandbSummaryWriter

                self.writer = WandbSummaryWriter(log_dir=self.log_dir, flush_secs=10, cfg=self.cfg)
                self.writer.log_config(self.env.cfg, self.cfg, self.alg_cfg, self.policy_cfg)
            elif self.logger_type == "tensorboard":
                self.writer = TensorboardSummaryWriter(log_dir=self.log_dir, flush_secs=10)
            else:
                raise AssertionError("logger type not found")

        if init_at_random_ep_len:
            self.env.episode_length_buf = torch.randint_like(
                self.env.episode_length_buf, high=int(self.env.max_episode_length)
            )
        obs, extras = self.env.get_observations()
        obs = self.obs_normalizer(obs)
        if "critic" in extras["observations"]:
            critic_obs = self.critic_obs_normalizer(extras["observations"]["critic"])
        else:
            critic_obs = obs
        obs, critic_obs = obs.to(self.device), critic_obs.to(self.device)

        obs_history = torch.zeros(
            (self.env.num_envs, self.obs_history_length, obs.shape[1]), dtype=torch.float32, device=self.device
        )
        reset_env_ids = torch.arange(self.env.num_envs, dtype=torch.int64, device=self.device)
        obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)
        obs_history = obs_history.to(self.device)

        robust_mask_update_counter = 0
        robust_masks = torch.zeros((self.env.num_envs, 1), dtype=torch.float32, device=self.device)
        robust_masks[int(self.env.num_envs / 2) :] = 1

        # ----------------------------------------------------------------------
        self.train_mode()  # switch to train mode (for dropout for example)

        ep_infos = []
        rewbuffer = deque(maxlen=100)
        lenbuffer = deque(maxlen=100)
        cur_reward_sum = torch.zeros(self.env.num_envs, dtype=torch.float, device=self.device)
        cur_episode_length = torch.zeros(self.env.num_envs, dtype=torch.float, device=self.device)

        start_iter = self.current_learning_iteration
        tot_iter = start_iter + num_learning_iterations + self.finetune_iterations
        finetune_start_iter = tot_iter - self.finetune_iterations
        _xct = os.environ.get("GRAM_XC_TRAIN_CLF", "")
        if _xct:
            _ck = torch.load(_xct, map_location=self.device, weights_only=False)
            _xnet = torch.nn.Sequential(torch.nn.Linear(_ck["H"] * _ck["F"], 512), torch.nn.ELU(), torch.nn.Linear(512, 256), torch.nn.ELU(),
                                        torch.nn.Linear(256, 16)).to(self.device)
            _xnet.load_state_dict(_ck["net"]); _xnet.eval()
            _xmu, _xsd, _xH, _xF = _ck["mu"].to(self.device).float(), _ck["sd"].to(self.device).float(), int(_ck["H"]), int(_ck["F"])
            _nenv = self.env.num_envs
            _xbuf = torch.zeros((_nenv, _xH, _xF), device=self.device); _xeps = torch.zeros(_nenv, dtype=torch.long, device=self.device)
            _xlast = torch.zeros((_nenv, 16), device=self.device); _xobs = None; _xlog = 0
            print(f"[P6] policy context from classifier {_xct} (H {_xH}, F {_xF}), probabilities, warm-up {_xH} steps per episode", flush=True)
            _xct_c = os.environ.get("GRAM_XC_CRITIC_TRUE", "0") == "1"
            _xs = torch.zeros(4, device=self.device)   # fault-free env-steps, of which any p > 0.5, dead actuator-steps, of which p > 0.5
            if _xct_c:
                _nc = self.alg.storage.context.shape[-1]
                self.alg.storage.context = torch.zeros((*self.alg.storage.context.shape[:-1], 2 * _nc), device=self.alg.storage.context.device)
                print(f"[P6] critic gets the TRUE context; storage context {tuple(self.alg.storage.context.shape)}", flush=True)
        _gc = None   # 12-10 S7.33 C3 demo collection (no update), default off
        _gm = None   # 12-12 S7.55.3 (default off): gradient measurement, no update
        if os.environ.get("GRAM_TEACH_RHO", ""):   # 12-12 §7.58 V-rho (default off)
            assert getattr(self.alg, "teach", None) is not None, "GRAM_TEACH_RHO needs GRAM_TEACH"
            assert all(getattr(self.alg, a_, None) is None for a_ in ("sym", "mloss", "gsl", "dphase")), "GRAM_TEACH_RHO: only with plain teacher guidance"
            from source.algs.gram.vrho import VRho
            self.alg.vrho = VRho(self.alg, os.environ["GRAM_TEACH_RHO"])
        _m7 = None   # 12-10 S7.36 interference premises (evaluation only: no optimiser step, normalisers frozen), default off
        if os.environ.get("GRAM_M736", ""):
            from source.algs.gram.m736 import M736
            self.obs_normalizer.eval(); self.critic_obs_normalizer.eval()
            _m7 = M736(self, os.environ["GRAM_M736"])
        _ffo = getattr(self.env, "_ff", None)   # 12-10 S7.37 (default off): RJM stage curriculum / PLR level scores
        _rjm = _ffo if (_ffo is not None and getattr(_ffo, "rjm", False)) else None
        _plr = _ffo if (_ffo is not None and getattr(_ffo, "plr", None) is not None) else None
        _rjm_thr = float(os.environ.get("GRAM_RJM_THR", "16.47"))
        _rjf = os.environ.get("GRAM_RJF_CURR", "0") == "1"   # 12-11 S7.47 RJF: Kim et al. Algorithm 1, literally (default off)
        if _rjf:
            from source.algs.gram.rjf import rjf_level
            assert _rjm is not None and _rjm.rjm_stage == 0, "GRAM_RJF_CURR needs GRAM_FF_RJM=1 and stage 0"
            _rjf_th = [float(x) for x in os.environ["GRAM_RJF_TH"].split(",")]
            assert len(_rjf_th) == 3 and _rjf_th[0] < _rjf_th[1] < _rjf_th[2], _rjf_th
            print(f"[RJFC] Algorithm 1: every iteration R_avg = mean return of the last 100 finished episodes (no clearing); "
                  f"if R_avg > {_rjf_th[0]}: level 1 (+knee); if also > {_rjf_th[1]}: 2 (+hip pitch); if also > {_rjf_th[2]}: "
                  f"3 (+hip roll); else unchanged; level {_rjm.rjm_stage}", flush=True)
        _yu = None   # 12-10 S7.45 MMLc: Yu et al. 2018 assistance curriculum (default off)
        if os.environ.get("GRAM_YU_ASSIST", "0") == "1":
            from source.algs.gram.yu_assist import YuAssist
            _yu = YuAssist(self.env, self.device, self.num_steps_per_env); _yu.alg = self.alg
        if os.environ.get("GRAM_GRADMEAS", ""):   # 12-12 S7.55.3
            from source.algs.gram.grad_meas import GradMeas
            _gm = GradMeas(self, _ffo)
        _pan = None   # 12-10 S7.38 (default off): per-task advantage normalisation + critic LayerNorm
        if os.environ.get("GRAM_PAN", "0") == "1":
            from source.algs.gram.pan import PAN
            _pan = PAN(self, _ffo)
        if _plr is not None:
            _plv = torch.full((self.num_steps_per_env, self.env.num_envs), -1, dtype=torch.long, device=self.device)
            _pls = torch.zeros(self.env.num_envs, device=self.device); _pln = torch.zeros(self.env.num_envs, device=self.device)
        if _rjm is not None:
            print(f"[RJM] stage advances when R_avg (mean summed reward of the last 100 finished episodes) >= {_rjm_thr}; "
                  f"the buffer is emptied at each advance; stage now {_rjm.rjm_stage}", flush=True)
        if os.environ.get("GRAM_GSL_COLLECT", ""):
            from source.algs.gram.gram_ppo import GSLCollector
            _exs = [[int(a) for a in s_.split("+")] for s_ in os.environ.get("GRAM_GSL_EXCLUDE", "").split(";") if s_.strip()]
            self.obs_normalizer.eval(); self.critic_obs_normalizer.eval()
            _gc = GSLCollector(self.env.num_envs, self.env.unwrapped.max_episode_length, self.obs_normalizer, self.device,
                               int(os.environ["GRAM_GSL_COLLECT_STEPS"]), _exs)
            print(f"[GSL-COLLECT] GRAM_GSL_COLLECT={os.environ['GRAM_GSL_COLLECT']}: target {_gc.target} kept steps, {self.env.num_envs} envs, "
                  f"max episode length {self.env.unwrapped.max_episode_length}; keep = not first episode, time-out, raw gravity z <= {_gc.upz} at "
                  f"the last step, dead set not in {_exs}; obs normaliser frozen; stochastic actions; no update", flush=True)
        if os.environ.get("GRAM_NOISE_RESET", "0") == "1":   # 12-12 P1-10 (default off): one-time action-noise reset at fine-tune start
            from source.algs.gram.noise_reset import reset_noise
            _s0 = float(self.policy_cfg.get("init_noise_std", 1.0)); _fr = float(os.environ.get("GRAM_NOISE_RESET_FRAC", "1.0"))
            _b, _n, _st = reset_noise(self.alg.actor_critic, _s0, _fr, self.alg.optimizer, os.environ.get("GRAM_NOISE_RESET_ADAM", "keep") == "clear")
            print(f"[NOISE-RESET] GRAM_NOISE_RESET=1: std {[round(x, 4) for x in _b]} -> {[round(x, 4) for x in _n]} (init {_s0}, frac {_fr}); "
                  f"Adam state of the noise parameter {_st}", flush=True)
        _fd = None   # 12-12 D1 / branch B: actor-only deployable input and / or fault-flag delay (default off); critic: true context
        if int(os.environ.get("GRAM_FLAG_DELAY_MAX", "0")) > 0 or os.environ.get("GRAM_DEP_TRAIN", "0") == "1":
            from source.algs.gram.flag_delay import FlagDelay
            from source.algs.gram.d1_train import deploy_context, nominal_motor
            assert _ffo is not None and not _xct and os.environ.get("GRAM_HIDE_MOTOR_CONTEXT", "0") != "1", "D1 needs GRAM_FAULT_FAMILY=1"
            assert tuple(_ffo.base.shape) == (self.env.num_envs, 16), tuple(_ffo.base.shape)
            _fd_dep = os.environ.get("GRAM_DEP_TRAIN", "0") == "1"
            _fd = FlagDelay(self.env.num_envs, 16, int(os.environ.get("GRAM_FLAG_DELAY_MAX", "0")), self.device)
            _fd_w = _ffo.w
            _fd_nom = nominal_motor(_fd_w)
            _fd_nc = self.alg.storage.context.shape[-1]
            self.alg.storage.context = torch.zeros((*self.alg.storage.context.shape[:-1], 2 * _fd_nc), device=self.alg.storage.context.device)
            self.alg.context_true = self.env.get_context()   # the live true context: critic (act, returns, update)
            _fd_prev = None
            print(f"[D1] actor input: {'deployable (mass, friction, joint bias nominal; healthy motors nominal ' + format(_fd_nom, '.3f') + ', dead motors their dead value)' if _fd_dep else 'true context'}; "
                  f"flag delay d ~ U{{0..{_fd.dmax}}} policy steps independently per motor that changes (0 = none); critic reads the TRUE context; "
                  f"storage context {tuple(self.alg.storage.context.shape)}", flush=True)
        for it in range(start_iter, tot_iter):
            start = time.time()
            if self._dist is not None:   # 12-10 S7.33 C1 phase for this iteration (rollout + update)
                _k = it - start_iter; _D = self._dist; _ac = self.alg.actor_critic
                _ph = "distill" if _k < _D["n"] else ("warm" if _k < _D["n"] + _D["w"] else "rl")
                if _k in (0, _D["n"]) and _D["std"] is not None:
                    with torch.no_grad():
                        _ac.log_std.copy_(_D["std"])
                if _k in (_D["n"], _D["n"] + _D["w"]) and _k > 0:
                    self.alg.optimizer.state.clear()
                if _ph == "warm":
                    self.obs_normalizer.eval()
                elif self.empirical_normalization:
                    self.obs_normalizer.train()
                if _k == _D["n"] or _k == _D["n"] + _D["w"] or _k == 0:
                    with torch.no_grad():
                        _cs = [float(sum(p_.double().sum() for p_ in m_.parameters())) for m_ in (_ac.actor, _ac.context_encoder, _ac.critic)]
                    print(f"[DISTILL] it {it} (k {_k}): phase {_ph}; actor / context-encoder / critic parameter sums {_cs[0]:.6f} / {_cs[1]:.6f} / "
                          f"{_cs[2]:.6f}; std {[round(float(x), 4) for x in _ac.log_std.exp()]}; obs normaliser training {self.obs_normalizer.training}; "
                          f"lr {self.alg.learning_rate}", flush=True)
                self.alg.dphase = _ph
                if _k == _D["n"] + _D["w"] and (_D.get("rl_lr") or _D.get("rl_clip")):   # 12-11 S7.47 C1c
                    if _D["rl_lr"]:
                        self.alg.learning_rate = float(_D["rl_lr"]); self.alg.schedule = "fixed"
                        for _pg in self.alg.optimizer.param_groups:
                            _pg["lr"] = self.alg.learning_rate
                    if _D["rl_clip"]:
                        self.alg.clip_param = float(_D["rl_clip"])
                    print(f"[DISTILL-C1C] it {it} (k {_k}): RL stage starts: lr {self.alg.learning_rate} schedule {self.alg.schedule} "
                          f"optimizer lr {[g_['lr'] for g_ in self.alg.optimizer.param_groups]} clip {self.alg.clip_param} entropy coef {self.alg.entropy_coef}", flush=True)
            if _xct and (it - start_iter) % 100 == 0 and it > start_iter:
                print(f"[P6] it {it}: classifier on training rollouts (last 100 it): fault-free env-steps with any p>0.5 "
                      f"{(_xs[1] / _xs[0].clamp(min=1)).item():.3f}, recall of dead actuators {(_xs[3] / _xs[2].clamp(min=1)).item():.3f}", flush=True)
                _xs.zero_()
            # Rollout
            with torch.inference_mode():
                if it == finetune_start_iter:
                    title_string = "BEGIN FINETUNE PHASE"
                    log_string = f"""{'#' * 80}\n""" f"""{title_string.center(80, ' ')}\n\n""" f"""{'#' * 80}\n"""
                    print(log_string)

                    self.alg.actor_critic.act_from_context = False

                    # turn off adversary
                    if not self.finetune_w_adversary:
                        self.alg.adversary_policy.adversary_prob = 0.0
                        adversary_actions = self.alg.adversary_policy.act(obs).detach()
                        adversary_masks = self.alg.adversary_policy.generate_adversary_masks(obs).detach()
                        self.alg.adversary_update_sim(adversary_actions, torch.zeros_like(adversary_masks))

                    # switch normalizers to eval mode
                    if self.empirical_normalization:
                        self.obs_normalizer.eval()
                        self.critic_obs_normalizer.eval()

                    # save pre-finetune checkpoint
                    self.save(os.path.join(self.log_dir, f"model_{it}.pt"))

                if (robust_mask_update_counter % self.robust_mask_update_every == 0) and (
                    not self.robust_mask_reset_update
                ):
                    robust_masks = self._update_robust_masks(robust_masks)
                    robust_masks = robust_masks.to(self.device)
                robust_mask_update_counter += 1

                for i in range(self.num_steps_per_env):
                    if self.robust_mask_reset_update:
                        robust_masks = self._update_robust_masks_on_reset(robust_masks, reset_env_ids)
                        robust_masks = robust_masks.to(self.device)

                    if _xct:
                        _true = self.env.get_context().to(self.device)
                        if _xobs is None:
                            _p = torch.zeros((_nenv, 16), device=self.device)
                        else:
                            _xbuf = torch.cat([_xbuf[:, 1:], torch.cat([_xobs, _xlast], -1)[:, None]], 1)
                            _p = torch.sigmoid(_xnet(((_xbuf - _xmu) / _xsd).reshape(_nenv, -1)))
                            _p[_xeps < _xH] = 0.0
                        _cm = _true[:, -16:]
                        _hat = _true.clone(); _hat[:, -16:] = _p * (-5.0) + (1 - _p) * torch.where(_cm < -1.5, torch.zeros_like(_cm), _cm)
                        self.alg.context = _hat
                        if _xct_c:
                            self.alg.context_true = _true
                        _ok = _xeps >= _xH; _ff_env = _ok & ~(_cm < -1.5).any(-1); _dd = (_cm < -1.5) & _ok[:, None]
                        _xs += torch.stack([_ff_env.sum(), (_ff_env & (_p > 0.5).any(-1)).sum(), _dd.sum(), (_dd & (_p > 0.5)).sum()]).float()
                        if _xlog < 3 and it == start_iter and i in (0, 20, 23):
                            _xlog += 1
                            print(f"[P6] it {it} step {i}: |hat - true| motor mean {(_hat - _true)[:, -16:].abs().mean().item():.3f},"
                                  f" envs with a dead motor {int((_cm < -1.5).any(-1).sum())}, mean max p {_p.max(-1)[0].mean().item():.3f}", flush=True)
                    if _fd is not None:   # 12-12 D1 / branch B
                        if i == 0 and _fd_prev is not None:   # previous transition as stored: actor half, critic half
                            _sc = self.alg.storage.context[self.num_steps_per_env - 1]
                            _fd_chk = ((_sc[:, :_fd_nc] - _fd_prev[0]).abs().max().item(), (_sc[:, _fd_nc:] - _fd_prev[1]).abs().max().item(),
                                       int((_sc[:, :_fd_nc] != _sc[:, _fd_nc:]).sum()))
                        _true = self.env.get_context()
                        _pre = deploy_context(_fd_w, _true) if _fd_dep else _true.clone()
                        _h = torch.full_like(_true[:, -16:], _fd_nom) if _fd_dep else -1 + 2 * (_ffo.base - _ffo.ctx_lo) / _ffo.ctx_rng
                        if i == 0 and it > start_iter and ((it - start_iter) in (10,) or (it - start_iter) % 50 == 0 or it == tot_iter - 1):
                            _dd = _true[:, -16:] < -1.5
                            _hm = int(((_h - _pre[:, -16:]).abs() > 1e-5)[~_dd.any(-1)].sum())
                            _nm = (_pre[:, :-16] - _pre[:1, :-16]).abs().max().item()
                            print(_fd.line(f"it {it}") + f" | stored actor-half / critic-half max abs error vs what was fed {_fd_chk[0]:.1e} / "
                                  f"{_fd_chk[1]:.1e}, entries where they differ {_fd_chk[2]} | actor pre-delay: healthy-value mismatches in "
                                  f"fault-free envs {_hm}, dead-entry disagreement with the true context {int(((_pre[:, -16:] < -1.5) != _dd).sum())}, "
                                  f"non-motor entries spread over envs {_nm:.1e} (env 0: {[round(x, 3) for x in _pre[0, :3].tolist()]}...) | "
                                  f"true non-motor spread {(_true[:, :-16] - _true[:1, :-16]).abs().max().item():.3f}", flush=True)
                        _act = _pre
                        _act[:, -16:] = _fd.step(_pre[:, -16:], self.env.unwrapped.episode_length_buf == 0, _h)
                        self.alg.context = _act
                        self.alg.context_true = _true
                        if i == self.num_steps_per_env - 1:
                            _fd_prev = (_act.clone(), _true.clone())
                    if getattr(self.env, "dynamic_context", False):
                        # [wfam] context changes within an episode: store the context seen at this transition
                        if (_xct and _xct_c) or _fd is not None:
                            self.alg.storage.context[self.alg.storage.step].copy_(torch.cat([self.alg.context, self.alg.context_true], -1))
                        else:
                            self.alg.storage.context[self.alg.storage.step].copy_(self.alg.context)
                    if _pan is not None:   # 12-10 S7.38: task of this transition = its episode's fault draw
                        _pan.record(self.alg.storage)
                    if _gm is not None:   # 12-12 S7.55.3
                        _gm.record(self.alg.storage)
                    if _plr is not None:   # 12-10 S7.37: level of the episode this transition belongs to
                        _plv[i] = _plr.level
                    actions = self.alg.act(obs, critic_obs, obs_history, robust_masks)
                    if _gc is not None:
                        _gc.record(obs, self.alg.context, actions)
                    if _yu is not None:   # 12-10 S7.45 MMLc: virtual forces for this control step
                        _yu.apply()
                    obs, rewards, dones, infos = self.env.step(actions)
                    if _yu is not None:
                        _yu.after_step(rewards, dones)
                    if _gc is not None:
                        _gc.after_step(dones, infos["time_outs"])
                    if _xct:
                        _xobs = obs.to(self.device).float().clone(); _xlast = actions.to(self.device).float().clone(); _xeps += 1
                        _rid = self.env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
                        if len(_rid):
                            _xbuf[_rid] = 0.0; _xeps[_rid] = 0; _xlast[_rid] = 0.0
                    obs = self.obs_normalizer(obs)
                    if "critic" in infos["observations"]:
                        critic_obs = self.critic_obs_normalizer(infos["observations"]["critic"])
                    else:
                        critic_obs = obs

                    reset_env_ids = self.env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
                    obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)
                    obs_history = obs_history.to(self.device)

                    obs, critic_obs, rewards, dones = (
                        obs.to(self.device),
                        critic_obs.to(self.device),
                        rewards.to(self.device),
                        dones.to(self.device),
                    )
                    self.alg.process_env_step(rewards, dones, infos)
                    if _m7 is not None:   # 12-10 S7.36: env rewards (process_env_step cloned them) + this transition's context
                        _m7.step(rewards, dones, self.alg.storage.context[self.alg.storage.step - 1], it - start_iter)

                    if self.log_dir is not None:
                        if "episode" in infos:
                            ep_infos.append(infos["episode"])
                        elif "log" in infos:
                            ep_infos.append(infos["log"])
                        cur_reward_sum += rewards
                        cur_episode_length += 1
                        new_ids = (dones > 0).nonzero(as_tuple=False)
                        rewbuffer.extend(cur_reward_sum[new_ids][:, 0].cpu().numpy().tolist())
                        lenbuffer.extend(cur_episode_length[new_ids][:, 0].cpu().numpy().tolist())
                        cur_reward_sum[new_ids] = 0
                        cur_episode_length[new_ids] = 0

                stop = time.time()
                collection_time = stop - start

                # Learning step
                start = stop
                self.alg.compute_returns(critic_obs, obs_history, robust_masks)
                if _pan is not None and it % 100 == 0:   # 12-10 S7.38
                    _pan.report(it)
                if _plr is not None:   # 12-10 S7.37 PLR: mean |GAE| (raw, = |return target - V|) per finished episode -> level score
                    _plr.plr_scores(_plv, (self.alg.storage.returns - self.alg.storage.values).abs().reshape(_plv.shape),
                                    self.alg.storage.dones.reshape(_plv.shape), _pls, _pln)
                    if it % 100 == 0:
                        _plr.plr_report(it)
                if _yu is not None:   # 12-10 S7.45 MMLc stage advance
                    _yu.end_iter(it)
                if _rjm is not None and _rjf:   # 12-11 S7.47 RJF
                    _ra = statistics.mean(rewbuffer) if len(rewbuffer) else float("nan")
                    _nl = rjf_level(_rjm.rjm_stage, _ra, _rjf_th)
                    if _nl != _rjm.rjm_stage:
                        print(f"[RJFC] it {it}: R_avg {_ra:.3f} -> level {_rjm.rjm_stage} => {_nl}", flush=True)
                        _rjm.rjm_stage = _nl
                    if it % 100 == 0:
                        print(f"[RJFC] it {it}: level {_rjm.rjm_stage}, R_avg {_ra:.3f}, allowed {_rjm.rjm_allowed()}", flush=True)
                elif _rjm is not None:   # 12-10 S7.37 RJM stage curriculum
                    _ra = statistics.mean(rewbuffer) if len(rewbuffer) >= 100 else float("nan")
                    if _rjm.rjm_stage < 3 and len(rewbuffer) >= 100 and _ra >= _rjm_thr:
                        _rjm.rjm_stage += 1; rewbuffer.clear()
                        print(f"[RJM] it {it}: R_avg {_ra:.3f} >= {_rjm_thr} -> stage {_rjm.rjm_stage} (allowed {_rjm.rjm_allowed()})", flush=True)
                    if it % 100 == 0:
                        print(f"[RJM] it {it}: stage {_rjm.rjm_stage}, R_avg {_ra:.3f} (threshold {_rjm_thr})", flush=True)

            if _m7 is not None:   # 12-10 S7.36: measure, never update
                _fin = _m7.after_iter(self, it - start_iter)
                self.alg.storage.clear()
                if _fin:
                    print("[M736] done", flush=True)
                    return
                continue
            if _gm is not None:   # 12-12 S7.55.3: warm-up rollouts without update, then one measured batch, then return (no save)
                if _gm.step(self, it - start_iter):
                    return
                continue
            if _gc is not None:   # 12-10 S7.33 C3: collection only
                self.alg.storage.clear()
                if (it - start_iter) % 10 == 0 or _gc.done():
                    print(f"[GSL-COLLECT] it {it}: kept steps {_gc.kept_steps} / {_gc.target}; episodes {_gc.cnt}", flush=True)
                if _gc.done():
                    _gc.save(os.environ["GRAM_GSL_COLLECT"], dict(iterations=it - start_iter + 1, num_envs=self.env.num_envs,
                             env={k: v for k, v in os.environ.items() if k.startswith("GRAM_")}))
                    print(f"[GSL-COLLECT] saved {os.environ['GRAM_GSL_COLLECT']}", flush=True)
                    return
                continue
            if it >= finetune_start_iter:
                loss_stats, update_stats = self.alg.finetune()
            else:
                if getattr(self.alg, "teach", None) is not None:   # 12-10 S7.29 (f): no-op unless GRAM_TEACH_DECAY_ITS > 0
                    self.alg.teach.set_iter(it - start_iter)
                _c1c = self._dist is not None and self._dist.get("conv", 0) > 0 and getattr(self.alg, "dphase", None) == "distill"
                if _c1c:   # 12-11 S7.47 C1c
                    _t1 = self.alg.teach; _s1 = (_t1.dacc[1], _t1.dn)
                if self._lrr is not None:   # 12-12 S7.59
                    assert it in self._lrr, f"GRAM_LR_REPLAY has no lr for iteration {it}"
                    self.alg.learning_rate = self._lrr[it]
                    for _pg in self.alg.optimizer.param_groups:
                        _pg["lr"] = self.alg.learning_rate
                    if (it - start_iter) < 3 or (it - start_iter) % 100 == 0:
                        print(f"[LRR] it {it}: lr {self.alg.learning_rate}", flush=True)
                loss_stats, update_stats = self.alg.update()
                if getattr(self.alg, "vrho", None) is not None:   # 12-12 §7.58
                    self.alg.vrho.report(it, self.alg)
                if _c1c:
                    from source.algs.gram.c1c_sched import conv_decide as _cdec
                    if _t1.dn > _s1[1]:
                        self._dist["dl"].append((_t1.dacc[1] - _s1[0]) / (_t1.dn - _s1[1]))
                    _kk = it - start_iter + 1
                    _dec = _cdec(self._dist["dl"], _kk, self._dist["nmin"], self._dist["cap"], self._dist["conv"], self._dist["win"])
                    if _dec is not None:
                        print(f"[DISTILL-CONV] it {it} (k {_kk - 1}): specialist-guided distillation loss mean of the last {self._dist['win']} it {_dec['cur']:.4f}, "
                              f"previous {self._dist['win']} it {_dec['prev']:.4f}, drop {100 * _dec['drop']:.2f} % -> {'END distillation' if _dec['end'] else 'continue'} "
                              f"({_dec['why']}; rule: end if drop < {100 * self._dist['conv']:.1f} % at k >= {self._dist['nmin']}, cap {self._dist['cap']})", flush=True)
                        if _dec["end"]:
                            self._dist["n"] = _kk
                if getattr(self.alg, "sym", None) is not None and it % 100 == 0 and self.alg.sym.loss_n:
                    print(f"[SYM] it {it}: mirror loss |mu(mirror obs) - mirror(mu(obs))|^2 mean {self.alg.sym.loss_acc / self.alg.sym.loss_n:.4f}", flush=True)
                    self.alg.sym.loss_acc = 0.0; self.alg.sym.loss_n = 0
                if getattr(self.alg, "gsl", None) is not None and it % 100 == 0:   # 12-10 S7.33 C3
                    self.alg.gsl.report(it)
                _TL = getattr(self.alg, "teach", None)
                if _TL is not None and it % 100 == 0:   # 12-09 S7.27
                    c_ = _TL.cnt / max(_TL.nsamp, 1)
                    print(f"[TEACH] it {it}: teacher loss (unweighted, minibatches with guided samples) mean {_TL.loss_acc / max(_TL.loss_n, 1):.4f} "
                          f"x beta {_TL.beta} | PPO surrogate mean {_TL.sur_acc / max(_TL.sur_n, 1):.4f} over {_TL.sur_n} minibatches | "
                          f"guided fraction per set (direct / mirror): "
                          + " ".join(f"{n} {float(a):.4f}/{float(b):.4f}" for n, (a, b) in zip(_TL.names, c_)), flush=True)
                    if getattr(_TL, "pert", False):   # 12-12 A3-d (default off)
                        _pa = _TL.pacc
                        print(f"[TEACH-PERT] it {it}: per-teacher imitation distance mean ||mu - teacher||^2 (direct / mirror, samples): "
                              + " ".join(f"{n} {float(_pa[i, 0, 0] / max(_pa[i, 0, 1], 1)):.4f}/{float(_pa[i, 1, 0] / max(_pa[i, 1, 1], 1)):.4f} "
                                         f"({int(_pa[i, 0, 1])}/{int(_pa[i, 1, 1])})" for i, n in enumerate(_TL.names)), flush=True)
                        _TL.pacc.zero_()
                    if _TL.anchor is not None or _TL.decay_its > 0:   # 12-10 S7.29 (e)/(f)
                        print(f"[TEACH-X] it {it}: beta now {_TL.beta:.4f} | anchor loss (unweighted, non-guided samples) mean "
                              f"{_TL.aacc / max(_TL.an, 1):.6f} x anchor beta {_TL.abeta} over {_TL.an} minibatches", flush=True)
                    if _TL.healthy:   # 12-10 S7.40
                        print(f"[TEACH-HEALTHY] it {it}: guided (healthy) fraction mean {_TL.hacc / max(_TL.hn, 1):.4f}, anchor beta now {_TL.abeta:.4f}", flush=True)
                        _TL.hacc = 0.0; _TL.hn = 0
                    _TL.aacc = 0.0; _TL.an = 0
                    _TL.loss_acc = 0.0; _TL.loss_n = 0; _TL.sur_acc = 0.0; _TL.sur_n = 0; _TL.cnt.zero_(); _TL.nsamp = 0
                _TL = getattr(self.alg, "teach", None)
                if self._dist is not None and _TL is not None and (it % 100 == 0 or (it - start_iter) in (self._dist["n"] - 1, self._dist["n"] + self._dist["w"] - 1)):
                    if _TL.dn:   # 12-10 S7.33 C1
                        print(f"[DISTILL] it {it}: phase {self.alg.dphase}; distillation loss mean {_TL.dacc[0] / _TL.dn:.4f} (specialist-guided samples "
                              f"{_TL.dacc[1] / _TL.dn:.4f}, anchor samples {_TL.dacc[2] / _TL.dn:.4f}; guided fraction {_TL.dsel / _TL.dn:.4f}) over {_TL.dn} minibatches", flush=True)
                    else:
                        print(f"[DISTILL] it {it}: phase {self.alg.dphase}; value loss {loss_stats.get('mean_value_loss', float('nan')) if isinstance(loss_stats, dict) else loss_stats}; "
                              f"lr {self.alg.learning_rate}; std {[round(float(x), 4) for x in self.alg.actor_critic.log_std.exp()]}", flush=True)
                    _TL.dacc = [0.0, 0.0, 0.0]; _TL.dsel = 0.0; _TL.dn = 0
                if getattr(self.alg, "mloss", None) is not None and it % 100 == 0 and self.alg.mloss.loss_n:   # 12-09 S7.24
                    print(f"[MLOSS] it {it}: mirror loss (unweighted MSE) mean {self.alg.mloss.loss_acc / self.alg.mloss.loss_n:.4f}", flush=True)
                    self.alg.mloss.loss_acc = 0.0; self.alg.mloss.loss_n = 0
                self.alg.adversary_policy.update_magnitude((it - start_iter + 1) / (finetune_start_iter - start_iter))
            stop = time.time()
            learn_time = stop - start
            self.current_learning_iteration = it
            if self.log_dir is not None:
                self.log(locals())
            if self._gram_save_now(it):
                self.save(os.path.join(self.log_dir, f"model_{it}.pt"))
            if self._dist is not None and self._dist.get("rl", 0) > 0:   # 12-11 S7.47 C1c
                from source.algs.gram.c1c_sched import c1c_marks as _cmk
                _k2 = it - start_iter; _mk2 = _cmk(self._dist["n"], self._dist["w"], self._dist["rl"])
                if _k2 in _mk2 and self.log_dir is not None:
                    self.save(os.path.join(self.log_dir, f"model_{it}.pt"))
                    with open(os.path.join(self.log_dir, "dist_marks.txt"), "a") as _fm:
                        _fm.write(f"{_mk2[_k2]} {it}\n")
                    print(f"[DISTILL-MARK] it {it} (k {_k2}): {_mk2[_k2]} -> model_{it}.pt (distillation its {self._dist['n']}, warm-up {self._dist['w']}, "
                          f"RL {self._dist['rl']}); lr {self.alg.learning_rate} clip {self.alg.clip_param}", flush=True)
                if _k2 == self._dist["n"] + self._dist["w"] + self._dist["rl"] - 1:
                    print(f"[DISTILL-C1C] it {it}: RL stage of {self._dist['rl']} iterations done -> stop training", flush=True)
                    ep_infos.clear()
                    break
            ep_infos.clear()
            if it == start_iter:
                # obtain all the diff files
                git_file_paths = store_code_state(self.log_dir, self.git_status_repos)
                # if possible store them to wandb
                if self.logger_type in ["wandb", "neptune"] and git_file_paths:
                    for path in git_file_paths:
                        self.writer.save_file(path)

        # Calculate and save validation metrics
        self.collect_validation_data()

        self.save(os.path.join(self.log_dir, f"model_{self.current_learning_iteration}.pt"))

    def log(self, locs: dict, width: int = 80, pad: int = 35):
        self.tot_timesteps += self.num_steps_per_env * self.env.num_envs
        self.tot_time += locs["collection_time"] + locs["learn_time"]
        iteration_time = locs["collection_time"] + locs["learn_time"]

        ep_string = ""
        if locs["ep_infos"]:
            for key in locs["ep_infos"][0]:
                infotensor = torch.tensor([], device=self.device)
                for ep_info in locs["ep_infos"]:
                    # handle scalar and zero dimensional tensor infos
                    if key not in ep_info:
                        continue
                    if not isinstance(ep_info[key], torch.Tensor):
                        ep_info[key] = torch.Tensor([ep_info[key]])
                    if len(ep_info[key].shape) == 0:
                        ep_info[key] = ep_info[key].unsqueeze(0)
                    infotensor = torch.cat((infotensor, ep_info[key].to(self.device)))
                value = torch.mean(infotensor)
                # log to logger and terminal
                if "/" in key:
                    self.writer.add_scalar(key, value, locs["it"])
                    ep_string += f"""{f'{key}:':>{pad}} {value:.4f}\n"""
                else:
                    self.writer.add_scalar("Episode/" + key, value, locs["it"])
                    ep_string += f"""{f'Mean episode {key}:':>{pad}} {value:.4f}\n"""
        mean_std = self.alg.actor_critic.get_std().mean()
        fps = int(self.num_steps_per_env * self.env.num_envs / (locs["collection_time"] + locs["learn_time"]))

        self.writer.add_scalar("Loss/value_function", locs["loss_stats"]["mean_value_loss"], locs["it"])
        self.writer.add_scalar("Loss/surrogate", locs["loss_stats"]["mean_surrogate_loss"], locs["it"])
        if "mean_history_loss" in locs["loss_stats"]:
            self.writer.add_scalar("Loss/history", locs["loss_stats"]["mean_history_loss"], locs["it"])
        self.writer.add_scalar("Loss/learning_rate", self.alg.learning_rate, locs["it"])

        for key, value in locs["update_stats"].items():
            self.writer.add_scalar("Update/%s" % key, value, locs["it"])

        self.writer.add_scalar("Policy/mean_noise_std", mean_std.item(), locs["it"])
        self.writer.add_scalar("Perf/total_fps", fps, locs["it"])
        self.writer.add_scalar("Perf/collection time", locs["collection_time"], locs["it"])
        self.writer.add_scalar("Perf/learning_time", locs["learn_time"], locs["it"])
        if len(locs["rewbuffer"]) > 0:
            self.writer.add_scalar("Train/mean_reward", statistics.mean(locs["rewbuffer"]), locs["it"])
            self.writer.add_scalar("Train/mean_episode_length", statistics.mean(locs["lenbuffer"]), locs["it"])
            if self.logger_type != "wandb":  # wandb does not support non-integer x-axis logging
                self.writer.add_scalar("Train/mean_reward/time", statistics.mean(locs["rewbuffer"]), self.tot_time)
                self.writer.add_scalar(
                    "Train/mean_episode_length/time", statistics.mean(locs["lenbuffer"]), self.tot_time
                )

        str = f" \033[1m Learning iteration {locs['it']}/{locs['tot_iter']} \033[0m "

        if len(locs["rewbuffer"]) > 0:
            log_string = (
                f"""{'#' * width}\n"""
                f"""{str.center(width, ' ')}\n\n"""
                f"""{'Computation:':>{pad}} {fps:.0f} steps/s (collection: {locs[
                            'collection_time']:.3f}s, learning {locs['learn_time']:.3f}s)\n"""
                f"""{'Value function loss:':>{pad}} {locs["loss_stats"]['mean_value_loss']:.4f}\n"""
                f"""{'Surrogate loss:':>{pad}} {locs["loss_stats"]['mean_surrogate_loss']:.4f}\n"""
                f"""{'History loss:':>{pad}} {locs["loss_stats"].get('mean_history_loss', 0.0):.4f}\n"""
                f"""{'Mean action noise std:':>{pad}} {mean_std.item():.2f}\n"""
                f"""{'Mean reward:':>{pad}} {statistics.mean(locs['rewbuffer']):.2f}\n"""
                f"""{'Mean episode length:':>{pad}} {statistics.mean(locs['lenbuffer']):.2f}\n"""
            )
        else:
            log_string = (
                f"""{'#' * width}\n"""
                f"""{str.center(width, ' ')}\n\n"""
                f"""{'Computation:':>{pad}} {fps:.0f} steps/s (collection: {locs[
                            'collection_time']:.3f}s, learning {locs['learn_time']:.3f}s)\n"""
                f"""{'Value function loss:':>{pad}} {locs["loss_stats"]['mean_value_loss']:.4f}\n"""
                f"""{'Surrogate loss:':>{pad}} {locs["loss_stats"]['mean_surrogate_loss']:.4f}\n"""
                f"""{'History loss:':>{pad}} {locs["loss_stats"].get('mean_history_loss', 0.0):.4f}\n"""
                f"""{'Mean action noise std:':>{pad}} {mean_std.item():.2f}\n"""
            )

        log_string += ep_string
        log_string += (
            f"""{'-' * width}\n"""
            f"""{'Total timesteps:':>{pad}} {self.tot_timesteps}\n"""
            f"""{'Iteration time:':>{pad}} {iteration_time:.2f}s\n"""
            f"""{'Total time:':>{pad}} {self.tot_time:.2f}s\n"""
            f"""{'ETA:':>{pad}} {self.tot_time / (locs['it'] + 1) * (
                               locs['num_learning_iterations'] - locs['it']):.1f}s\n"""
        )
        print(log_string)

    def calculate_and_save_validation_metrics(self):
        # initialize writer
        if self.log_dir is not None and self.writer is None:
            # Launch either Tensorboard or Neptune & Tensorboard summary writer(s), default: Tensorboard.
            self.logger_type = self.cfg.get("logger", "tensorboard")
            self.logger_type = self.logger_type.lower()

            if self.logger_type == "neptune":
                from rsl_rl.utils.neptune_utils import NeptuneSummaryWriter

                self.writer = NeptuneSummaryWriter(log_dir=self.log_dir, flush_secs=10, cfg=self.cfg)
                self.writer.log_config(self.env.cfg, self.cfg, self.alg_cfg, self.policy_cfg)
            elif self.logger_type == "wandb":
                from rsl_rl.utils.wandb_utils import WandbSummaryWriter

                self.writer = WandbSummaryWriter(log_dir=self.log_dir, flush_secs=10, cfg=self.cfg)
                self.writer.log_config(self.env.cfg, self.cfg, self.alg_cfg, self.policy_cfg)
            elif self.logger_type == "tensorboard":
                self.writer = TensorboardSummaryWriter(log_dir=self.log_dir, flush_secs=10)
            else:
                raise AssertionError("logger type not found")

        # Calculate and save validation metrics
        self.collect_validation_data()
        self.save(os.path.join(self.log_dir, f"model_{self.current_learning_iteration}.pt"))

    def collect_validation_data(self):
        title_string = "Collecting validation data"
        log_string = f"""{'#' * 80}\n""" f"""{title_string.center(80, ' ')}\n\n"""
        print(log_string)

        self.eval_mode()

        # turn off adversary
        obs, _ = self.env.get_observations()
        obs = self.obs_normalizer(obs)
        self.alg.adversary_policy.adversary_prob = 0.0
        adversary_actions = self.alg.adversary_policy.act(obs).detach()
        adversary_masks = self.alg.adversary_policy.generate_adversary_masks(obs).detach()
        self.alg.adversary_update_sim(adversary_actions, torch.zeros_like(adversary_masks))

        if self.collect_data_from_context:
            self.alg.actor_critic.act_from_context = True
        else:
            self.alg.actor_critic.act_from_context = False

        with torch.inference_mode():

            uncertainty_metrics = torch.zeros(
                (2, self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device
            )
            alive_mask = torch.zeros((2, self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)

            for robust_mask_value in [0, 1]:

                alive = torch.ones(self.env.num_envs, device=self.device)

                obs, extras = self.env.reset()
                obs = self.obs_normalizer(obs)
                if "critic" in extras["observations"]:
                    critic_obs = self.critic_obs_normalizer(extras["observations"]["critic"])
                else:
                    critic_obs = obs
                obs, critic_obs = obs.to(self.device), critic_obs.to(self.device)

                obs_history = torch.zeros(
                    (self.env.num_envs, self.obs_history_length, obs.shape[1]), dtype=torch.float32, device=self.device
                )
                reset_env_ids = torch.arange(self.env.num_envs, dtype=torch.int64, device=self.device)
                obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)
                obs_history = obs_history.to(self.device)

                if self.collect_data_mix:
                    robust_masks = torch.zeros((self.env.num_envs, 1), dtype=torch.float32, device=self.device)
                    robust_masks[int(self.env.num_envs / 2) :] = 1
                else:
                    robust_masks = (
                        torch.ones((self.env.num_envs, 1), dtype=torch.float32, device=self.device) * robust_mask_value
                    )
                robust_masks = robust_masks.to(self.device)

                # ---------------------------------------------------------------- #
                for t in range(self.env.unwrapped.max_episode_length):
                    if self.collect_data_mix and (t % self.num_steps_per_env == 0):
                        robust_masks = self._update_robust_masks(robust_masks)
                        robust_masks = robust_masks.to(self.device)

                    actions = self.alg.actor_critic.act_inference_from_mask(
                        obs, self.alg.context, obs_history, robust_masks, deterministic=self.collect_data_deterministic
                    )
                    obs, rewards, dones, infos = self.env.step(actions)
                    obs = self.obs_normalizer(obs)

                    if "critic" in infos["observations"]:
                        critic_obs = self.critic_obs_normalizer(infos["observations"]["critic"])
                    else:
                        critic_obs = obs

                    reset_env_ids = self.env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)
                    obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)
                    obs_history = obs_history.to(self.device)
                    # ----------------------------------------------------------
                    obs, critic_obs, rewards, dones = (
                        obs.to(self.device),
                        critic_obs.to(self.device),
                        rewards.to(self.device),
                        dones.to(self.device),
                    )

                    uncertainty_metric_step = self.alg.actor_critic.calculate_uncertainty_metric(obs_history)
                    uncertainty_metrics[robust_mask_value, :, t] = uncertainty_metric_step

                    alive *= 1 - dones
                    alive_mask[robust_mask_value, :, t] = alive

            alive_traj_mask = alive_mask.sum(dim=-1) == (self.env.unwrapped.max_episode_length - 1)

        # Calculate quantile values
        if self.uncertainty_metric_adapt_only:
            alive_mask = alive_mask[0]
            alive_mask_traj = alive_traj_mask[0]
            uncertainty_metrics = uncertainty_metrics[0]
        else:
            alive_mask = alive_mask.flatten(start_dim=0, end_dim=1)
            alive_mask_traj = alive_traj_mask.flatten(start_dim=0, end_dim=1)
            uncertainty_metrics = uncertainty_metrics.flatten(start_dim=0, end_dim=1)

        if self.uncertainty_metric_full_only:
            uncertainty_metrics = uncertainty_metrics[alive_mask_traj]
            alive_mask = alive_mask[alive_mask_traj]

        uncertainty_metrics = uncertainty_metrics[alive_mask == 1]
        validation_quantiles_value = uncertainty_metrics.quantile(q=self.alg.actor_critic.validation_quantiles_q)

        # Save quantile values
        self.alg.actor_critic.store_validation(validation_quantiles_value)

        if self.print_stats:
            print("# ------------------------------------------------------------- #")
            print("  Validation: Uncertainty Metric")
            print("# ------------------------------------------------------------- #")
            for idx in range(self.alg.actor_critic.validation_quantiles_q.shape[0]):
                q = self.alg.actor_critic.validation_quantiles_q[idx]
                v = validation_quantiles_value[idx]
                print("  Q %3.0f:  %8.4f" % (q * 100, v))
            print("# ------------------------------------------------------------- #")

    def evaluate(self, eval_inputs_dict, deterministic=False):
        self.eval_mode()  # switch to evaluation mode (dropout for example)

        # statistics
        alive = torch.ones(self.env.num_envs, device=self.device)
        total_rewards = torch.zeros(self.env.num_envs, device=self.device)
        total_steps = torch.zeros(self.env.num_envs, device=self.device)

        alive_mask = torch.zeros((self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)

        if self.alg.actor_critic.history_epinet:
            epinet_base_l2 = torch.zeros((self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)
            epinet_mean_l2 = torch.zeros((self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)
            epinet_std_l2 = torch.zeros((self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)
            alpha = torch.zeros((self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)

        # simulate environment
        obs, extras = self.env.reset()
        obs = self.obs_normalizer(obs)
        obs = obs.to(self.device)

        obs_history = torch.zeros(
            (self.env.num_envs, self.obs_history_length, obs.shape[1]), dtype=torch.float32, device=self.device
        )
        reset_env_ids = torch.arange(self.env.num_envs, dtype=torch.int64, device=self.device)
        obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)

        uncertainty_metric_step = self.alg.actor_critic.calculate_uncertainty_metric(obs_history)

        for t in range(self.env.unwrapped.max_episode_length):
            # run everything in inference mode
            with torch.inference_mode():
                alive_mask[:, t] = alive
                if self.alg.actor_critic.history_epinet:
                    epinet_base_l2_step, epinet_mean_l2_step, epinet_std_l2_step, alpha_step = (
                        self.alg.actor_critic.calculate_epinet_metrics(obs_history)
                    )
                    epinet_base_l2[:, t] = epinet_base_l2_step
                    epinet_mean_l2[:, t] = epinet_mean_l2_step
                    epinet_std_l2[:, t] = epinet_std_l2_step
                    alpha[:, t] = alpha_step

                # agent stepping
                actions = self.alg.actor_critic.act_inference(
                    obs, self.alg.context, obs_history, uncertainty_metric_step, deterministic=deterministic
                )
                # env stepping
                obs, rewards, dones, infos = self.env.step(actions)
                obs = self.obs_normalizer(obs)
                obs = obs.to(self.device)

                reset_env_ids = self.env.unwrapped.reset_buf.nonzero(as_tuple=False).squeeze(-1)

                obs_history = self._update_observation_history(obs_history, obs, reset_env_ids)

                uncertainty_metric_step = self.alg.actor_critic.calculate_uncertainty_metric(obs_history)

                # accumulate statistics
                total_rewards += rewards * alive
                total_steps += alive
                alive *= 1 - dones

        # organize evaluation information
        eval_log = {
            "params": eval_inputs_dict,
            "returns": total_rewards.numpy(force=True),
            "episode_length": total_steps.numpy(force=True),
        }

        if self.alg.actor_critic.history_epinet:
            alpha_ave = torch.sum(alpha * alive_mask, dim=-1) / torch.sum(alive_mask, dim=-1)
            eval_log["alpha"] = alpha_ave.numpy(force=True)

        if self.save_eval_detailed:
            eval_log["alive/alive_mask"] = alive_mask.numpy(force=True)
            if self.alg.actor_critic.history_epinet:
                epinet_base_l2[alive_mask == 0] = torch.nan
                epinet_mean_l2[alive_mask == 0] = torch.nan
                epinet_std_l2[alive_mask == 0] = torch.nan
                alpha[alive_mask == 0] = torch.nan

                eval_log["epinet/base_l2"] = epinet_base_l2.numpy(force=True)
                eval_log["epinet/mean_l2"] = epinet_mean_l2.numpy(force=True)
                eval_log["epinet/std_l2"] = epinet_std_l2.numpy(force=True)
                eval_log["epinet/alpha"] = alpha.numpy(force=True)

                alpha_shift, alpha_scale, alpha_max_threshold = self.alg.actor_critic.get_uncertainty_params()
                eval_log["epinet/alpha_shift"] = alpha_shift.numpy(force=True)
                eval_log["epinet/alpha_scale"] = alpha_scale.numpy(force=True)
                eval_log["epinet/alpha_max_threshold"] = alpha_max_threshold.numpy(force=True)

        if self.print_stats:
            print("*****************************************")
            print("Parameters:")
            print("-----------")
            for key, value in eval_inputs_dict.items():
                print("%s:  %s" % (key, value))
            print("*****************************************")
            print("Summary:")
            print("--------")
            print(
                "Total rewards: %.1f (%.1f) [%.1f, %.1f]"
                % (
                    torch.mean(total_rewards),
                    torch.std(total_rewards),
                    torch.amin(total_rewards),
                    torch.amax(total_rewards),
                )
            )
            print(
                "Total steps:   %.0f (%.0f) [%.0f, %.0f]"
                % (torch.mean(total_steps), torch.std(total_steps), torch.amin(total_steps), torch.amax(total_steps))
            )

            if self.alg.actor_critic.history_epinet:
                print("*****************************************")
                print("Alpha:")
                print("------")
                print("Mean: %8.4f" % alpha[alive_mask == 1].mean())
                print("Min:  %8.4f" % alpha[alive_mask == 1].amin())
                print("Q01:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.01))
                print("Q05:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.05))
                print("Q10:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.10))
                print("Q20:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.20))
                print("Q30:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.30))
                print("Q40:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.40))
                print("Q50:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.50))
                print("Q60:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.60))
                print("Q70:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.70))
                print("Q80:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.80))
                print("Q90:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.90))
                print("Q95:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.95))
                print("Q99:  %8.4f" % alpha[alive_mask == 1].quantile(q=0.99))
                print("Max:  %8.4f" % alpha[alive_mask == 1].amax())
                print("*****************************************")
                print("Uncertainty Metric:")
                print("-------------------")
                print("Mean: %8.4f" % epinet_std_l2[alive_mask == 1].mean())
                print("Min:  %8.4f" % epinet_std_l2[alive_mask == 1].amin())
                print("Q01:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.01))
                print("Q05:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.05))
                print("Q10:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.10))
                print("Q20:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.20))
                print("Q30:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.30))
                print("Q40:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.40))
                print("Q50:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.50))
                print("Q60:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.60))
                print("Q70:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.70))
                print("Q80:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.80))
                print("Q90:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.90))
                print("Q95:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.95))
                print("Q99:  %8.4f" % epinet_std_l2[alive_mask == 1].quantile(q=0.99))
                print("Max:  %8.4f" % epinet_std_l2[alive_mask == 1].amax())

        print("*****************************************")
        print("Evaluation complete.")
        print("*****************************************")

        return eval_log
