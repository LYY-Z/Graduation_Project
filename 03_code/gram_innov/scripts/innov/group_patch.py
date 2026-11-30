"""Patch for the grouped-uncertainty GRAM prototype (alg name: gram_group). Run from repo root of code/gram_group.

Design (Go2, 26-dim context [mass, friction, joint_bias x12, motor x12]):
  * context gets 2 extra columns (26 -> 28) holding per-env group masks [env_masked, act_masked]; they are set by the
    runner every time robust masks are resampled and copied into rollout storage, so PPO updates see the same masks.
  * context encoder = two MLPs: env dims 0-1 -> 4, act dims 2-25 -> 4; latent = [z_env, z_act] (8 dims, unchanged).
  * calculate_latent zeroes the masked halves (both halves = original GRAM robust point z = 0).
  * deployment: epinet variance summed separately over latent dims 0-3 / 4-7, each with its own validation quantiles
    -> alpha_env, alpha_act scale the two halves.
  * history-loss target uses encode_context (unmasked f(c)), same as original default.
All original algorithms keep their behaviour (every change is behind `group_uncertainty` / alg_name == gram_group).
"""
import pathlib


def sub(path, old, new, count=1):
    p = pathlib.Path(path)
    s = p.read_text()
    assert s.count(old) == count, f"{path}: anchor found {s.count(old)} times: {old[:60]!r}"
    p.write_text(s.replace(old, new))


AC = "source/algs/gram/gram_actor_critic.py"
RUN = "source/algs/gram/gram_on_policy_runner.py"
CLI = "source/utils/cli_utils.py"

# ---------------------------------------------------------------- actor critic
sub(AC, "        robust_use_latent_critic=True,\n        **kwargs,\n    ):\n        super().__init__()\n",
    "        robust_use_latent_critic=True,\n        group_uncertainty=False,\n        **kwargs,\n    ):\n        super().__init__()\n"
    "        self.group_uncertainty = group_uncertainty\n")

sub(AC, "        self.context_encoder = nn.Sequential(*context_layers)\n",
    "        self.context_encoder = nn.Sequential(*context_layers)\n"
    "        if self.group_uncertainty:\n"
    "            assert num_latent % 2 == 0, \"group mode needs an even latent size\"\n"
    "            self.context_encoder = GroupContextEncoder(context_hidden_dims, num_latent // 2, activation)\n")

sub(AC, "        self.validation_quantiles_saved = nn.Parameter(torch.tensor(False), requires_grad=False)\n",
    "        self.validation_quantiles_saved = nn.Parameter(torch.tensor(False), requires_grad=False)\n"
    "        if self.group_uncertainty:\n"
    "            self.validation_quantiles_value_env = nn.Parameter(torch.zeros(101), requires_grad=False)\n"
    "            self.validation_quantiles_value_act = nn.Parameter(torch.zeros(101), requires_grad=False)\n"
    "            self.validation_group_saved = nn.Parameter(torch.tensor(False), requires_grad=False)\n")

sub(AC, "            nn.init.xavier_normal_(self.context_encoder[-1].weight, gain=context_gain)\n",
    "            if self.group_uncertainty:\n"
    "                nn.init.xavier_normal_(self.context_encoder.env[-1].weight, gain=context_gain)\n"
    "                nn.init.xavier_normal_(self.context_encoder.act[-1].weight, gain=context_gain)\n"
    "            else:\n"
    "                nn.init.xavier_normal_(self.context_encoder[-1].weight, gain=context_gain)\n")

# robust branch: in group mode the latent itself is already masked, so the robust branch uses it directly
sub(AC, "        actor_input = torch.cat([observations, latent], dim=-1)\n        if self.robust_as_zeros:\n"
        "            robust_latent = torch.zeros_like(latent.detach())\n",
    "        actor_input = torch.cat([observations, latent], dim=-1)\n        if self.group_uncertainty:\n"
    "            robust_actor_input = actor_input\n        elif self.robust_as_zeros:\n"
    "            robust_latent = torch.zeros_like(latent.detach())\n")
sub(AC, "            if self.robust_as_zeros:\n                robust_latent = torch.zeros_like(latent.detach())\n"
        "                robust_critic_input = torch.cat([critic_observations, robust_latent], dim=-1)\n",
    "            if self.group_uncertainty:\n                robust_critic_input = critic_input\n"
    "            elif self.robust_as_zeros:\n                robust_latent = torch.zeros_like(latent.detach())\n"
    "                robust_critic_input = torch.cat([critic_observations, robust_latent], dim=-1)\n")

sub(AC, "            latent = self.encode_history(observations_history)\n\n        return latent\n",
    "            latent = self.encode_history(observations_history)\n\n"
    "        if self.group_uncertainty and context is not None and context.shape[-1] >= 28:\n"
    "            h = latent.shape[-1] // 2\n"
    "            m = context[..., 26:28]\n"
    "            latent = torch.cat([latent[..., :h] * (1 - m[..., :1]), latent[..., h:] * (1 - m[..., 1:2])], dim=-1)\n"
    "        return latent\n")

