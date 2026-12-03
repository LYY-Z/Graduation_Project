"""Add eval modes scaled_<x>_<d> to screen_eval_v2.py (gram_group): actuator-group latent x factor applied only from
step d on (before d: unscaled = original deployment). Oracle detection with a given latency; isolates the latency
part of the gap between plaus_gate and the fixed-ratio oracle (7.19). Eval only. Preserves line endings."""
import pathlib
p = pathlib.Path("source/screen_eval_v2.py")
raw = p.read_bytes().decode(); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
old = '            elif mode.startswith("scaleact_"):\n'
assert s.count(old) == 1
if "startswith(\"scaled_\")" in s:
    raise SystemExit("already patched")
new = (
    '            elif mode.startswith("scaled_"):\n'
    '                _, sx, sd = mode.split("_")\n'
    '                lat_s = ac.history_encoder(obs_history).clone()\n'
    '                hh = lat_s.shape[-1] // 2\n'
    '                if t >= int(sd):\n'
    '                    lat_s[..., hh:] = lat_s[..., hh:] * float(sx)\n'
    '                ac.update_distribution(obs, lat_s, zero_mask)\n'
    '                actions = ac.action_mean\n'
) + old
s = s.replace(old, new)
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("delay patch applied, crlf =", crlf)
