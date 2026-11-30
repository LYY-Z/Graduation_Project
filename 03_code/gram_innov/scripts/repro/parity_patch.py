"""Restore Isaac Lab v1.0 (paper) defaults that changed in Isaac Lab 2.3.2. Run from the gram repo root."""
import pathlib

p = pathlib.Path("source/envs/unitree_go2_custom_env.py")
s = p.read_text()
old = '            self.events.add_base_mass.params["mass_distribution_params"] = (base_mass_min, base_mass_max)\n'
assert s.count(old) == 1, "anchor 1 not unique"
new = old + (
    "            # [v1.0 parity] Isaac Lab >=2.x rescales body inertia with added mass by default; v1.0 (paper) did not.\n"
    '            self.events.add_base_mass.params["recompute_inertia"] = False\n'
    "            # [v1.0 parity] PhysX stabilization defaulted to True in Isaac Lab v1.0, False in 2.x.\n"
    "            self.sim.physx.enable_stabilization = True\n"
)
p.write_text(s.replace(old, new))

p = pathlib.Path("source/envs/envs_utils.py")
s = p.read_text()
old = "        scaled_effort = self._effort_scale * effort\n        return super()._clip_effort(scaled_effort)\n"
assert s.count(old) == 1, "anchor 2 not unique"
new = (
    "        scaled_effort = self._effort_scale * effort\n"
    "        # [v1.0 parity] Isaac Lab v1.0 DC motor saturation: torque bounds clipped at zero (two-quadrant).\n"
    "        # Isaac Lab >=2.x uses a four-quadrant curve; both are identical for |joint_vel| <= velocity_limit.\n"
    "        max_effort = self._saturation_effort * (1.0 - self._joint_vel / self.velocity_limit)\n"
    "        max_effort = torch.clip(max_effort, min=self._zeros_effort, max=self.effort_limit)\n"
    "        min_effort = self._saturation_effort * (-1.0 - self._joint_vel / self.velocity_limit)\n"
    "        min_effort = torch.clip(min_effort, min=-self.effort_limit, max=self._zeros_effort)\n"
    "        return torch.clip(scaled_effort, min=min_effort, max=max_effort)\n"
)
p.write_text(s.replace(old, new))
print("patched")
