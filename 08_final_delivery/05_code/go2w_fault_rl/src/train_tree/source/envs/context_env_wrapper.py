# Copyright (C) 2024-2025 Mitsubishi Electric Research Laboratories (MERL)
#
# SPDX-License-Identifier: BSD-3-Clause

import os
"""Environment wrapper that contains context information."""

import torch
from source.compat.rsl_rl_vecenv_v1 import RslRlVecEnvWrapper


class ContextRslRlVecEnvWrapper(RslRlVecEnvWrapper):

    def __init__(self, env, inputs_cfg):
        super().__init__(env)

        self._setup_context_args(inputs_cfg)
        self._set_context()

        # [wfam] optional extended fault family (training only; default off = original behaviour)
        self._ff = None
        self.dynamic_context = False
        if os.environ.get("GRAM_FAULT_FAMILY", "0") == "1" and not getattr(inputs_cfg, "eval_mode", False):
            from source.envs.fault_family import FaultFamily

            self._ff = FaultFamily(self)
            self.dynamic_context = True

        # [innov 12-09 §7.15] GRAM_CAT=1 (training only; default off = original behaviour): soft termination after
        # "Constraints as Terminations" (Chane-Sane et al., arXiv 2403.18765). Per step delta = GRAM_CAT_P (default 1.0) if
        # any hip / thigh / head body has contact force > 1 N (contact-history max, as illegal_contact / eval mode), else 0.
        # Exposed as extras["cat_delta"]; it only enters the GAE / return recursion (gram_ppo.py / gram_rollout_storage.py).
        # The environment is NOT reset by it; base contact still terminates for real.
        self._cat = None
        if os.environ.get("GRAM_CAT", "0") == "1" and not getattr(inputs_cfg, "eval_mode", False):
            sen = self.unwrapped.scene["contact_forces"]
            ids, names = sen.find_bodies(os.environ.get("GRAM_CAT_BODIES", ".*hip|.*thigh|Head_upper|Head_lower"))
            self._cat = {"sensor": sen, "ids": torch.tensor(ids, device=self.device), "p": float(os.environ.get("GRAM_CAT_P", "1.0")),
                         "thr": float(os.environ.get("GRAM_CAT_THR", "1.0"))}
            tb = self.unwrapped.termination_manager.get_term_cfg("base_contact").params["sensor_cfg"].body_names
            print(f"[CAT] GRAM_CAT=1: delta = {self._cat['p']} if contact > {self._cat['thr']} N on {names}; real termination bodies: {tb}",
                  flush=True)
            if os.environ.get("GRAM_TERM_EVAL", "0") == "1":
                print("[CAT] WARNING: GRAM_TERM_EVAL=1 is also set (hard termination on the same bodies)", flush=True)

    def step(self, actions):
        if self._ff is not None and getattr(self._ff, "mask_action", False):   # 12-10 S7.37 GRAM_FF_MASK_ACTION
            actions = self._ff.mask_actions(actions)
        out = super().step(actions)
        if self._ff is not None:
            self._ff.post_step()
        if self._cat is not None:
            h = self._cat["sensor"].data.net_forces_w_history[:, :, self._cat["ids"], :]
            hit = (torch.norm(h, dim=-1).max(dim=1)[0] > self._cat["thr"]).any(dim=1)
            out[3]["cat_delta"] = hit.float() * self._cat["p"]
        return out

    def _setup_context_args(self, inputs_cfg):

        # Body mass
        self.base_mass_context_include = inputs_cfg.base_mass_context_include
        self.base_mass_context_scale = inputs_cfg.base_mass_context_scale
        if self.base_mass_context_include and self.base_mass_context_scale:
            if inputs_cfg.base_mass_context_scale_min is not None:
                self.base_mass_context_scale_min = inputs_cfg.base_mass_context_scale_min
            else:
                self.base_mass_context_scale_min = inputs_cfg.base_mass_min

            if inputs_cfg.base_mass_context_scale_max is not None:
                self.base_mass_context_scale_max = inputs_cfg.base_mass_context_scale_max
            else:
                self.base_mass_context_scale_max = inputs_cfg.base_mass_max

            self.base_mass_context_scale_range = self.base_mass_context_scale_max - self.base_mass_context_scale_min

        # Friction
        self.friction_mult_context_include = inputs_cfg.friction_mult_context_include
        self.friction_mult_context_scale = inputs_cfg.friction_mult_context_scale
        if self.friction_mult_context_include and self.friction_mult_context_scale:
            if inputs_cfg.friction_mult_context_scale_min is not None:
                self.friction_mult_context_scale_min = inputs_cfg.friction_mult_context_scale_min
            else:
                self.friction_mult_context_scale_min = inputs_cfg.friction_mult_min

            if inputs_cfg.friction_mult_context_scale_max is not None:
                self.friction_mult_context_scale_max = inputs_cfg.friction_mult_context_scale_max
            else:
                self.friction_mult_context_scale_max = inputs_cfg.friction_mult_max

            self.default_friction = 0.8
            self.friction_mult_context_scale_range = (
                self.friction_mult_context_scale_max - self.friction_mult_context_scale_min
            )

        # Action multiple
        self.action_mult_context_include = inputs_cfg.action_mult_context_include
        self.action_mult_context_scale = inputs_cfg.action_mult_context_scale
        if self.action_mult_context_include and self.action_mult_context_scale:
            if inputs_cfg.action_mult_context_scale_min is not None:
                self.action_mult_context_scale_min = inputs_cfg.action_mult_context_scale_min
            else:
                self.action_mult_context_scale_min = inputs_cfg.action_mult_min

            if inputs_cfg.action_mult_context_scale_max is not None:
                self.action_mult_context_scale_max = inputs_cfg.action_mult_context_scale_max
            else:
                self.action_mult_context_scale_max = inputs_cfg.action_mult_max

            self.action_mult_context_scale_range = (
                self.action_mult_context_scale_max - self.action_mult_context_scale_min
            )

        # Joint angle bias
        self.joint_bias_context_include = inputs_cfg.joint_bias_context_include
        self.joint_bias_context_scale = inputs_cfg.joint_bias_context_scale
        if self.joint_bias_context_include and self.joint_bias_context_scale:
            if inputs_cfg.joint_bias_context_scale_min is not None:
                self.joint_bias_context_scale_min = inputs_cfg.joint_bias_context_scale_min
            else:
                self.joint_bias_context_scale_min = inputs_cfg.joint_bias_min

            if inputs_cfg.joint_bias_context_scale_max is not None:
                self.joint_bias_context_scale_max = inputs_cfg.joint_bias_context_scale_max
            else:
                self.joint_bias_context_scale_max = inputs_cfg.joint_bias_max

            self.joint_bias_context_scale_range = self.joint_bias_context_scale_max - self.joint_bias_context_scale_min

        # Motor strength multiple
        self.motor_strength_mult_context_include = inputs_cfg.motor_strength_mult_context_include
        self.motor_strength_mult_context_scale = inputs_cfg.motor_strength_mult_context_scale
        if self.motor_strength_mult_context_include and self.motor_strength_mult_context_scale:
            if inputs_cfg.motor_strength_mult_context_scale_min is not None:
                self.motor_strength_mult_context_scale_min = inputs_cfg.motor_strength_mult_context_scale_min
            else:
                self.motor_strength_mult_context_scale_min = inputs_cfg.motor_strength_mult_min

            if inputs_cfg.motor_strength_mult_context_scale_max is not None:
                self.motor_strength_mult_context_scale_max = inputs_cfg.motor_strength_mult_context_scale_max
            else:
                self.motor_strength_mult_context_scale_max = inputs_cfg.motor_strength_mult_max

            self.motor_strength_mult_context_scale_range = (
                self.motor_strength_mult_context_scale_max - self.motor_strength_mult_context_scale_min
            )

    def _set_context(self):
        """Sets context."""
        self.context = torch.zeros((self.num_envs, 0), dtype=torch.float32, device=self.device)

        # Body mass
        if self.base_mass_context_include:
            term_cfg = self.unwrapped.event_manager.get_term_cfg("add_base_mass")
            asset_cfg = term_cfg.params["asset_cfg"]

            asset = self.unwrapped.scene[asset_cfg.name]
            body_ids = asset_cfg.body_ids
            mass = asset.root_physx_view.get_masses()
            default_mass = asset.data.default_mass
            delta_mass = mass[:, body_ids] - default_mass[:, body_ids]
            delta_mass = delta_mass.to(device=self.device)

            if self.base_mass_context_scale:
                delta_shift_scale = (delta_mass - self.base_mass_context_scale_min) / self.base_mass_context_scale_range
                delta_mass_context = -1 + 2 * delta_shift_scale
            else:
                delta_mass_context = delta_mass

            self.context = torch.cat([self.context, delta_mass_context], dim=-1)

        # Friction
        if self.friction_mult_context_include:
            term_cfg = self.unwrapped.event_manager.get_term_cfg("physics_material")
            asset_cfg = term_cfg.params["asset_cfg"]

            asset = self.unwrapped.scene[asset_cfg.name]
            materials = asset.root_physx_view.get_material_properties()

            # -1 index captures material of a foot
            self.materials = materials[:, -1, :].to(device=self.device)
            # friction: only include single value, since static and dynamic friction are scaled by same factor
            friction = self.materials[:, :1]

            if self.friction_mult_context_include and self.friction_mult_context_scale:
                friction_mult = friction / self.default_friction
                if "wheels" in self.unwrapped.scene["robot"].actuators and hasattr(self.unwrapped, "_gram_friction_mult"):
                    # [go2w] last material shape is not guaranteed to be a wheel; use the sampled multiplier
                    friction_mult = self.unwrapped._gram_friction_mult.to(self.device).unsqueeze(-1)
                friction_shift_scale = (
                    friction_mult - self.friction_mult_context_scale_min
                ) / self.friction_mult_context_scale_range
                friction_context = -1 + 2 * friction_shift_scale
            else:
                friction_context = friction

            if self.friction_mult_context_include:
                self.context = torch.cat([self.context, friction_context], dim=-1)

        # Action multiple
        if self.action_mult_context_include:
            action_scale = self.unwrapped.action_manager.get_term("joint_pos").action_scale.detach()

            if self.action_mult_context_scale:
                action_context_normalized = (
                    action_scale - self.action_mult_context_scale_min
                ) / self.action_mult_context_scale_range
                action_scale_context = -1 + 2 * action_context_normalized
            else:
                action_scale_context = action_scale

            self.context = torch.cat([self.context, action_scale_context], dim=-1)

        # Joint angle bias
        if self.joint_bias_context_include:
            action_shift = self.unwrapped.action_manager.get_term("joint_pos").action_shift.detach()

            if self.joint_bias_context_scale:
                action_shift_context_normalized = (
                    action_shift - self.joint_bias_context_scale_min
                ) / self.joint_bias_context_scale_range
                action_shift_context = -1 + 2 * action_shift_context_normalized
            else:
                action_shift_context = action_shift

            self.context = torch.cat([self.context, action_shift_context], dim=-1)

        # Motor strength multiple
        if self.motor_strength_mult_context_include:
            motor_scale = self.unwrapped.scene["robot"].actuators["base_legs"].get_effort_scale()
            if "wheels" in self.unwrapped.scene["robot"].actuators:
                # [go2w] 12 legs + 4 wheels = 16 motor-strength dims
                wheel_scale = self.unwrapped.scene["robot"].actuators["wheels"].get_effort_scale()
                motor_scale = torch.cat([motor_scale, wheel_scale], dim=-1)

            if self.motor_strength_mult_context_scale:
                motor_context_shift_scale = (
                    motor_scale - self.motor_strength_mult_context_scale_min
                ) / self.motor_strength_mult_context_scale_range
                motor_scale_context = -1 + 2 * motor_context_shift_scale
            else:
                motor_scale_context = motor_scale

            # [innov] optional: hide motor information from the teacher (value-of-identification experiment)
            if os.environ.get("GRAM_HIDE_MOTOR_CONTEXT", "0") == "1":
                motor_scale_context = torch.zeros_like(motor_scale_context)
            self.context = torch.cat([self.context, motor_scale_context], dim=-1)

        self.context_dim = self.context.shape[1]

    def get_context(self) -> torch.Tensor:
        """Returns context."""
        return self.context
