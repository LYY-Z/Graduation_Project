# -*- coding: utf-8 -*-
"""12-11 §7.47 item 3 unit test: c1c_sched.conv_decide / c1c_marks, and patch_c1c.py applies to a COPY of the runner and compiles.
Usage: ut_c1c.py <path to gram_on_policy_runner.py> (only read)"""
import math, os, py_compile, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c1c_sched import c1c_marks, conv_decide

ok = True


def chk(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name)
    ok &= bool(cond)


# loss falling 15 % per 100 it (C1's end-of-run rate) -> continue at k 1000
dl = [10 * 0.85 ** (i / 100) for i in range(1000)]
d = conv_decide(dl, 1000, 1000, 1500, 0.03)
chk("15 %/100 it -> continue", d is not None and not d["end"] and abs(d["drop"] - 0.15) < 0.01)
# flat loss -> end at the first check (k 1000)
d = conv_decide([2.0] * 1000, 1000, 1000, 1500, 0.03)
chk("flat -> end at 1000", d is not None and d["end"] and d["drop"] == 0.0 and d["why"] == "converged")
# 2 %/100 it -> end; 4 %/100 it -> continue
chk("2 % -> end", conv_decide([5 * 0.98 ** (i / 100) for i in range(1200)], 1200, 1000, 1500, 0.03)["end"])
chk("4 % -> continue", not conv_decide([5 * 0.96 ** (i / 100) for i in range(1200)], 1200, 1000, 1500, 0.03)["end"])
# no check between multiples of the window or before the minimum
chk("k 1050 -> no check", conv_decide([1.0] * 1050, 1050, 1000, 1500, 0.03) is None)
chk("k 900 (< min) -> no check", conv_decide([1.0] * 900, 900, 1000, 1500, 0.03) is None)
# cap ends regardless of the drop
d = conv_decide(dl + [10 * 0.85 ** (i / 100) for i in range(1000, 1500)], 1500, 1000, 1500, 0.03)
chk("cap 1500 -> end", d["end"] and d["why"] == "cap")
# exact window arithmetic
d = conv_decide([4.0] * 100 + [3.0] * 100, 200, 200, 1500, 0.03)
chk("window means 4 -> 3: drop 0.25", abs(d["drop"] - 0.25) < 1e-12 and d["prev"] == 4.0 and d["cur"] == 3.0)
# marks
chk("marks n 1200 w 100 rl 1000", c1c_marks(1200, 100, 1000) == {1199: "distill_end", 1799: "rl_half", 2299: "end"})
chk("marks smoke n 4 w 2 rl 4", c1c_marks(4, 2, 4) == {3: "distill_end", 7: "rl_half", 9: "end"})
# patch applies to a copy and the result compiles; original untouched
if len(sys.argv) > 1:
    src = sys.argv[1]; td = tempfile.mkdtemp(); cp = os.path.join(td, "r.py"); shutil.copy(src, cp)
    m0 = open(src, "rb").read()
    res = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_c1c.py"), cp], capture_output=True, text=True)
    chk("patch applies", res.returncode == 0)
    try:
        py_compile.compile(cp, doraise=True); chk("patched runner compiles", True)
    except Exception as ex:
        print(ex); chk("patched runner compiles", False)
    t = open(cp, encoding="utf-8").read()
    chk("4 C1c blocks present", t.count("12-11 S7.47 C1c") == 4)
    chk("original unchanged", open(src, "rb").read() == m0)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
