"""12-10 S7.41 (1): ca_eval switch W_SWAP_CK=<checkpoint B> (default off). Mode 'full' only: the job's model (A) acts while the
context shows no dead actuator; from the first step whose context shows a dead actuator, policy B acts (per env: B whenever the
context shows a dead actuator). B gets its own obs normaliser (also inside a shared-leg / mirror-averaged actor) and the same raw
obs / context. Reuses the W_SWITCH_CK loader (deep copy of A's actor-critic + B's state dict). Also fixes, for both switches,
the normaliser reference held inside shared-leg / mirror-averaged actors (previously still A's). Backup .bak_1210swap, atomic.
Usage: patch_swap.py <ca_eval.py>"""
import os
import shutil
import sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert "S7.41" not in s
reps = [
    ("    if os.environ.get(\"W_SWITCH_CK\"):\n        import copy\n        sd2 = torch.load(os.environ[\"W_SWITCH_CK\"], map_location=dev, weights_only=False)\n",
     "    SWAP = os.environ.get(\"W_SWAP_CK\", \"\")   # 12-10 S7.41 (default off)\n"
     "    assert not (SWAP and os.environ.get(\"W_SWITCH_CK\")), \"W_SWAP_CK and W_SWITCH_CK are exclusive\"\n"
     "    if os.environ.get(\"W_SWITCH_CK\") or SWAP:\n        import copy\n"
     "        sd2 = torch.load(os.environ.get(\"W_SWITCH_CK\") or SWAP, map_location=dev, weights_only=False)\n"),
    ("        norm2.eval()\n        print(\"[CA] switch policy loaded:\", os.environ[\"W_SWITCH_CK\"],",
     "        norm2.eval()\n"
     "        if getattr(ac2, \"legshare\", False):   # 12-10 S7.41: the shared-leg actor de-normalises with its own normaliser\n"
     "            ac2.actor._norm[0] = norm2\n"
     "        if getattr(ac2, \"mirror_avg\", False):\n"
     "            ac2._ma_norm[0] = norm2\n"
     "        print(\"[CA] switch policy loaded:\", os.environ.get(\"W_SWITCH_CK\") or SWAP,"),
    ("                # 12-07 EXP-I: W_DUMP=<path.npz> -> first mode only, steps [onset - W_DUMP_PRE, onset + W_DUMP_POST): raw policy\n",
     "                if SWAP:   # 12-10 S7.41: policy B wherever the context shows a dead actuator\n"
     "                    assert lat_mode == \"full\", lat_mode\n"
     "                    if getattr(ac2, \"legshare\", False):\n"
     "                        ac2._ls_ctx = ctx.float()\n"
     "                    if getattr(ac2, \"mirror_avg\", False):\n"
     "                        ac2._ma_ctx = ctx.float(); ac2._ma_fromctx = True\n"
     "                    ac2.update_distribution(norm2(obs_raw).to(dev), ac2.encode_context(ctx), rmask)\n"
     "                    a2s_ = ac2.action_mean.clone()\n"
     "                    dnow_ = (ctx[:, -nact:] < -1.5).any(-1)\n"
     "                    if mode == modes[0] and t in (1, onset - 1, onset, onset + 1, onset + 50):\n"
     "                        print(f\"[SWAP] t={t}: envs on B {int(dnow_.sum())}/{n} | |a_A - a_B| mean {(a - a2s_).abs().mean().item():.4f}\", flush=True)\n"
     "                    a = torch.where(dnow_[:, None], a2s_, a)\n"
     "                # 12-07 EXP-I: W_DUMP=<path.npz> -> first mode only, steps [onset - W_DUMP_PRE, onset + W_DUMP_POST): raw policy\n"),
]
for a, b in reps:
    assert s.count(a) == 1, (a[:80], s.count(a))
    s = s.replace(a, b)
shutil.copy(p, p + ".bak_1210swap")
open(p + ".swtmp", "w", encoding="utf-8", newline="\n").write(s)
shutil.copymode(p, p + ".swtmp"); os.replace(p + ".swtmp", p)
print("patched", p)
