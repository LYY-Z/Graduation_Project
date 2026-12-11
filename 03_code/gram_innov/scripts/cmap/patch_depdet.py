# 12-12 D1 / branch B: ca_eval.py switch W_P0_DEPDET=1 (default off; needs W_P0=1): the detector modes (det / detv / deto /
# deto:D / fa) start from the deployable input (p0_eval.deploy_context: mass, friction, joint bias nominal) instead of the
# true context; their 16 motor entries are then written by the detector exactly as before. Insert-only patch.
# Usage: python patch_depdet.py <ca_eval.py>   (backup <ca_eval.py>.bak_1212depdet; temp file + rename)
import os, shutil, sys

p = sys.argv[1]
s = open(p, encoding="utf-8").read()
assert "W_P0_DEPDET" not in s, "already patched"
A1 = '    PASSIVE = [float(x) for x in E("W_P0_PASSIVE", "").split(",")] if (P0 and E("W_P0_PASSIVE", "")) else None'
i = s.index(A1); j = s.index("\n", i) + 1
assert s.count(A1) == 1
B1 = '    DEPDET = P0 and E("W_P0_DEPDET", "0") == "1"   # 12-12 D1 W_P0_DEPDET: detector modes start from the deployable input\n'
A2 = '                    cm_ = ctx[:, -nact:]\n                    ctx_hat = ctx.clone()\n'
assert s.count(A2) == 1, s.count(A2)
B2 = ('                    if DEPDET:   # 12-12 D1 W_P0_DEPDET: start from the deployable input (mass / friction / joint bias nominal)\n'
      '                        ctx_hat = deploy_context(env, ctx, nact)\n'
      '                        if t == 0:\n'
      '                            print(f"[P0] W_P0_DEPDET {mode}: ctx_hat non-motor entries env 0 {[round(x, 3) for x in ctx_hat[0, :3].tolist()]}, "\n'
      '                                  f"spread over envs {(ctx_hat[:, :-nact] - ctx_hat[:1, :-nact]).abs().max().item():.1e}; true spread "\n'
      '                                  f"{(ctx[:, :-nact] - ctx[:1, :-nact]).abs().max().item():.3f}", flush=True)\n')
s2 = s[:j] + B1 + s[j:]
s2 = s2.replace(A2, A2 + B2)
shutil.copy2(p, p + ".bak_1212depdet")
t = p + ".tmp_depdet"
open(t, "w", encoding="utf-8").write(s2)
os.replace(t, p)
print("patched", p)
