"""Go2-W port patches for the GRAM custom env (go2w branch). Run from the repo root.
Every change keeps the Go2 task's behaviour identical (new options default off / only used for Go2-W)."""
import pathlib


def sub(path, old, new, count=1):
    p = pathlib.Path(path)
    s = p.read_text()
    assert s.count(old) == count, f"{path}: anchor found {s.count(old)} times: {old[:60]!r}"
    p.write_text(s.replace(old, new))


U = "source/envs/envs_utils.py"
# 1) hip scale by joint name (Go2-W leg order is per-leg in the URDF; original assumes first 4 = hips)
sub(U,
    "        scale_vec[:, :4] *= self.cfg.hip_scale_mult\n",
    "        if self.cfg.hip_by_name:\n"
    "            # [go2w] select hips by name instead of assuming the first 4 entries are hips\n"
    "            hip_ids = [i for i, name in enumerate(self._joint_names) if \"hip\" in name]\n"
    "            scale_vec[:, hip_ids] *= self.cfg.hip_scale_mult\n"
    "        else:\n"
    "            scale_vec[:, :4] *= self.cfg.hip_scale_mult\n")
sub(U,
    "    hip_scale_mult: float = 1.0\n",
    "    hip_scale_mult: float = 1.0\n    hip_by_name: bool = False\n")
# 2) joint limits indexed by the action's joints (Go2-W: action covers 12 of 16 joints)
sub(U,
    "        self.joint_pos_max = self._asset.data.default_joint_limits[..., 1]\n",
    "        self.joint_pos_max = self._asset.data.default_joint_limits[..., 1]\n"
    "        if not isinstance(self._joint_ids, slice):\n"
    "            # [go2w] action term covers a subset of the articulation joints\n"
    "            self.joint_pos_min = self.joint_pos_min[:, self._joint_ids]\n"
    "            self.joint_pos_max = self.joint_pos_max[:, self._joint_ids]\n")
# 3) remember the sampled friction multiplier (context reads it for Go2-W instead of "last shape")
sub(U,
    "    # apply to simulation\n    asset.root_physx_view.set_material_properties(materials, env_ids)\n",
    "    # apply to simulation\n    asset.root_physx_view.set_material_properties(materials, env_ids)\n"
    "    # [go2w] keep the sampled multiplier for the context wrapper\n"
    "    env._gram_friction_mult = friction_mult.clone()\n")
# 4) one fault choice shared by all actuator groups (legs 0-11, wheels 12-15)
sub(U,
    "            mask_indices = np.random.choice(len(self.cfg.motor_fault_indices), self._effort_scale.shape[0])\n"
    "            motor_fault_mask = motor_fault_mask_options[mask_indices]\n",
    "            mask_indices = np.random.choice(len(self.cfg.motor_fault_indices), self._effort_scale.shape[0])\n"
    "            motor_fault_mask = motor_fault_mask_options[mask_indices]\n"
    "            if self.cfg.fault_global_dim is not None:\n"
    "                # [go2w] indices refer to all actuators (legs then wheels); draw once, share across groups\n"
    "                n_opt = len(self.cfg.motor_fault_indices)\n"
    "                options = np.ones((n_opt, self.cfg.fault_global_dim))\n"
    "                for row_idx, idx in enumerate(self.cfg.motor_fault_indices):\n"
    "                    if not (idx == [-1]):\n"
    "                        options[row_idx, idx] = 0.0\n"
    "                key = (self._effort_scale.shape[0], str(self.cfg.motor_fault_indices))\n"
    "                if key not in _GLOBAL_FAULT_CHOICE:\n"
    "                    _GLOBAL_FAULT_CHOICE[key] = np.random.choice(n_opt, self._effort_scale.shape[0])\n"
    "                full = options[_GLOBAL_FAULT_CHOICE[key]]\n"
    "                off = self.cfg.fault_index_offset\n"
    "                motor_fault_mask = full[:, off : off + self._effort_scale.shape[-1]]\n")
sub(U,
    "            for row_idx, action_idx in enumerate(self.cfg.motor_fault_indices):\n"
    "                if not (action_idx == [-1]):\n"
    "                    motor_fault_mask_options[row_idx, action_idx] = 0.0\n",
    "            for row_idx, action_idx in enumerate(self.cfg.motor_fault_indices):\n"
    "                if (not (action_idx == [-1])) and self.cfg.fault_global_dim is None:\n"
    "                    motor_fault_mask_options[row_idx, action_idx] = 0.0\n")
sub(U,
    "    motor_fault_indices: list = None\n",
    "    motor_fault_indices: list = None\n    fault_global_dim: int = None\n    fault_index_offset: int = 0\n")
sub(U,
    "class ScaledDCMotor(DCMotor):\n",
    "_GLOBAL_FAULT_CHOICE = {}  # [go2w] shared fault draw across actuator groups\n\n\nclass ScaledDCMotor(DCMotor):\n")
