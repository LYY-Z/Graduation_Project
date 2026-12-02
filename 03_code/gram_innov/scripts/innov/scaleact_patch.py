"""Add modes scaleact_<x> to screen_eval_v2.py (gram_group worktree): student latent (pre-alpha),
actuator-group half multiplied by a fixed factor x (graded-trust oracle sweep, 7.16). Run from code/gram_group."""
import pathlib

p = pathlib.Path("source/screen_eval_v2.py")
s = p.read_text()
old = '            elif mode in ("zero_env", "zero_act", "student_raw"):\n'
assert s.count(old) == 1
new = (
    '            elif mode.startswith("scaleact_"):\n'
    '                lat_s = ac.history_encoder(obs_history).clone()\n'
    '                hh = lat_s.shape[-1] // 2\n'
    '                lat_s[..., hh:] = lat_s[..., hh:] * float(mode.split("_", 1)[1])\n'
    '                ac.update_distribution(obs, lat_s, zero_mask)\n'
    '                actions = ac.action_mean\n'
    + old
)
p.write_text(s.replace(old, new))
print("patched")
