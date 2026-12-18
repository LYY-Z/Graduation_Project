"""unit test for patch_plrdist.py: run plr_report of the patched FaultFamily on a stub (switch off: no [PLR-DIST]; on: the line, values)."""
import io, os, re, sys, types, contextlib
import numpy as np
src = open(sys.argv[1]).read()
m = re.search(r"\n    def plr_report\(self, it\):\n(.*?)\n    def ", src, re.S); body = "def plr_report(self, it):\n" + "\n".join(l[4:] for l in m.group(1).split("\n"))
g = {"np": np, "os": os}; exec(body, g)
def stub():
    p = types.SimpleNamespace(n=6, n_draw=np.array([1, 2, 3, 4, 0, 0]), n_replay=5, n_new=5, scores=np.array([.1, .2, .3, .4, .5, 9.]), unseen=np.array([0, 0, 0, 0, 0, 1.]))
    return types.SimpleNamespace(plr=p, plr_cls=np.array([1, 2, 3, 4, 5, 4]), plr_names=list("abcdef"), plr_nscored=3, plr_nf=[1, 3])
ok = True
for on in ("0", "1"):
    os.environ["GRAM_PLR_LOGDIST"] = on; f = io.StringIO()
    with contextlib.redirect_stdout(f): g["plr_report"](stub(), 100)
    out = f.getvalue(); has = "[PLR-DIST]" in out
    ok &= has == (on == "1") and "[PLR] it 100" in out
    if on == "1":
        ok &= "0.1000/0.2000/0.3000/0.4000/0.5000" in out and "/0.3000/" in out.split("p10/p50/p90 ")[1]   # unseen 9.0 excluded; median .3
    print(on, out.strip()[-160:])
print("ALL PASS" if ok else "FAIL")