# 5) crouch-pose reset that works for any joint set (by name)
p = pathlib.Path(U)
s = p.read_text()
s += '''

# ------------------------------------------------------------------------------#


def reset_joints_train_by_name(
    env: ManagerBasedEnv,
    env_ids: torch.Tensor,
    stand_range: tuple[float, float],
    position_delta_range: tuple[float, float],
    asset_cfg: SceneEntityCfg = SceneEntityCfg("robot"),
):
    """[go2w] Same as reset_joints_train, but builds the crouch pose from joint names (legs only; wheels keep default)."""
    asset: Articulation = env.scene[asset_cfg.name]
    default_joint_pos = asset.data.default_joint_pos[env_ids].clone()
    joint_vel = asset.data.default_joint_vel[env_ids].clone()

    down = default_joint_pos[:1].clone()
    leg_mask = torch.zeros_like(down)
    for i, name in enumerate(asset.joint_names):
        if "hip" in name:
            down[0, i] = 0.10 if "L_" in name else -0.10
            leg_mask[0, i] = 1.0
        elif "thigh" in name:
            down[0, i] = 1.36
            leg_mask[0, i] = 1.0
        elif "calf" in name:
            down[0, i] = -2.65
            leg_mask[0, i] = 1.0

    low, high = stand_range
    stand_weight = torch.rand(*(default_joint_pos.shape[0], 1), device=default_joint_pos.device) * (high - low) + low
    low, high = position_delta_range
    add_joint_pos = torch.rand(*default_joint_pos.shape, device=default_joint_pos.device) * (high - low) + low

    joint_pos = down + stand_weight * (default_joint_pos - down)
    joint_pos += add_joint_pos * leg_mask

    joint_pos_limits = asset.data.soft_joint_pos_limits[env_ids]
    joint_pos = joint_pos.clamp_(joint_pos_limits[..., 0], joint_pos_limits[..., 1])
    joint_vel_limits = asset.data.soft_joint_vel_limits[env_ids]
    joint_vel = joint_vel.clamp_(-joint_vel_limits, joint_vel_limits)
    asset.write_joint_state_to_sim(joint_pos, joint_vel, env_ids=env_ids)
'''
p.write_text(s)

W = "source/envs/context_env_wrapper.py"
sub(W,
    "                friction_mult = friction / self.default_friction\n",
    "                friction_mult = friction / self.default_friction\n"
    "                if \"wheels\" in self.unwrapped.scene[\"robot\"].actuators and hasattr(self.unwrapped, \"_gram_friction_mult\"):\n"
    "                    # [go2w] last material shape is not guaranteed to be a wheel; use the sampled multiplier\n"
    "                    friction_mult = self.unwrapped._gram_friction_mult.to(self.device).unsqueeze(-1)\n")
sub(W,
    "            motor_scale = self.unwrapped.scene[\"robot\"].actuators[\"base_legs\"].get_effort_scale()\n",
    "            motor_scale = self.unwrapped.scene[\"robot\"].actuators[\"base_legs\"].get_effort_scale()\n"
    "            if \"wheels\" in self.unwrapped.scene[\"robot\"].actuators:\n"
    "                # [go2w] 12 legs + 4 wheels = 16 motor-strength dims\n"
    "                wheel_scale = self.unwrapped.scene[\"robot\"].actuators[\"wheels\"].get_effort_scale()\n"
    "                motor_scale = torch.cat([motor_scale, wheel_scale], dim=-1)\n")

E = "source/envs/unitree_go2_custom_env.py"
sub(E, "    display_resolution,\n    **kwargs\n):", "    display_resolution,\n    robot_variant=\"go2\",\n    **kwargs\n):")
sub(E, "            self.experiment_name = \"unitree_go2_custom\"\n",
    "            self.experiment_name = \"unitree_go2w_custom\" if robot_variant == \"go2w\" else \"unitree_go2_custom\"\n")
sub(E, "            if task == \"Isaac-Velocity-Custom-Unitree-Go2-v0\":\n",
    "            if task in (\"Isaac-Velocity-Custom-Unitree-Go2-v0\", \"Isaac-Velocity-Custom-Unitree-Go2W-v0\"):\n")
sub(E, "            # Eval mode\n            if eval_mode:\n",
    "            # [go2w] wheel-legged variant: swap robot, actuators, actions, obs and a few rewards\n"
    "            if robot_variant == \"go2w\":\n"
    "                from source.envs.go2w_assets import apply_go2w_overrides\n\n"
    "                apply_go2w_overrides(\n"
    "                    self,\n"
    "                    activate_self_collisions=activate_self_collisions,\n"
    "                    motor_Kp=motor_Kp,\n"
    "                    motor_Kd=motor_Kd,\n"
    "                    motor_strength_mult_min=motor_strength_mult_min,\n"
    "                    motor_strength_mult_max=motor_strength_mult_max,\n"
    "                    motor_fault_indices=motor_fault_indices,\n"
    "                    hip_scale_mult=hip_scale_mult,\n"
    "                    action_mult_indices=action_mult_indices,\n"
    "                    action_mult_min=action_mult_min,\n"
    "                    action_mult_max=action_mult_max,\n"
    "                    action_mult_count=action_mult_count,\n"
    "                    joint_bias_min=joint_bias_min,\n"
    "                    joint_bias_max=joint_bias_max,\n"
    "                    joint_pos_clamp=joint_pos_clamp,\n"
    "                    eval_mode=eval_mode,\n"
    "                )\n\n"
    "            # Eval mode\n            if eval_mode:\n")

I = "source/envs/__init__.py"
sub(I, "    \"Isaac-Velocity-Custom-Unitree-Go2-v0\",\n]",
    "    \"Isaac-Velocity-Custom-Unitree-Go2-v0\",\n    \"Isaac-Velocity-Custom-Unitree-Go2W-v0\",  # [go2w]\n]")
sub(I, "        create_unitree_go2_custom_env(task, **kwargs)\n",
    "        create_unitree_go2_custom_env(task, robot_variant=(\"go2w\" if \"Go2W\" in task else \"go2\"), **kwargs)\n")
print("patched")
