"""12-14 unit test of GRAM_SAVE_AT (patch_saveat.py). Loads the patched runner module and the original; checks:
 (a) source: the only differences are the three patched places (diff of the two files);
 (b) off (GRAM_SAVE_AT unset): _gram_save_now(it) == (it % save_interval == 0) for it in 0..40000, save_interval 100 and 500;
 (c) on ("24998,26498,27998,29498,30998"), save_interval 100, iterations 23499..32498 (DXC 9000 it): saved set = multiples of 100 plus the
     five extras; the final iteration 32498 is saved by the runner's end-of-learn save (not by this condition).
 (d) the __init__ line parses the env var as written (exec of the two patched __init__ lines with the env set / unset).
Usage: python ut_saveat.py <patched runner.py> <original runner.py>"""
import difflib, os, re, sys, types
P, O = open(sys.argv[1]).read(), open(sys.argv[2]).read()
ok = True
def chk(n, c):
    global ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + n, flush=True)
d = [l for l in difflib.unified_diff(O.splitlines(), P.splitlines(), lineterm="", n=0) if l[:1] in "+-" and not l.startswith(("+++", "---"))]
rem = [l for l in d if l.startswith("-")]
chk(f"(a) removed lines = only the old save condition: {rem}", rem == ["-            if it % self.save_interval == 0:"])
add = [l for l in d if l.startswith("+")]
chk(f"(a) added lines {len(add)} (init 3, helper 3, condition 1)", len(add) == 7)
src = P.split("    def _gram_save_now(self, it):")[1].split("\n\n")[0]
ns = {}; exec("def _gram_save_now(self, it):" + src, ns); f = ns["_gram_save_now"]
init = [l.strip() for l in P.splitlines() if "self._gram_save_at = " in l][0]
def obj(env, si):
    o = types.SimpleNamespace(save_interval=si); old = os.environ.pop("GRAM_SAVE_AT", None)
    if env is not None: os.environ["GRAM_SAVE_AT"] = env
    exec(init, {"os": os}, {"self": o}); os.environ.pop("GRAM_SAVE_AT", None)
    return o
for si in (100, 500):
    o = obj(None, si)
    chk(f"(b) off, save_interval {si}: set empty and condition == original for 0..40000", o._gram_save_at == set() and all(f(o, i) == (i % si == 0) for i in range(40001)))
X = {24998, 26498, 27998, 29498, 30998}
o = obj("24998,26498,27998,29498,30998", 100)
saved = {i for i in range(23499, 32499) if f(o, i)}
chk(f"(c) on: extras parsed {sorted(o._gram_save_at)}", o._gram_save_at == X)
chk(f"(c) on: saved set over 23499..32498 = multiples of 100 ({len([i for i in range(23499, 32499) if i % 100 == 0])}) + 5 extras -> {len(saved)}",
    saved == {i for i in range(23499, 32499) if i % 100 == 0} | X)
o = obj(" 24998 , ,26498", 500); chk(f"(d) whitespace / empty items tolerated: {sorted(o._gram_save_at)}", o._gram_save_at == {24998, 26498})
print("ALL PASS" if ok else "SOME FAIL")
