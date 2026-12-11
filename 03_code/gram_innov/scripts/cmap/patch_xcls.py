# -*- coding: utf-8 -*-
"""12-11 §7.47 E2 patch for code/gram_w/source/ca_eval.py (default off): mode xc (closed-loop identifier, §5.4) for the shared-leg
actor (TCHg15). Before: the shared-leg actor asserted mode full (true context only). With W_XC_LS=1 and mode xc / xcp the shared-leg
actor reads ctx_hat (= the true context with its 16 motor entries replaced by the classifier's decision, exactly as mode xc builds it
for the plain actor's encoder). Unset = unchanged. Usage: patch_xcls.py <ca_eval.py>"""
import sys

A = """                    if getattr(ac, "legshare", False):   # 12-08 S2: shared-leg actor reads the raw context; true info only
                        assert lat_mode == "full", lat_mode
                        ac._ls_ctx = ctx.float()
"""
B = """                    if getattr(ac, "legshare", False):   # 12-08 S2: shared-leg actor reads the raw context; true info only
                        _xcls = os.environ.get("W_XC_LS", "0") == "1" and lat_mode in ("xc", "xcp")   # 12-11 S7.47 E2: estimated context
                        assert lat_mode == "full" or _xcls, lat_mode
                        ac._ls_ctx = (ctx_hat if _xcls else ctx).float()
                        if _xcls and t in (onset - 1, onset + 50):
                            print(f"[CA] E2 W_XC_LS t={t}: shared-leg actor reads the estimated context; entries differing from the true context "
                                  f"{(ctx_hat != ctx).float().mean().item():.4f}", flush=True)
"""

if __name__ == "__main__":
    P = sys.argv[1]; s = open(P, encoding="utf-8").read()
    assert s.count(A) == 1 and "W_XC_LS" not in s, s.count(A)
    open(P, "w", encoding="utf-8").write(s.replace(A, B)); print("patched", P)
