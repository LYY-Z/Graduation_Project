"""7.23 eval-only modes for screen_eval_v2.py (gram_group). Idempotent; preserves line endings.
  scaledg_<x>_<d> : same as scaled_ but BEFORE step d uses the deployed gram path (alpha), i.e. the same path as plaus_gate
  teacher_act     : student latent, actuator half replaced by the teacher encoding of the TRUE context (healthy motors under load)
  teacher_env     : student latent, env half replaced by the teacher encoding of the true context
  shuffle_act     : student latent, actuator half taken from another env's student latent (mismatch control)
  gateall         : plaus_gate, but when triggered the WHOLE latent is zeroed (= GRAM robust point) instead of the actuator half
"""
import pathlib
p = pathlib.Path("source/screen_eval_v2.py")
raw = p.read_bytes().decode(); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
if 'startswith("scaledg_")' in s:
    raise SystemExit("already patched")
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:60], s.count(old))
    s = s.replace(old, new)
anchor = '            elif mode.startswith("scaled_"):\n'
sub(anchor,
    '            elif mode.startswith("scaledg_"):\n'
    '                _, sx, sd = mode.split("_")\n'
    '                if t < int(sd):\n'
    '                    actions = ac.act_inference(obs, ctx, obs_history, unc, deterministic=True)\n'
    '                else:\n'
    '                    lat_s = ac.history_encoder(obs_history).clone()\n'
    '                    hh = lat_s.shape[-1] // 2\n'
    '                    lat_s[..., hh:] = lat_s[..., hh:] * float(sx)\n'
    '                    ac.update_distribution(obs, lat_s, zero_mask)\n'
    '                    actions = ac.action_mean\n'
    '            elif mode in ("teacher_act", "teacher_env", "shuffle_act"):\n'
    '                lat_s = ac.history_encoder(obs_history).clone()\n'
    '                hh = lat_s.shape[-1] // 2\n'
    '                if mode == "shuffle_act":\n'
    '                    lat_s[..., hh:] = torch.roll(lat_s[..., hh:], shifts=1, dims=0)\n'
    '                else:\n'
    '                    lat_t = ac.encode_context(ctx)\n'
    '                    if mode == "teacher_act":\n'
    '                        lat_s[..., hh:] = lat_t[..., hh:]\n'
    '                    else:\n'
    '                        lat_s[..., :hh] = lat_t[..., :hh]\n'
    '                ac.update_distribution(obs, lat_s, zero_mask)\n'
    '                actions = ac.action_mean\n' + anchor)
sub('            elif mode == "plaus_gate":\n', '            elif mode in ("plaus_gate", "gateall"):\n')
sub('                lat0[..., lat0.shape[-1] // 2:] = 0.0\n',
    '                if mode == "gateall":\n                    lat0[:] = 0.0\n                else:\n                    lat0[..., lat0.shape[-1] // 2:] = 0.0\n')
sub('            if mode in ("plaus_gate", "plaus_soft") and len(reset_ids) > 0:\n',
    '            if mode in ("plaus_gate", "plaus_soft", "gateall") and len(reset_ids) > 0:\n')
sub('        if mode == "plaus_gate":\n            res["gate_frac_alive_steps"]',
    '        if mode in ("plaus_gate", "gateall"):\n            res["gate_frac_alive_steps"]')
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("causal patch applied, crlf =", crlf)
