"""12-13 coordinator-approved: W_P0_MAVG_DEP=1 (default off). In ca_eval's main branch, the mirror-averaged actor (GRAM_MIRROR_AVG) reads the
estimated context ctx_hat in P0 dep mode (same rule as the legshare branch's (P0 and lat_mode == "dep")); off -> code path unchanged."""
import shutil
F = "/data3/robotic_dog/lyy_ws/gram_innov/code/gram_w/source/ca_eval.py"
s = open(F).read()
old = '''                    if getattr(ac, "mirror_avg", False):   # 12-09 S7.23: averaged actor needs the raw context; true info only
                        assert lat_mode == "full", lat_mode
                        ac._ma_ctx = ctx.float(); ac._ma_fromctx = True
'''
new = '''                    if getattr(ac, "mirror_avg", False):   # 12-09 S7.23: averaged actor needs the raw context; true info only
                        _madep = os.environ.get("W_P0_MAVG_DEP", "0") == "1" and P0 and lat_mode == "dep"   # 12-13: deployable (estimated) context, as legshare
                        assert lat_mode == "full" or _madep, lat_mode
                        ac._ma_ctx = (ctx_hat if _madep else ctx).float(); ac._ma_fromctx = True
                        if _madep and t in (onset - 1, onset + 50):
                            print(f"[CA] W_P0_MAVG_DEP t={t}: mirror-averaged actor reads the deployable context; entries differing from the true context "
                                  f"{(ctx_hat != ctx).float().mean().item():.4f}", flush=True)
'''
assert s.count(old) == 1
shutil.copy(F, F + ".bak_20261213mavgdep")
open(F, "w").write(s.replace(old, new)); print("patched")
