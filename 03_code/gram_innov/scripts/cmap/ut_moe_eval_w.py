"""12-13 S7.70 unit test for make_moe_eval_w.py (run from gram_innov with the lyy_gram_smoke_py311 python). Checks:
 1. --par-only applied to ca_eval.py.bak_1211xcls gives a file byte-identical to moe_ws/moe_ft/moe_eval.py (the script that
    produced the old MOE200_* numbers) -> PAR_REPS are the old replacement points, unchanged;
 2. the generated source/ca_eval_moe.py is purely ADDITIVE over the current ca_eval.py: no line of ca_eval.py is deleted,
    a changed line only gets text appended (the xc_buf line); so with the MoE off it is ca_eval.py;
 3. it compiles; ca_eval.py md5 is unchanged by generation.
Usage: python ut_moe_eval_w.py"""
import difflib, hashlib, os, py_compile, subprocess, sys
I = "/data3/robotic_dog/lyy_ws/gram_innov"; SRC = I + "/code/gram_w/source"; MK = I + "/scripts/cmap/make_moe_eval_w.py"
TMP = "/data3/robotic_dog/lyy_ws/moe_ws/moe_ft/w1213"; os.makedirs(TMP, exist_ok=True)
md5 = lambda p: hashlib.md5(open(p, "rb").read()).hexdigest()
ok = True
m0 = md5(SRC + "/ca_eval.py")
subprocess.check_call([sys.executable, MK, SRC + "/ca_eval.py.bak_1211xcls", TMP + "/par_xcls.py", "--par-only"])
a, b = md5(TMP + "/par_xcls.py"), md5("/data3/robotic_dog/lyy_ws/moe_ws/moe_ft/moe_eval.py")
print("1. par-only(bak_1211xcls)", a, "| old moe_eval.py", b, "->", "OK" if a == b else "FAIL"); ok &= a == b
out = TMP + "/ca_eval_moe_ut.py"
subprocess.check_call([sys.executable, MK, SRC + "/ca_eval.py", out])
A = open(SRC + "/ca_eval.py").read().splitlines(); B = open(out).read().splitlines()
def ins_only(x, y):   # y = x with one substring inserted somewhere
    p = 0
    while p < min(len(x), len(y)) and x[p] == y[p]:
        p += 1
    q = 0
    while q < min(len(x), len(y)) - p and x[-1 - q] == y[-1 - q]:
        q += 1
    return len(y) >= len(x) and p + q >= len(x)


bad = []
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    if op == "delete":
        bad.append((op, A[i1:i2]))
    elif op == "replace":   # allowed: every old line survives either unchanged or with text inserted into it
        if not all(any(x == y or ins_only(x, y) for y in B[j1:j2]) for x in A[i1:i2]):
            bad.append((op, A[i1:i2], B[j1:j2][:3]))
    elif op == "insert":
        print("   inserted lines", j2 - j1, "at ca_eval line", i1 + 1)
print("2. additive over current ca_eval.py:", "OK" if not bad else "FAIL", bad[:3]); ok &= not bad
py_compile.compile(out, doraise=True); print("3. compiles OK")
m1 = md5(SRC + "/ca_eval.py"); print("   ca_eval.py md5 before/after", m0, m1, "OK" if m0 == m1 else "FAIL"); ok &= m0 == m1
print("ALL OK" if ok else "SOME CHECK FAILED"); sys.exit(0 if ok else 1)
