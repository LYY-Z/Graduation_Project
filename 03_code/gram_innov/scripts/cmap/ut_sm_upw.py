"""Unit test for the GRAM_TEACH_SELFMIR UPW set list (patch_sm.py, fault_family.py). Runs the set-list code block of the patched
and the .bak_20261213sm file with a stub env getter. Off: lists identical to .bak. On: non-self-mirror sets identical; a self-mirror set appears once."""
import textwrap
def block(f):
    L = open(f).read().split("\n"); i = next(k for k, l in enumerate(L) if "lm_ = [1, 0, 3, 2]; ss_ = []" in l)
    j = next(k for k, l in enumerate(L) if k > i and "self.tsets = torch.zeros" in l)
    return textwrap.dedent("\n".join(L[i:j]))
def sets(f, env):
    g = {"e": lambda k, d=None: env.get(k, d)}; exec(block(f), g); return ["+".join(map(str, a)) for a in g["ss_"]]
P = "source/envs/fault_family.py"; B = P + ".bak_20261213sm"; ok = True
for S_ in ("4+8;8+12;0+1+4", "4+8;8+9;6+7;0+1+4;2+3"):
    for on in ("0", "1"):
        env = {"GRAM_TEACH_SETS": S_, "GRAM_TEACH_SELFMIR": on}; a = sets(B, env); b = sets(P, env)
        selfm = [s for s in S_.split(";") if s in ("8+9", "6+7", "2+3")]
        if on == "0" or not selfm: c = a == b
        else:
            exp = [x for k, x in enumerate(a) if not (k % 2 == 1 and S_.split(";")[k // 2] in selfm)]
            c = b == exp and all(b.count(s) == 1 for s in selfm)
        ok &= c; print(("PASS" if c else "FAIL"), S_, "SELFMIR", on, "->", len(b), "sets", b)
print("ALL PASS" if ok else "SOME FAIL")
