"""12-10 §7.29 gate / rule for chain729_run.sh. The upright definition is NOT re-derived: pr() and the B2 class list C are taken
verbatim from ca_tch.py (ast extraction; ca_tch.py runs its readout at import, so it cannot be imported). upright = surv * up998 > 0.5
(normal eval rule); groups = fgrp in W_DMASK order (FL, FR, RL, RR for the D720 jobs).
Usage:
  chain729_gate.py leg <npz> <expected W_DMASK first group> <leg index>   -> upright share of that leg group
  chain729_gate.py gate <npz> <phs100 FL value> <abs threshold> <margin>  -> FL upright, PASS / MISS (FL >= abs and >= phs + margin)
  chain729_gate.py rule <results dir> <groups_B2.json> <key> [<key> ...]  -> §7.29 rule on front-leg upright (case b, a) + B2 3 / 4 dead"""
import ast, json, os, sys
import numpy as np

SC = os.path.dirname(os.path.abspath(__file__))
_ns = {"np": np, "os": os}
for _n in ast.parse(open(os.path.join(SC, "ca_tch.py")).read()).body:
    if (isinstance(_n, ast.FunctionDef) and _n.name == "pr") or \
       (isinstance(_n, ast.Assign) and any(getattr(t, "id", None) == "C" for t in _n.targets)):
        exec(compile(ast.Module([_n], []), "ca_tch.py", "exec"), _ns)
pr, C = _ns["pr"], _ns["C"]


def leg(npz, first, L):
    js = json.load(open(npz[:-4] + ".json"))["cmap_env"]
    g0 = js["W_DMASK"].split(":", 1)[1].split(";")[0]
    assert g0 == first, ("unexpected W_DMASK first group", g0, first)
    d = np.load(npz); up, _, _ = pr(d)
    return float(up[d["fgrp"] == L].mean())


def ld(rd, key, s):   # same lookup order as ca_tch.ld
    for f in (f"{key}_{s}", f"{s}_{key}"):
        p = os.path.join(rd, f + ".npz")
        if os.path.exists(p):
            return np.load(p)
    return None


def front(d):
    up, _, _ = pr(d); g = d["fgrp"]
    return float(np.mean([up[g == L].mean() for L in (0, 1)]))


def b2(d, gcls):
    up, _, _ = pr(d); g = gcls[d["fgrp"]]; cl = dict(C)
    return float(up[np.isin(g, cl["3 dead"])].mean()), float(up[np.isin(g, cl["4 dead"])].mean())


if __name__ == "__main__":
    m = sys.argv[1]
    if m == "leg":
        print(f"{leg(sys.argv[2], sys.argv[3], int(sys.argv[4])):.4f}")
    elif m == "gate":
        v = leg(sys.argv[2], "4+8", 0); ph, ab, mg = map(float, sys.argv[3:6])
        print(f"FL_upright {v:.4f} need >= {ab} and >= {ph} + {mg} = {ph + mg:.3f} -> {'PASS' if v >= ab and v >= ph + mg - 1e-9 else 'MISS'}")
    elif m == "rule":
        rd, gcls, keys = sys.argv[2], np.array(json.load(open(sys.argv[3]))["class"]), sys.argv[4:]
        ok = True; out = []
        for k in keys:
            db, da, dd = ld(rd, k, "D720b"), ld(rd, k, "D720a"), ld(rd, k, "B2")
            if db is None or da is None or dd is None:
                out.append(f"{k}: missing"); ok = False; continue
            fb, fa = front(db), front(da); t3, t4 = b2(dd, gcls)
            amin = float(os.environ.get("RULE_AMIN", "0.80"))   # 12-10: single-teacher fallback uses 0.626 (= PHS100 0.656 - 0.03)
            c = fb >= 0.90 and fa >= amin and t3 >= 0.774 - 0.03 and t4 >= 0.623 - 0.03
            ok &= c
            out.append(f"{k}: front b {fb:.3f} (>=0.90) a {fa:.3f} (>={amin:.3f}) B2 3dead {t3:.3f} (>=0.744) 4dead {t4:.3f} (>=0.593) {'ok' if c else 'no'}")
        print(" | ".join(out) + f" -> {'REMOVES_DAMAGE' if ok else 'NOT_SHOWN'}")
