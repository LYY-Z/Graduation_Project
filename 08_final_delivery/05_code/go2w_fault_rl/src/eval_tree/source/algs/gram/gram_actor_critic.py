# Copyright (C) 2024-2025 Mitsubishi Electric Research Laboratories (MERL)
# Copyright (C) 2021 ETH Zurich, NVIDIA CORPORATION
#
# SPDX-License-Identifier: BSD-3-Clause

"""GRAM actor-critic."""


from __future__ import annotations

import itertools
import math

import os
import torch
import torch.nn as nn
from rsl_rl.modules.actor_critic import get_activation
from torch.distributions import Normal

from source.utils.torch_utils import weight_init


class GRAMActorCritic(nn.Module):

    def __init__(
        self,
        num_actor_obs,
        num_critic_obs,
        num_actions,
        num_context,
        num_latent,
        obs_history_length,
        actor_hidden_dims=[512, 256, 128],
        critic_hidden_dims=[512, 256, 128],
        context_hidden_dims=[64, 64],
        use_log_std=True,
        history_epinet=True,
        history_epinet_apply_bias=False,
        history_epinet_output_type="base",
        history_epinet_finetune_scale=True,
        history_epinet_finetune_shift=True,
        history_epinet_finetune_min_quantile=0.90,
        history_epinet_finetune_max_quantile=0.99,
        history_epinet_finetune_target=0.01,
        history_epinet_type="mlp_dot",
        history_epinet_input_type="concat",
        history_epinet_gain=1e-4,
        history_epinet_prior_gain=1.0,
        history_epinet_hidden_dims=[16, 16],
        history_epinet_dim=8,
        history_epinet_num_samples=8,
        history_epinet_coef=1.0,
        context_encoder_clamp=False,
        context_encoder_clamp_value=1.0,
        context_encoder_stochastic=False,
        context_encoder_noise_std=0.25,
        history_encoder_hidden_dims=[512, 256, 128],
        activation="elu",
        init_noise_std=1.0,
        init_nn_weights=True,
        actor_gain=1e-4,
        critic_gain=1e-4,
        context_gain=1e-4,
        history_gain=1e-4,
        no_context_critic=False,
        latent_detach_actor=False,
        latent_detach_critic=False,
        robust_as_zeros=True,
        act_from_context=True,
        act_inference_adapt=False,
        act_inference_robust=False,
        robust_use_latent_actor=False,
        robust_use_latent_critic=True,
        group_uncertainty=False,
        **kwargs,
    ):
        super().__init__()
        self.group_uncertainty = group_uncertainty
        activation = get_activation(activation)

        if num_context == 0:
            raise ValueError("Algorithm requires context definition.")

        self.no_context_critic = no_context_critic
        if self.no_context_critic:
            num_latent_critic = 0
        else:
            num_latent_critic = num_latent

        # -------------------------------------------------------------------- #
        # Adaptive components
        # -------------------------------------------------------------------- #

        # 12-21 A1 fair control, GRAM_ACT_RAW30=1 (default off): the plain actor reads [obs, raw 30-dim deployment context] (no
        # normalisation, same quantity as the shared-leg actor) instead of [obs, 8-dim encoder latent]. Needs GRAM_MIRROR_AVG=1.
        # The context encoder then only feeds the critic. Raw context = self._ma_ctx (set in calculate_latent for every path).
        self.act_raw30 = os.environ.get("GRAM_ACT_RAW30", "0") == "1"
        if self.act_raw30:
            assert (os.environ.get("GRAM_MIRROR_AVG", "0") == "1" and os.environ.get("GRAM_LEGSHARE", "0") != "1" and num_actor_obs == 53
                    and num_context == 30 and num_actions == 16 and (robust_as_zeros or not robust_use_latent_actor) and os.environ.get("GRAM_RJF_CTX", "0") != "1"), \
                "GRAM_ACT_RAW30 needs GRAM_MIRROR_AVG=1, plain actor, 53 obs, 30 ctx, 16 actions, no latent input of the robust actor, no RJF ctx"
            mlp_input_dim_a = num_actor_obs + num_context
            print(f"[RAW30] GRAM_ACT_RAW30=1: actor input = {num_actor_obs} obs + {num_context} raw context = {mlp_input_dim_a} (no latent)", flush=True)
        else:
            mlp_input_dim_a = num_actor_obs + num_latent
        mlp_input_dim_c = num_critic_obs + num_latent_critic

        # Adaptive policy
        actor_layers = []
        actor_layers.append(nn.Linear(mlp_input_dim_a, actor_hidden_dims[0]))
        actor_layers.append(activation)
        for layer_index in range(len(actor_hidden_dims)):
            if layer_index == len(actor_hidden_dims) - 1:
                actor_layers.append(nn.Linear(actor_hidden_dims[layer_index], num_actions))
            else:
                actor_layers.append(nn.Linear(actor_hidden_dims[layer_index], actor_hidden_dims[layer_index + 1]))
                actor_layers.append(activation)
        self.actor = nn.Sequential(*actor_layers)
        self.legshare = os.environ.get("GRAM_LEGSHARE", "0") == "1"
        if self.legshare:   # 12-08 S2: one MLP shared by the 4 legs (source/algs/gram/legshare.py)
            from source.algs.gram.legshare import LegShareActor
            assert num_actor_obs == 53 and num_context == 30 and num_actions == 16 and use_log_std, (num_actor_obs, num_context)
            self.actor = LegShareActor(actor_hidden_dims, activation)
            self._ls_ctx = None
        # 12-09 S7.23 GRAM_MIRROR_AVG=1 (default off): plain MLP actor made exactly left-right equivariant by averaging,
        # mean(o, c) = 1/2 [pi(o, enc(c)) + M pi(M o, enc(M c))] (M = legshare.py's frame M, an involution); std, critic unchanged.
        # Obs are mirrored in raw space (runner's normalizer statistics, set by the runner in _ma_norm[0]) and renormalized.
        self.mirror_avg = os.environ.get("GRAM_MIRROR_AVG", "0") == "1"
        if self.mirror_avg:
            from source.algs.gram.legshare import _maps
            assert not self.legshare and num_actor_obs == 53 and num_context == 30 and num_actions == 16, (num_actor_obs, num_context)
            op, os_, cp, cs = _maps()["M"]
            self.register_buffer("ma_op", torch.tensor(op), persistent=False)
            self.register_buffer("ma_os", torch.tensor(os_, dtype=torch.float32), persistent=False)
            self.register_buffer("ma_cp", torch.tensor(cp), persistent=False)
            self.register_buffer("ma_cs", torch.tensor(cs, dtype=torch.float32), persistent=False)
            self.register_buffer("ma_ap", torch.tensor([i - 21 for i in op[21:37]]), persistent=False)
            self.register_buffer("ma_as", torch.tensor(os_[21:37], dtype=torch.float32), persistent=False)
            self._ma_norm = [None]; self._ma_ctx = None; self._ma_fromctx = True; self._ma_warned = False
            print("[MAVG] GRAM_MIRROR_AVG=1: actor mean = 1/2 [pi(o, enc(c)) + M pi(M o, enc(M c))] (maps from legshare M); "
                  "std and critic unchanged", flush=True)

        # Adaptive value function
        critic_layers = []
        critic_layers.append(nn.Linear(mlp_input_dim_c, critic_hidden_dims[0]))
        critic_layers.append(activation)
        for layer_index in range(len(critic_hidden_dims)):
            if layer_index == len(critic_hidden_dims) - 1:
                critic_layers.append(nn.Linear(critic_hidden_dims[layer_index], 1))
            else:
                critic_layers.append(nn.Linear(critic_hidden_dims[layer_index], critic_hidden_dims[layer_index + 1]))
                critic_layers.append(activation)
        self.critic = nn.Sequential(*critic_layers)
        if os.environ.get("GRAM_PAN_OFFICIAL", "0") == "1":   # 12-11 S7.47 E4: TOPPO networks.py build_mlp with use_layer_norm
            _cl = []; _pd = mlp_input_dim_c
            for _h in critic_hidden_dims:
                _cl += [nn.Linear(_pd, _h, bias=False), nn.LayerNorm(_h), activation]   # same activation module object as the original critic
                _pd = _h
            _cl.append(nn.Linear(_pd, 1))
            self.critic = nn.Sequential(*_cl)
            print(f"[PANO] GRAM_PAN_OFFICIAL=1: critic = TOPPO build_mlp(use_layer_norm): {self.critic}", flush=True)

        print(f"Context Actor MLP: {self.actor}")
        print(f"Context Critic MLP: {self.critic}")

        # Action noise
        self.use_log_std = use_log_std
        # 12-21 A1 fair control, GRAM_SIGMA_TYPE=1 (default off): log_std has 4 parameters, one per joint type (hip, thigh, calf, wheel),
        # shared by the 4 legs (as the shared-leg actor's log_std, same init); expanded to 16 with type_idx = [T for T in range(4) for _ in range(4)].
        self.sigma_type = os.environ.get("GRAM_SIGMA_TYPE", "0") == "1"
        if self.sigma_type:
            assert (not self.legshare and use_log_std and num_actions == 16 and os.environ.get("GRAM_SIGMA_TIE", "0") != "1"), \
                "GRAM_SIGMA_TYPE: plain actor, log_std, 16 actions, not together with GRAM_SIGMA_TIE"
            self.register_buffer("sigma_type_idx", torch.tensor([T for T in range(4) for _ in range(4)]), persistent=False)
            print("[STYPE] GRAM_SIGMA_TYPE=1: log_std = 4 parameters per joint type (hip, thigh, calf, wheel), shared by the 4 legs", flush=True)
        if self.use_log_std:
            self.log_std = nn.Parameter(torch.log(init_noise_std * torch.ones(4 if (self.legshare or self.sigma_type) else num_actions)))   # S2: tied per joint type
        else:
            self.std = nn.Parameter(init_noise_std * torch.ones(num_actions))

        # Context encoder
        context_layers = []
        self.rjf_ctx = os.environ.get("GRAM_RJF_CTX", "0") == "1"   # 12-11 S7.47 RJF (default off): Kim et al. e_t
        if self.rjf_ctx:
            assert num_context == 30, num_context
            print("[RJF] GRAM_RJF_CTX=1: teacher estimator input e_t = [friction (ctx 1), restitution (0, constant in this env), "
                  "joint mask index 0..12 (leg motor ctx 14..25 < -1.5)]", flush=True)
        context_layers.append(nn.Linear(3 if self.rjf_ctx else num_context, context_hidden_dims[0]))
        context_layers.append(activation)
        for layer_index in range(len(context_hidden_dims)):
            if layer_index == len(context_hidden_dims) - 1:
                context_layers.append(nn.Linear(context_hidden_dims[layer_index], num_latent))
            else:
                context_layers.append(nn.Linear(context_hidden_dims[layer_index], context_hidden_dims[layer_index + 1]))
                context_layers.append(activation)
        self.context_encoder = nn.Sequential(*context_layers)
        if self.group_uncertainty:
            assert num_latent % 2 == 0, "group mode needs an even latent size"
            self.context_encoder = GroupContextEncoder(context_hidden_dims, num_latent // 2, activation)

        print(f"Context Encoder MLP: {self.context_encoder}")

        self.context_encoder_stochastic = context_encoder_stochastic
        self.context_encoder_noise_std = context_encoder_noise_std

        # History encoder
        self.obs_history_length = obs_history_length

        self.history_epinet = history_epinet
        self.history_epinet_apply_bias = history_epinet_apply_bias
        self.history_epinet_output_type = history_epinet_output_type
        self.history_epinet_finetune_scale = history_epinet_finetune_scale
        self.history_epinet_finetune_shift = history_epinet_finetune_shift
        self.history_epinet_finetune_min_quantile = history_epinet_finetune_min_quantile
        self.history_epinet_finetune_max_quantile = history_epinet_finetune_max_quantile
        self.history_epinet_finetune_target = history_epinet_finetune_target

        self.validation_quantiles_q = nn.Parameter(torch.linspace(0, 1, 101), requires_grad=False)
        self.validation_quantiles_value = nn.Parameter(torch.zeros(101), requires_grad=False)
        self.validation_quantiles_saved = nn.Parameter(torch.tensor(False), requires_grad=False)
        if self.group_uncertainty:
            self.validation_quantiles_value_env = nn.Parameter(torch.zeros(101), requires_grad=False)
            self.validation_quantiles_value_act = nn.Parameter(torch.zeros(101), requires_grad=False)
            self.validation_group_saved = nn.Parameter(torch.tensor(False), requires_grad=False)
        self.set_uncertainty_params()

        self.history_epinet_type = history_epinet_type
        self.history_epinet_input_type = history_epinet_input_type
        self.history_epinet_dim = history_epinet_dim
        self.history_epinet_num_samples = history_epinet_num_samples
        self.history_epinet_coef = history_epinet_coef
        self.history_epinet_coef_active = history_epinet_coef

        encode_layers = []
        encode_layers.append(nn.Flatten())
        self.rjf_hprev = os.environ.get("GRAM_RJF_HPREV", "0") == "1"   # 12-11 S7.47 RJF: o_{t-H} .. o_{t-1}
        if self.rjf_hprev:
            assert not history_epinet and self.obs_history_length >= 2
            print(f"[RJF] GRAM_RJF_HPREV=1: history encoder input = the {self.obs_history_length - 1} frames before the current one", flush=True)
        encode_layers.append(nn.Linear(num_actor_obs * (self.obs_history_length - (1 if self.rjf_hprev else 0)), history_encoder_hidden_dims[0]))
        encode_layers.append(activation)
        for layer_index in range(len(history_encoder_hidden_dims)):
            if layer_index == len(history_encoder_hidden_dims) - 1:
                encode_layers.append(nn.Linear(history_encoder_hidden_dims[layer_index], num_latent))
            else:
                encode_layers.append(
                    nn.Linear(history_encoder_hidden_dims[layer_index], history_encoder_hidden_dims[layer_index + 1])
                )
                encode_layers.append(activation)
        self.history_encoder = nn.Sequential(*encode_layers)

        print(f"History Encoder: {self.history_encoder}")

        if self.history_epinet:
            self.input_flattener = nn.Flatten()

            if self.history_epinet_input_type == "full":
                epinet_in_dim = num_actor_obs * self.obs_history_length + self.history_epinet_dim
            elif self.history_epinet_input_type == "concat":
                epinet_in_dim = (
                    num_actor_obs * self.obs_history_length + history_encoder_hidden_dims[-1] + self.history_epinet_dim
                )
            else:
                epinet_in_dim = history_encoder_hidden_dims[-1] + self.history_epinet_dim

            if self.history_epinet_type == "mlp":
                epinet_layers = []
                epinet_layers.append(nn.Linear(epinet_in_dim, history_epinet_hidden_dims[0]))
                epinet_layers.append(activation)
                for layer_index in range(len(history_epinet_hidden_dims)):
                    if layer_index == len(history_epinet_hidden_dims) - 1:
                        epinet_layers.append(nn.Linear(history_epinet_hidden_dims[layer_index], num_latent))
                    else:
                        epinet_layers.append(
                            nn.Linear(
                                history_epinet_hidden_dims[layer_index], history_epinet_hidden_dims[layer_index + 1]
                            )
                        )
                        epinet_layers.append(activation)
                self.history_epinet_trainable = nn.Sequential(*epinet_layers)

                epinet_layers = []
                epinet_layers.append(nn.Linear(epinet_in_dim, history_epinet_hidden_dims[0]))
                epinet_layers.append(activation)
                for layer_index in range(len(history_epinet_hidden_dims)):
                    if layer_index == len(history_epinet_hidden_dims) - 1:
                        epinet_layers.append(nn.Linear(history_epinet_hidden_dims[layer_index], num_latent))
                    else:
                        epinet_layers.append(
                            nn.Linear(
                                history_epinet_hidden_dims[layer_index], history_epinet_hidden_dims[layer_index + 1]
                            )
                        )
                        epinet_layers.append(activation)
                self.history_epinet_prior = nn.Sequential(*epinet_layers)
                self.history_epinet_prior.requires_grad_(requires_grad=False)

            elif self.history_epinet_type == "mlp_dot":
                epinet_layers = []
                epinet_layers.append(nn.Linear(epinet_in_dim, history_epinet_hidden_dims[0]))
                epinet_layers.append(activation)
                for layer_index in range(len(history_epinet_hidden_dims)):
                    if layer_index == len(history_epinet_hidden_dims) - 1:
                        epinet_layers.append(
                            nn.Linear(history_epinet_hidden_dims[layer_index], num_latent * self.history_epinet_dim)
                        )
                    else:
                        epinet_layers.append(
                            nn.Linear(
                                history_epinet_hidden_dims[layer_index], history_epinet_hidden_dims[layer_index + 1]
                            )
                        )
                        epinet_layers.append(activation)
                self.history_epinet_trainable = nn.Sequential(*epinet_layers)

                epinet_layers = []
                epinet_layers.append(nn.Linear(epinet_in_dim, history_epinet_hidden_dims[0]))
                epinet_layers.append(activation)
                for layer_index in range(len(history_epinet_hidden_dims)):
                    if layer_index == len(history_epinet_hidden_dims) - 1:
                        epinet_layers.append(
                            nn.Linear(history_epinet_hidden_dims[layer_index], num_latent * self.history_epinet_dim)
                        )
                    else:
                        epinet_layers.append(
                            nn.Linear(
                                history_epinet_hidden_dims[layer_index], history_epinet_hidden_dims[layer_index + 1]
                            )
                        )
                        epinet_layers.append(activation)
                self.history_epinet_prior = nn.Sequential(*epinet_layers)
                self.history_epinet_prior.requires_grad_(requires_grad=False)

        # -------------------------------------------------------------------- #
        # Robust components
        # -------------------------------------------------------------------- #

        self.robust_as_zeros = robust_as_zeros
        self.robust_use_latent_actor = robust_use_latent_actor
        self.robust_use_latent_critic = robust_use_latent_critic

        if self.robust_as_zeros:
            self.robust_actor = self.actor
            self.robust_critic = self.critic
            if self.use_log_std:
                self.robust_log_std = self.log_std
            else:
                self.robust_std = self.std
        else:
            if self.robust_use_latent_actor:
                mlp_input_dim_a_robust = num_actor_obs + num_latent
            else:
                mlp_input_dim_a_robust = num_actor_obs
            if self.robust_use_latent_critic:
                mlp_input_dim_c_robust = num_critic_obs + num_latent_critic
            else:
                mlp_input_dim_c_robust = num_critic_obs

            # Robust policy
            robust_actor_layers = []
            robust_actor_layers.append(nn.Linear(mlp_input_dim_a_robust, actor_hidden_dims[0]))
            robust_actor_layers.append(activation)
            for layer_index in range(len(actor_hidden_dims)):
                if layer_index == len(actor_hidden_dims) - 1:
                    robust_actor_layers.append(nn.Linear(actor_hidden_dims[layer_index], num_actions))
                else:
                    robust_actor_layers.append(
                        nn.Linear(actor_hidden_dims[layer_index], actor_hidden_dims[layer_index + 1])
                    )
                    robust_actor_layers.append(activation)
            self.robust_actor = nn.Sequential(*robust_actor_layers)

            # Robust value function
            robust_critic_layers = []
            robust_critic_layers.append(nn.Linear(mlp_input_dim_c_robust, critic_hidden_dims[0]))
            robust_critic_layers.append(activation)
            for layer_index in range(len(critic_hidden_dims)):
                if layer_index == len(critic_hidden_dims) - 1:
                    robust_critic_layers.append(nn.Linear(critic_hidden_dims[layer_index], 1))
                else:
                    robust_critic_layers.append(
                        nn.Linear(critic_hidden_dims[layer_index], critic_hidden_dims[layer_index + 1])
                    )
                    robust_critic_layers.append(activation)
            self.robust_critic = nn.Sequential(*robust_critic_layers)

            print(f"Robust Actor MLP: {self.robust_actor}")
            print(f"Robust Critic MLP: {self.robust_critic}")

            # Action noise
            if self.use_log_std:
                self.robust_log_std = nn.Parameter(torch.log(init_noise_std * torch.ones(num_actions)))
            else:
                self.robust_std = nn.Parameter(init_noise_std * torch.ones(num_actions))

        # -------------------------------------------------------------------- #

        # Distribution
        self.distribution = None
        # disable args validation for speedup
        Normal.set_default_validate_args = False

        # Action options
        self.act_from_context = act_from_context
        self.act_inference_adapt = act_inference_adapt
        self.act_inference_robust = act_inference_robust

        # Context training arguments
        self.latent_detach_actor = latent_detach_actor
        self.latent_detach_critic = latent_detach_critic
        self.context_encoder_clamp = context_encoder_clamp
        self.context_encoder_clamp_value = context_encoder_clamp_value

        # Initialize NN weights
        if init_nn_weights:
            self.apply(weight_init)
            nn.init.xavier_normal_(self.actor[-1].weight, gain=actor_gain)
            nn.init.xavier_normal_(self.critic[-1].weight, gain=critic_gain)
            if self.group_uncertainty:
                nn.init.xavier_normal_(self.context_encoder.env[-1].weight, gain=context_gain)
                nn.init.xavier_normal_(self.context_encoder.act[-1].weight, gain=context_gain)
            else:
                nn.init.xavier_normal_(self.context_encoder[-1].weight, gain=context_gain)
            nn.init.xavier_normal_(self.history_encoder[-1].weight, gain=history_gain)

            if not self.robust_as_zeros:
                nn.init.xavier_normal_(self.robust_actor[-1].weight, gain=actor_gain)
                nn.init.xavier_normal_(self.robust_critic[-1].weight, gain=critic_gain)

        if self.history_epinet:
            nn.init.xavier_normal_(self.history_epinet_trainable[-1].weight, gain=history_epinet_gain)
            nn.init.xavier_normal_(self.history_epinet_prior[-1].weight, gain=history_epinet_prior_gain)

        # Actor / critic parameters
        if self.use_log_std:
            std_params = [self.log_std]
            robust_std_params = [self.robust_log_std]
        else:
            std_params = [self.std]
            robust_std_params = [self.robust_std]

        if self.robust_as_zeros:
            self.ac_params = itertools.chain(
                self.actor.parameters(),
                std_params,
                self.critic.parameters(),
                self.context_encoder.parameters(),
            )

            self.ac_adapt_params = itertools.chain(
                self.actor.parameters(),
                std_params,
                self.critic.parameters(),
            )
        else:
            self.ac_params = itertools.chain(
                self.actor.parameters(),
                std_params,
                self.critic.parameters(),
                self.context_encoder.parameters(),
                self.robust_actor.parameters(),
                robust_std_params,
                self.robust_critic.parameters(),
            )

            self.ac_robust_params = itertools.chain(
                self.robust_actor.parameters(),
                robust_std_params,
                self.robust_critic.parameters(),
            )

            self.ac_adapt_params = itertools.chain(
                self.actor.parameters(),
                std_params,
                self.critic.parameters(),
            )

        self.context_params = self.context_encoder.parameters()
        self.opt_params = self.ac_params

        if self.history_epinet:
            self.history_params = itertools.chain(
                self.history_encoder.parameters(),
                self.history_epinet_trainable.parameters(),
            )
        else:
            self.history_params = self.history_encoder.parameters()

    def reset(self, dones=None):
        pass

    def forward(self):
        raise NotImplementedError

    @property
    def action_mean(self):
        return self.distribution.mean

    @property
    def action_std(self):
        return self.distribution.stddev

    @property
    def entropy(self):
        return self.distribution.entropy().sum(dim=-1)

    def get_std(self):
        if self.use_log_std:
            return torch.exp(self.log_std)
        else:
            return self.std

    def get_robust_std(self):
        if self.use_log_std:
            return torch.exp(self.robust_log_std)
        else:
            return self.robust_std

    def get_actions_log_prob(self, actions):
        return self.distribution.log_prob(actions).sum(dim=-1)

    def update_distribution(self, observations, latent, robust_masks):
        if getattr(self, "legshare", False):
            return self._update_distribution_ls(observations, latent, robust_masks)
        return self._update_distribution_plain(observations, latent, robust_masks)

    def _update_distribution_ls(self, observations, latent, robust_masks):
        # 12-08 S2: actor sees the raw context (re-expressed per leg), not the context latent
        assert self._ls_ctx is not None and self._ls_ctx.shape[0] == observations.shape[0], "S2: context not set"
        adapt_mean = self.actor(observations, self._ls_ctx)
        if self.robust_as_zeros:
            robust_actor_input = torch.cat([observations, torch.zeros_like(latent.detach())], dim=-1)
        elif self.robust_use_latent_actor:
            robust_actor_input = torch.cat([observations, latent], dim=-1)
        else:
            robust_actor_input = observations
        robust_mean = self.robust_actor(robust_actor_input)
        mean = (robust_masks * robust_mean + (1 - robust_masks) * adapt_mean).clamp(min=-20.0, max=20.0)
        log_std = robust_masks * self.robust_log_std + (1 - robust_masks) * self.log_std[self.actor.type_idx]
        self.distribution = Normal(mean, mean * 0.0 + torch.exp(log_std))

    def _update_distribution_plain(self, observations, latent, robust_masks):
        if getattr(self, "act_raw30", False):   # 12-21 A1: the actor reads the raw 30-dim context instead of the latent
            latent = self._raw30_ctx(observations)
        actor_input = torch.cat([observations, latent], dim=-1)
        if self.group_uncertainty:
            robust_actor_input = actor_input
        elif self.robust_as_zeros:
            robust_latent = torch.zeros_like(latent.detach())
            robust_actor_input = torch.cat([observations, robust_latent], dim=-1)
        else:
            if self.robust_use_latent_actor:
                robust_actor_input = actor_input
            else:
                robust_actor_input = observations

        robust_mean = self.robust_actor(robust_actor_input)
        adapt_mean = self._ma_mean(observations, latent, actor_input) if getattr(self, "mirror_avg", False) else self.actor(actor_input)

        mean = robust_masks * robust_mean + (1 - robust_masks) * adapt_mean
        mean_clamp = mean.clamp(min=-20.0, max=20.0)

        if self.use_log_std:
            if getattr(self, "sigma_type", False):   # 12-21 A1: 4 parameters expanded to the 16 actions
                _rls = self.robust_log_std[self.sigma_type_idx] if self.robust_log_std.shape[0] == 4 else self.robust_log_std   # robust_as_zeros: same 4 parameters
                log_std = robust_masks * _rls + (1 - robust_masks) * self.log_std[self.sigma_type_idx]
            else:
                log_std = robust_masks * self.robust_log_std + (1 - robust_masks) * self.log_std
            std = torch.exp(log_std)
        else:
            std = robust_masks * self.robust_std + (1 - robust_masks) * self.std

        self.distribution = Normal(mean_clamp, mean_clamp * 0.0 + std)

    def act(self, observations, context, observations_history, robust_masks, **kwargs):
        latent = self.calculate_latent(context, observations_history, from_context=self.act_from_context)

        if self.latent_detach_actor:
            self.update_distribution(observations, latent.detach(), robust_masks)
        else:
            self.update_distribution(observations, latent, robust_masks)

        return self.distribution.sample()

    def act_inference_from_mask(
        self, observations, context, observations_history, robust_masks=None, deterministic=False
    ):
        latent = self.calculate_latent(context, observations_history, from_context=self.act_from_context)

        if self.act_inference_robust:
            robust_masks = torch.ones((observations.shape[0], 1), device=observations.device)
        elif self.act_inference_adapt or (robust_masks is None):
            robust_masks = torch.zeros((observations.shape[0], 1), device=observations.device)

        self.update_distribution(observations, latent, robust_masks)

        if deterministic:
            actions = self.action_mean
        else:
            actions = self.distribution.sample()

        return actions

    def act_inference(self, observations, context, observations_history, uncertainty_metric, deterministic=False):
        latent = self.calculate_latent(context, observations_history, from_context=self.act_from_context)

        robust_masks = self.calculate_uncertainty_mask(uncertainty_metric)

        if self.act_inference_robust:
            robust_masks = torch.ones_like(robust_masks)
        elif self.act_inference_adapt:
            robust_masks = torch.zeros_like(robust_masks)

        self.update_distribution(observations, latent, robust_masks)

        if deterministic:
            actions = self.action_mean
        else:
            actions = self.distribution.sample()

        return actions

    def evaluate(self, critic_observations, context, observations_history, robust_masks, **kwargs):
        if self.no_context_critic:
            critic_input = critic_observations
            robust_critic_input = critic_input
        else:
            latent = self.calculate_latent(context, observations_history, from_context=self.act_from_context)
            if self.latent_detach_critic:
                critic_input = torch.cat([critic_observations, latent.detach()], dim=-1)
            else:
                critic_input = torch.cat([critic_observations, latent], dim=-1)

            if self.group_uncertainty:
                robust_critic_input = critic_input
            elif self.robust_as_zeros:
                robust_latent = torch.zeros_like(latent.detach())
                robust_critic_input = torch.cat([critic_observations, robust_latent], dim=-1)
            else:
                if self.robust_use_latent_critic:
                    robust_critic_input = critic_input
                else:
                    robust_critic_input = critic_observations

        robust_value = self.robust_critic(robust_critic_input)
        adapt_value = self.critic(critic_input)
        value = robust_masks * robust_value + (1 - robust_masks) * adapt_value

        return value

    def _ma_mean(self, observations, latent, actor_input):
        """12-09 S7.23: left-right averaged actor mean (see __init__). Needs the raw context of this batch (_ma_ctx, set by
        calculate_latent or by ca_eval); without it (history-latent path) the plain mean is used and a line is printed once."""
        a = self.actor(actor_input)
        c = self._ma_ctx
        if getattr(self, "act_raw30", False) and (c is None or c.shape[0] != observations.shape[0]):   # 12-21 A1: never fall back silently
            raise RuntimeError("GRAM_ACT_RAW30: no raw context for this batch (calculate_latent / ca_eval must set _ma_ctx)")
        if c is None or not (self._ma_fromctx or getattr(self, "act_raw30", False)) or c.shape[0] != observations.shape[0]:
            if not self._ma_warned:
                print("[MAVG] no raw context for this call (history-latent path): plain actor mean used", flush=True)
                self._ma_warned = True
            return a
        n = self._ma_norm[0]
        if n is not None and hasattr(n, "_mean"):
            sd = n._std + n.eps
            om = ((observations * sd + n._mean)[:, self.ma_op] * self.ma_os - n._mean) / sd
        else:
            om = observations[:, self.ma_op] * self.ma_os
        if getattr(self, "act_raw30", False):   # 12-21 A1: mirror the raw context directly (flags are swapped left-right by ma_cp), no encoder
            lm = c[:, self.ma_cp] * self.ma_cs
        else:
            lm = self.encode_context(c[:, self.ma_cp] * self.ma_cs)
        if self.latent_detach_actor:
            lm = lm.detach()
        am = self.actor(torch.cat([om, lm], dim=-1))
        return 0.5 * (a + am[:, self.ma_ap] * self.ma_as)

    def _raw30_ctx(self, observations):
        c = self._ma_ctx
        if c is None or c.shape[0] != observations.shape[0]:
            raise RuntimeError("GRAM_ACT_RAW30: no raw context for this batch (calculate_latent / ca_eval must set _ma_ctx)")
        return c.to(observations.dtype)

    def calculate_latent(self, context, observations_history, from_context=True):
        if getattr(self, "mirror_avg", False):   # 12-09 S7.23
            self._ma_ctx = context; self._ma_fromctx = from_context
        if getattr(self, "legshare", False):   # 12-08 S2 fix: every path (incl. validation with the history latent) gives the actor the context
            self._ls_ctx = context
        if from_context:
            latent = self.encode_context(context)
        else:
            latent = self.encode_history(observations_history)

        if self.group_uncertainty and context is not None and context.shape[-1] >= 28:
            h = latent.shape[-1] // 2
            m = context[..., 26:28]
            latent = torch.cat([latent[..., :h] * (1 - m[..., :1]), latent[..., h:] * (1 - m[..., 1:2])], dim=-1)
        return latent

    def encode_context(self, context):
        if getattr(self, "legshare", False):
            self._ls_ctx = context
        if getattr(self, "rjf_ctx", False):   # 12-11 S7.47 RJF
            from source.algs.gram.rjf import rjf_et
            context = rjf_et(context)
        latent = self.context_encoder(context)
        if self.context_encoder_clamp:
            latent = latent.clamp(min=self.context_encoder_clamp_value * -1, max=self.context_encoder_clamp_value)

        if self.context_encoder_stochastic:
            latent_noise = torch.randn_like(latent.detach()) * self.context_encoder_noise_std
            latent = latent + latent_noise

        return latent

    def encode_history(self, observations_history):
        if getattr(self, "rjf_hprev", False):   # 12-11 S7.47 RJF: drop the newest (current) frame
            observations_history = observations_history[:, :-1]
        latent = self.history_encoder(observations_history)
        if self.history_epinet:
            if self.history_epinet_input_type == "full":
                encoder_feature = self.input_flattener(observations_history).detach()
            elif self.history_epinet_input_type == "concat":
                full_feature = self.input_flattener(observations_history).detach()
                encoder_feature = self.history_encoder[:-1](observations_history).detach()
                encoder_feature = torch.cat([full_feature, encoder_feature], dim=-1)
            else:
                encoder_feature = self.history_encoder[:-1](observations_history).detach()

            encoder_feature_repeat = encoder_feature.unsqueeze(dim=0).repeat((self.history_epinet_num_samples, 1, 1))

            epinet_samples = torch.randn(
                (self.history_epinet_num_samples, self.history_epinet_dim), device=encoder_feature.device
            )
            epinet_samples_repeat = epinet_samples.unsqueeze(dim=1).repeat((1, encoder_feature.shape[0], 1))

            # shape: (epinet_samples, batch_size, total_epinet_input_size)  # noqa: E800
            epinet_input = torch.cat([encoder_feature_repeat, epinet_samples_repeat], dim=-1)

            # shape: (epinet_samples, batch_size, total_epinet_output_size)  # noqa: E800
            epinet_output_trainable = self.history_epinet_trainable(epinet_input)
            epinet_output_prior = self.history_epinet_prior(epinet_input)
            epinet_output_difference = epinet_output_trainable - epinet_output_prior

            # shape: (epinet_samples, batch_size, latent_size)  # noqa: E800
            if self.history_epinet_type == "mlp":
                epinet_term_all = epinet_output_difference
            elif self.history_epinet_type == "mlp_dot":
                epinet_output_difference = epinet_output_difference.reshape(
                    (epinet_output_difference.shape[0], epinet_output_difference.shape[1], -1, self.history_epinet_dim)
                )
                epinet_term_all = (epinet_output_difference * epinet_samples_repeat.unsqueeze(dim=-2)).sum(dim=-1)

            latent_all = latent + self.history_epinet_coef_active * epinet_term_all
            latent_mean = latent_all.mean(dim=0)

            if self.history_epinet_apply_bias and self.group_uncertainty:
                alpha_env, alpha_act = self._group_alphas(latent_all)
                base = latent_mean if self.history_epinet_output_type == "mean" else latent
                h = base.shape[-1] // 2
                latent = torch.cat([alpha_env.unsqueeze(-1) * base[..., :h], alpha_act.unsqueeze(-1) * base[..., h:]], dim=-1)

            elif self.history_epinet_apply_bias:
                latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)
                uncertainty = (latent_std_l2 - self.history_epinet_shift_param).clamp(min=0)
                alpha = torch.exp(self.history_epinet_scale_param * uncertainty * -1)

                if self.history_epinet_output_type == "mean":
                    latent = alpha.unsqueeze(dim=-1) * latent_mean
                else:
                    latent = alpha.unsqueeze(dim=-1) * latent

            else:
                if self.history_epinet_output_type == "mean":
                    latent = latent_mean

        return latent

    def encode_history_epinet(self, observations_history):
        latent = self.history_encoder(observations_history)
        if self.history_epinet:
            if self.history_epinet_input_type == "full":
                encoder_feature = self.input_flattener(observations_history).detach()
            elif self.history_epinet_input_type == "concat":
                full_feature = self.input_flattener(observations_history).detach()
                encoder_feature = self.history_encoder[:-1](observations_history).detach()
                encoder_feature = torch.cat([full_feature, encoder_feature], dim=-1)
            else:
                encoder_feature = self.history_encoder[:-1](observations_history).detach()

            encoder_feature_repeat = encoder_feature.unsqueeze(dim=0).repeat((self.history_epinet_num_samples, 1, 1))

            epinet_samples = torch.randn(
                (self.history_epinet_num_samples, self.history_epinet_dim), device=encoder_feature.device
            )
            epinet_samples_repeat = epinet_samples.unsqueeze(dim=1).repeat((1, encoder_feature.shape[0], 1))

            # shape: (epinet_samples, batch_size, total_epinet_input_size)  # noqa: E800
            epinet_input = torch.cat([encoder_feature_repeat, epinet_samples_repeat], dim=-1)

            # shape: (epinet_samples, batch_size, total_epinet_output_size)  # noqa: E800
            epinet_output_trainable = self.history_epinet_trainable(epinet_input)
            epinet_output_prior = self.history_epinet_prior(epinet_input)
            epinet_output_difference = epinet_output_trainable - epinet_output_prior

            # shape: (epinet_samples, batch_size, latent_size)  # noqa: E800
            if self.history_epinet_type == "mlp":
                epinet_term_all = epinet_output_difference
            elif self.history_epinet_type == "mlp_dot":
                epinet_output_difference = epinet_output_difference.reshape(
                    (epinet_output_difference.shape[0], epinet_output_difference.shape[1], -1, self.history_epinet_dim)
                )
                epinet_term_all = (epinet_output_difference * epinet_samples_repeat.unsqueeze(dim=-2)).sum(dim=-1)

            latent_all = latent + self.history_epinet_coef_active * epinet_term_all
        else:
            latent_all = latent

        return latent_all, latent, epinet_term_all

    def enforce_minimum_std(self):
        if self.use_log_std:
            self.log_std.data.clamp_(min=math.log(1e-2), max=math.log(10.0))
            if not self.robust_as_zeros:
                self.robust_log_std.data.clamp_(min=math.log(1e-2), max=math.log(10.0))
        else:
            self.std.data.clamp_(min=1e-2, max=10.0)
            if not self.robust_as_zeros:
                self.robust_std.data.clamp_(min=1e-2, max=10.0)

    def calculate_uncertainty_metric(self, obs_history):
        if self.history_epinet:
            latent_all, _, _ = self.encode_history_epinet(obs_history)
            metric = latent_all.var(dim=0).sum(dim=-1)

        else:
            metric = torch.zeros((obs_history.shape[0]), dtype=torch.float32, device=obs_history.device)

        return metric

    def _group_vars(self, latent_all):
        var = latent_all.var(dim=0)
        h = var.shape[-1] // 2
        return var[..., :h].sum(dim=-1), var[..., h:].sum(dim=-1)

    def _group_alphas(self, latent_all):
        var_env, var_act = self._group_vars(latent_all)
        a_env = torch.exp(-self.group_scale_env * (var_env - self.group_shift_env).clamp(min=0))
        a_act = torch.exp(-self.group_scale_act * (var_act - self.group_shift_act).clamp(min=0))
        return a_env, a_act

    def calculate_group_uncertainty_metric(self, obs_history):
        latent_all, _, _ = self.encode_history_epinet(obs_history)
        var_env, var_act = self._group_vars(latent_all)
        return torch.stack([var_env, var_act], dim=-1)

    def calculate_group_alphas(self, obs_history):
        latent_all, _, _ = self.encode_history_epinet(obs_history)
        return self._group_alphas(latent_all)

    def store_group_validation(self, q_env, q_act):
        self.validation_quantiles_value_env.data = q_env
        self.validation_quantiles_value_act.data = q_act
        self.validation_group_saved.data = torch.tensor(True, device=self.validation_group_saved.device)
        self.set_uncertainty_params()

    def calculate_epinet_metrics(self, obs_history):
        if self.history_epinet:
            latent_all, latent_base, _ = self.encode_history_epinet(obs_history)
            latent_mean = latent_all.mean(dim=0)

            latent_base_l2 = latent_base.pow(2).sum(dim=-1)
            latent_mean_l2 = latent_mean.pow(2).sum(dim=-1)
            latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)

            latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)
            uncertainty = (latent_std_l2 - self.history_epinet_shift_param).clamp(min=0)
            alpha = torch.exp(self.history_epinet_scale_param * uncertainty * -1)

        else:
            raise ValueError("can only be called when using history epinet")

        return latent_base_l2, latent_mean_l2, latent_std_l2, alpha

    def store_validation(self, validation_quantiles_value):
        self.validation_quantiles_value.data = validation_quantiles_value
        self.validation_quantiles_saved.data = torch.tensor(True, device=self.validation_quantiles_saved.device)

    def set_uncertainty_params(self):
        # shift / scale parameters for GRAM alpha calculation
        if self.history_epinet_finetune_shift and self.validation_quantiles_saved:
            self.history_epinet_shift_param = self.validation_quantiles_value.quantile(
                q=self.history_epinet_finetune_min_quantile
            )
        else:
            self.history_epinet_shift_param = torch.tensor(0.0, device=self.validation_quantiles_value.device)

        if self.history_epinet_finetune_scale and self.validation_quantiles_saved:
            latent_std_l2_quantile = self.validation_quantiles_value.quantile(
                q=self.history_epinet_finetune_max_quantile
            )
            self.history_epinet_scale_param = (
                math.log(self.history_epinet_finetune_target)
                * -1
                / (latent_std_l2_quantile - self.history_epinet_shift_param)
            )
        else:
            self.history_epinet_scale_param = torch.tensor(1.0, device=self.validation_quantiles_value.device)

        # grouped shift / scale (gram_group)
        if getattr(self, "group_uncertainty", False):
            for g in ("env", "act"):
                q = getattr(self, f"validation_quantiles_value_{g}")
                if bool(self.validation_group_saved):
                    lo = q.quantile(q=self.history_epinet_finetune_min_quantile)
                    hi = q.quantile(q=self.history_epinet_finetune_max_quantile)
                    sc = math.log(self.history_epinet_finetune_target) * -1 / (hi - lo).clamp(min=1e-8)
                else:
                    lo = torch.tensor(0.0, device=q.device)
                    sc = torch.tensor(1.0, device=q.device)
                setattr(self, f"group_shift_{g}", lo)
                setattr(self, f"group_scale_{g}", sc)

        # Threshold for GRAM modular ablation
        self.uncertainty_max_threshold = self.validation_quantiles_value.quantile(
            q=self.history_epinet_finetune_max_quantile
        )

    def get_uncertainty_params(self):
        return self.history_epinet_shift_param, self.history_epinet_scale_param, self.uncertainty_max_threshold

    def calculate_uncertainty_mask(self, uncertainty_metric):
        uncertainty_mask_bool = uncertainty_metric > self.uncertainty_max_threshold
        uncertainty_mask_bool[torch.isnan(uncertainty_metric)] = False

        uncertainty_mask = uncertainty_mask_bool.to(dtype=torch.float32).unsqueeze(dim=-1)

        return uncertainty_mask


class GroupContextEncoder(nn.Module):
    """[gram_group] Two context encoders: env (mass, friction = dims 0-1) and actuator (joint bias + motor = dims 2-25)."""

    def __init__(self, hidden_dims, out_dim, activation):
        super().__init__()

        def mlp(inp):
            layers = [nn.Linear(inp, hidden_dims[0]), activation]
            for i in range(len(hidden_dims) - 1):
                layers += [nn.Linear(hidden_dims[i], hidden_dims[i + 1]), activation]
            layers.append(nn.Linear(hidden_dims[-1], out_dim))
            return nn.Sequential(*layers)

        self.env = mlp(2)
        self.act = mlp(24)

    def forward(self, context):
        return torch.cat([self.env(context[..., 0:2]), self.act(context[..., 2:26])], dim=-1)