# grouped alpha at deployment (apply_bias path)
sub(AC, "            if self.history_epinet_apply_bias:\n                latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)\n",
    "            if self.history_epinet_apply_bias and self.group_uncertainty:\n"
    "                alpha_env, alpha_act = self._group_alphas(latent_all)\n"
    "                base = latent_mean if self.history_epinet_output_type == \"mean\" else latent\n"
    "                h = base.shape[-1] // 2\n"
    "                latent = torch.cat([alpha_env.unsqueeze(-1) * base[..., :h], alpha_act.unsqueeze(-1) * base[..., h:]], dim=-1)\n\n"
    "            elif self.history_epinet_apply_bias:\n                latent_std_l2 = latent_all.var(dim=0).sum(dim=-1)\n")

sub(AC, "    def calculate_epinet_metrics(self, obs_history):\n",
    "    def _group_vars(self, latent_all):\n"
    "        var = latent_all.var(dim=0)\n"
    "        h = var.shape[-1] // 2\n"
    "        return var[..., :h].sum(dim=-1), var[..., h:].sum(dim=-1)\n\n"
    "    def _group_alphas(self, latent_all):\n"
    "        var_env, var_act = self._group_vars(latent_all)\n"
    "        a_env = torch.exp(-self.group_scale_env * (var_env - self.group_shift_env).clamp(min=0))\n"
    "        a_act = torch.exp(-self.group_scale_act * (var_act - self.group_shift_act).clamp(min=0))\n"
    "        return a_env, a_act\n\n"
    "    def calculate_group_uncertainty_metric(self, obs_history):\n"
    "        latent_all, _, _ = self.encode_history_epinet(obs_history)\n"
    "        var_env, var_act = self._group_vars(latent_all)\n"
    "        return torch.stack([var_env, var_act], dim=-1)\n\n"
    "    def calculate_group_alphas(self, obs_history):\n"
    "        latent_all, _, _ = self.encode_history_epinet(obs_history)\n"
    "        return self._group_alphas(latent_all)\n\n"
    "    def store_group_validation(self, q_env, q_act):\n"
    "        self.validation_quantiles_value_env.data = q_env\n"
    "        self.validation_quantiles_value_act.data = q_act\n"
    "        self.validation_group_saved.data = torch.tensor(True, device=self.validation_group_saved.device)\n"
    "        self.set_uncertainty_params()\n\n"
    "    def calculate_epinet_metrics(self, obs_history):\n")

sub(AC, "        # Threshold for GRAM modular ablation\n",
    "        # grouped shift / scale (gram_group)\n"
    "        if getattr(self, \"group_uncertainty\", False):\n"
    "            for g in (\"env\", \"act\"):\n"
    "                q = getattr(self, f\"validation_quantiles_value_{g}\")\n"
    "                if bool(self.validation_group_saved):\n"
    "                    lo = q.quantile(q=self.history_epinet_finetune_min_quantile)\n"
    "                    hi = q.quantile(q=self.history_epinet_finetune_max_quantile)\n"
    "                    sc = math.log(self.history_epinet_finetune_target) * -1 / (hi - lo).clamp(min=1e-8)\n"
    "                else:\n"
    "                    lo = torch.tensor(0.0, device=q.device)\n"
    "                    sc = torch.tensor(1.0, device=q.device)\n"
    "                setattr(self, f\"group_shift_{g}\", lo)\n"
    "                setattr(self, f\"group_scale_{g}\", sc)\n\n"
    "        # Threshold for GRAM modular ablation\n")

# group encoder module appended at the end of the file
p = pathlib.Path(AC)
p.write_text(p.read_text() + '''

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
''')

# ---------------------------------------------------------------- runner
sub(RUN, "        # context\n        context = self.env.get_context()\n        num_context = context.shape[1]\n",
    "        # context\n        context = self.env.get_context()\n"
    "        # [gram_group] two extra context columns carry the per-env group masks [env_masked, act_masked]\n"
    "        self.group_mode = train_cfg.get(\"alg_name\") == \"gram_group\"\n"
    "        self.policy_cfg[\"group_uncertainty\"] = self.group_mode\n"
    "        if self.group_mode:\n"
    "            context = torch.cat([context, torch.zeros((context.shape[0], 2), device=context.device)], dim=-1)\n"
    "        num_context = context.shape[1]\n")

sub(RUN, "    def _update_robust_masks(self, robust_masks):\n",
    "    def _update_group_masks(self, robust_masks, mode=\"train\"):\n"
    "        \"\"\"[gram_group] robust envs: 1/3 mask env half, 1/3 mask actuator half, 1/3 mask both (= GRAM robust).\"\"\"\n"
    "        if not self.group_mode:\n"
    "            return\n"
    "        r = robust_masks[:, 0]\n"
    "        if mode == \"train\":\n"
    "            choice = torch.randint(0, 3, r.shape, device=r.device)\n"
    "            m_env = ((choice == 0) | (choice == 2)).float() * r\n"
    "            m_act = ((choice == 1) | (choice == 2)).float() * r\n"
    "        else:  # validation: same as original GRAM (robust envs fully masked)\n"
    "            m_env, m_act = r, r\n"
    "        m = torch.stack([m_env, m_act], dim=-1)\n"
    "        self.alg.context[:, 26:28] = m\n"
    "        if getattr(self.alg, \"storage\", None) is not None and getattr(self.alg.storage, \"context\", None) is not None:\n"
    "            self.alg.storage.context[:, :, 26:28] = m.unsqueeze(0)\n\n"
    "    def _update_robust_masks(self, robust_masks):\n")

