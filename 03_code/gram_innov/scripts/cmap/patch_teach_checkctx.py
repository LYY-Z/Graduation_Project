# 12-12 P1-1 smoke: default-off GRAM_TEACH_CHECKCTX=1 -> on the first guided minibatch print what context the teacher loss receives
# (actor context passed to TeachLoss vs the critic's true context): width and the largest per-dim batch std of the non-motor dims.
# Deployable input sets mass / friction / joint-bias dims to a nominal constant -> std 0 in what the teacher reads; the true context varies.
import sys, shutil
F = sys.argv[1]; s = open(F).read()
A = '''                _tlv = _TL.loss(mu_batch, obs_batch, context_batch, obs_history_batch, robust_masks_batch)
                if _TL.first:
'''
assert s.count(A) == 1 and "GRAM_TEACH_CHECKCTX" not in s
B = A + '''                    if os.environ.get("GRAM_TEACH_CHECKCTX", "0") == "1":   # 12-12 P1-1 smoke (default off)
                        _cd = context_batch[:, :-16]; _cc = ctx_c_batch[:, :-16]
                        _hm = context_batch[:, -16:] >= -1.5
                        print(f"[TEACH-CTX] TeachLoss context width {context_batch.shape[-1]} (critic context width {ctx_c_batch.shape[-1]}, same object "
                              f"{ctx_c_batch is context_batch}); max batch std of non-motor dims: teacher input {_cd.std(0).max().item():.3e}, "
                              f"critic true {_cc.std(0).max().item():.3e}; healthy-motor dims distinct values in teacher input "
                              f"{torch.unique(context_batch[:, -16:][_hm]).numel()}", flush=True)
'''
shutil.copy(F, F + ".bak_20261212cc")
open(F, "w").write(s.replace(A, B)); print("patched", F)
