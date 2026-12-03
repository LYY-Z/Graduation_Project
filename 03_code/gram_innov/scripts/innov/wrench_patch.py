"""Patch screen_eval_v2.py: sustained base wrench (WRENCH env var) + optional replacement history encoder (SCREEN_ENC).
Idempotent; preserves line endings."""
import pathlib
p = pathlib.Path("source/screen_eval_v2.py")
raw = p.read_bytes().decode(); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
if "Wrench(" in s:
    raise SystemExit("already patched")
def sub(old, new):
    global s
    assert s.count(old) == 1, (old[:70], s.count(old))
    s = s.replace(old, new)
sub('    ac = runner.alg.actor_critic\n    dev = runner.device\n',
    '    ac = runner.alg.actor_critic\n    dev = runner.device\n'
    '    enc_path = os.environ.get("SCREEN_ENC", "")\n'
    '    if enc_path:\n'
    '        ac.history_encoder.load_state_dict(torch.load(enc_path, map_location=dev)["state_dict"])\n'
    '        print(f"[SCREEN] history encoder replaced by {enc_path}", flush=True)\n'
    '    from source.wrench_util import Wrench\n'
    '    wrench = Wrench(env, dev)\n')
sub('            obs, rewards, dones, _ = env.step(actions)\n',
    '            wrench.apply()\n            obs, rewards, dones, _ = env.step(actions)\n')
sub('        "params": {k: str(v) for k, v in eval_inputs_dict.items()},\n',
    '        "params": {k: str(v) for k, v in eval_inputs_dict.items()},\n'
    '        "wrench": os.environ.get("WRENCH", ""),\n        "encoder": os.environ.get("SCREEN_ENC", ""),\n')
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("wrench patch applied, crlf =", crlf)
