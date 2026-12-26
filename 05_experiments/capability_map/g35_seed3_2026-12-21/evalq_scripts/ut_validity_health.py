# forged-events test of validity.judge / scan branches (M5). rob_none is monkeypatched (fixed numbers) -> no evaluation result is read.  # 运行前需自行设置：把占位符 /path/to/ws 换成自己的值
import os, sys, tempfile, importlib.util
sys.argv = ["x", "selftest"]
spec = importlib.util.spec_from_file_location("validity", sys.argv[0] if False else "/path/to/ws/gram_innov/tmp/g35/validity/validity.py"); v = importlib.util.module_from_spec(spec); spec.loader.exec_module(v)
T = tempfile.mkdtemp(); os.makedirs(T + "/runs/_console"); os.chdir(T)
v.G = T; v.rob_none = lambda K: (0.97, 4000); v.OLD_PHC = {"go2w_r18phc_s1": "A", "go2w_r18phc_s2": "B"}
v.rows = lambda: [dict(run="go2w_r18phc_s1", net="phc"), dict(run="go2w_r18phc_s2", net="phc"), dict(run="fake", net="phc")]
LOG = T + "/LOG.txt"; open(LOG, "w").write("")
def mk(events, consolelines=("[CLIPFIX] a", "[GRADNORM] b")):
    open(T + "/events.txt", "w").write("\n".join(events) + "\n"); open(T + "/runs/_console/fake.log", "w").write("\n".join(consolelines) + "\n")
ok3 = ["2026 HEALTH fake 500 ok: x", "2026 HEALTH fake 1000 ok: y", "2026 HEALTH fake 2500 ok: z"]
res = {}
mk(ok3); res["A all three lines ok"] = v.judge("fake", "K", LOG)
mk([ok3[0], "2026 HEALTH fake 1000 FAIL: episode length low", ok3[2]]); res["B one explicit fail line"] = v.judge("fake", "K", LOG)
mk([ok3[0], ok3[2]]); res["C one line missing"] = v.judge("fake", "K", LOG)
mk([]); res["D no HEALTH line at all"] = v.judge("fake", "K", LOG)
mk(ok3, ("[CLIPFIX] a",)); res["E console log lacks [GRADNORM]"] = v.judge("fake", "K", LOG)
mk(ok3, ("[CLIPFIX] a", "[GRADNORM] b", "Traceback (most recent call last)")); res["F Traceback in console log"] = v.judge("fake", "K", LOG)
exp = {"A": "=> VALID", "B": "INVALID (HEALTH)", "C": "PENDING_MANUAL", "D": "PENDING_MANUAL", "E": "PENDING_MANUAL", "F": "INVALID (HEALTH)"}
bad = 0
for k, t in res.items():
    e = exp[k[0]]; good = t.startswith(("PENDING_MANUAL",)) if e == "PENDING_MANUAL" else (e in t); bad += (not good)
    print(("PASS " if good else "FAIL ") + k + " -> " + t[:t.index(" key=")] + (" | " + t[t.index("HEALTH="):t.index("HEALTH=") + 140] if "HEALTH=" in t else ""))
# scan-level: a PENDING_MANUAL is written once, never turns into a VERDICT by itself
v.LOG = LOG; v.BL = ["b"]; v.complete = lambda K: (True, ""); v.failed = lambda K: []
os.makedirs("results/ca", exist_ok=True); open("results/ca/G1W_Kfake_b.npz", "w").write("x")
v.rows = lambda: [dict(run="fake", net="phc", K="Kfake", key="K", rp=10000, seed=3, iters=1, rows=0)]
mk([ok3[0]]); v.scan(); v.scan(); v.scan()
L = open(LOG).read().splitlines(); print(len(L), "log lines after 3 scans (expect 1 PENDING_MANUAL):", [l.split()[1] for l in L])
bad += (len(L) != 1 or "PENDING_MANUAL" not in L[0])
print("ALL PASS" if not bad else "FAILURES: %d" % bad)
