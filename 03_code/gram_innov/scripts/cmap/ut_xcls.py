# -*- coding: utf-8 -*-
"""12-11 §7.47 E2 unit test for patch_xcls.py: applies to a COPY of ca_eval.py, compiles, the new branch is gated by W_XC_LS and
only for modes xc / xcp, and without the switch the assert is the old one (mode full only). Usage: ut_xcls.py <ca_eval.py>"""
import os, py_compile, shutil, subprocess, sys, tempfile

ok = True


def chk(n, c):
    global ok
    print(("PASS " if c else "FAIL ") + n); ok &= bool(c)


src = sys.argv[1]; m0 = open(src, "rb").read()
td = tempfile.mkdtemp(); cp = os.path.join(td, "ca_eval.py"); shutil.copy(src, cp)
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_xcls.py"), cp], capture_output=True, text=True)
chk("patch applies", r.returncode == 0)
try:
    py_compile.compile(cp, doraise=True); chk("compiles", True)
except Exception as ex:
    print(ex); chk("compiles", False)
t = open(cp, encoding="utf-8").read()
chk("gated by W_XC_LS and modes xc / xcp", 'os.environ.get("W_XC_LS", "0") == "1" and lat_mode in ("xc", "xcp")' in t)
# the gate logic itself, evaluated exactly as written
for env, lm, want_ok, want_hat in ((None, "full", True, False), (None, "xc", False, None), ("1", "xc", True, True), ("1", "xcp", True, True),
                                   ("1", "full", True, False), ("1", "gram", False, None)):
    _xcls = (env or "0") == "1" and lm in ("xc", "xcp")
    okk = lm == "full" or _xcls
    chk(f"W_XC_LS={env} mode {lm}: allowed {okk}, estimated ctx {_xcls if okk else None}", okk == want_ok and (not okk or _xcls == want_hat))
chk("original unchanged", open(src, "rb").read() == m0)
print("ALL PASS" if ok else "SOME FAILED")
sys.exit(0 if ok else 1)