sub(RUN, "                    robust_masks = self._update_robust_masks(robust_masks)\n                    robust_masks = robust_masks.to(self.device)\n"
         "                robust_mask_update_counter += 1\n",
    "                    robust_masks = self._update_robust_masks(robust_masks)\n                    robust_masks = robust_masks.to(self.device)\n"
    "                    self._update_group_masks(robust_masks, \"train\")\n"
    "                robust_mask_update_counter += 1\n")

# validation: keep original behaviour (robust envs fully masked) and also collect grouped metrics
sub(RUN, "            alive_mask = torch.zeros((2, self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)\n",
    "            alive_mask = torch.zeros((2, self.env.num_envs, self.env.unwrapped.max_episode_length), device=self.device)\n"
    "            if self.group_mode:\n"
    "                group_metrics = torch.zeros(\n"
    "                    (2, self.env.num_envs, self.env.unwrapped.max_episode_length, 2), device=self.device\n"
    "                )\n")
sub(RUN, "                robust_masks = robust_masks.to(self.device)\n\n                # ---------------------------------------------------------------- #\n",
    "                robust_masks = robust_masks.to(self.device)\n                self._update_group_masks(robust_masks, \"validation\")\n\n"
    "                # ---------------------------------------------------------------- #\n")
sub(RUN, "                    if self.collect_data_mix and (t % self.num_steps_per_env == 0):\n"
         "                        robust_masks = self._update_robust_masks(robust_masks)\n                        robust_masks = robust_masks.to(self.device)\n",
    "                    if self.collect_data_mix and (t % self.num_steps_per_env == 0):\n"
    "                        robust_masks = self._update_robust_masks(robust_masks)\n                        robust_masks = robust_masks.to(self.device)\n"
    "                        self._update_group_masks(robust_masks, \"validation\")\n")
sub(RUN, "                    uncertainty_metrics[robust_mask_value, :, t] = uncertainty_metric_step\n",
    "                    uncertainty_metrics[robust_mask_value, :, t] = uncertainty_metric_step\n"
    "                    if self.group_mode:\n"
    "                        group_metrics[robust_mask_value, :, t] = self.alg.actor_critic.calculate_group_uncertainty_metric(\n"
    "                            obs_history\n"
    "                        )\n")
sub(RUN, "        # Calculate quantile values\n        if self.uncertainty_metric_adapt_only:\n",
    "        # [gram_group] grouped quantiles, using exactly the same sample selection as the scalar metric below\n"
    "        if self.group_mode:\n"
    "            if self.uncertainty_metric_adapt_only:\n"
    "                g_alive, g_traj, g_m = alive_mask[0], alive_traj_mask[0], group_metrics[0]\n"
    "            else:\n"
    "                g_alive = alive_mask.flatten(start_dim=0, end_dim=1)\n"
    "                g_traj = alive_traj_mask.flatten(start_dim=0, end_dim=1)\n"
    "                g_m = group_metrics.flatten(start_dim=0, end_dim=1)\n"
    "            if self.uncertainty_metric_full_only:\n"
    "                g_m, g_alive = g_m[g_traj], g_alive[g_traj]\n"
    "            g_m = g_m[g_alive == 1]\n"
    "            q = self.alg.actor_critic.validation_quantiles_q\n"
    "            self.alg.actor_critic.store_group_validation(g_m[:, 0].quantile(q=q), g_m[:, 1].quantile(q=q))\n"
    "            self.alg.context[:, 26:28] = 0.0\n"
    "            print(\"[gram_group] validation quantiles env q90/q99 = %.4f / %.4f, act q90/q99 = %.4f / %.4f\" % (\n"
    "                g_m[:, 0].quantile(0.9), g_m[:, 0].quantile(0.99), g_m[:, 1].quantile(0.9), g_m[:, 1].quantile(0.99)))\n\n"
    "        # Calculate quantile values\n        if self.uncertainty_metric_adapt_only:\n")

# ---------------------------------------------------------------- cli
sub(CLI, "            \"gram_modular\",\n", "            \"gram_modular\",\n            \"gram_group\",\n")
sub(CLI, "    elif args_cli.alg_name == \"gram_separate\":\n",
    "    elif args_cli.alg_name == \"gram_group\":  # [gram_group] grouped-uncertainty prototype, otherwise like gram\n"
    "        agent_cfg.policy.robust_as_zeros = True\n"
    "        agent_cfg.policy.history_epinet = True\n\n"
    "        if eval_mode:\n"
    "            agent_cfg.policy.act_inference_adapt = True\n"
    "            agent_cfg.policy.history_epinet_apply_bias = True\n\n"
    "    elif args_cli.alg_name == \"gram_separate\":\n")
print("group patch applied")
