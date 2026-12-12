"""12-12 §7.56 unit test of gsl_build.py's N-specialist form (deployable input: visible dead set must be a subset of the set).
Run from code/gram_wfam: python ut_gsl5.py <path to gsl_build.py> <tmp dir>"""
import os, subprocess, sys
import torch
gb, td = sys.argv[1], sys.argv[2]; os.makedirs(td, exist_ok=True)
def fake(path, n, dead_rows):   # dead_rows: list of motor lists, cycled over the samples
    o = torch.randn(n, 53); c = torch.rand(n, 30) * 2 - 1; a = torch.randn(n, 16)
    for i in range(n):
        for j in dead_rows[i % len(dead_rows)]:
            c[i, 14 + j] = -2.0
    torch.save(dict(obs=o, ctx=c, act=a, info=dict(counts={"kept": 1})), path)
P = lambda n: os.path.join(td, n)
fake(P("s1.pt"), 40, [[], [8], [8, 12]]); fake(P("s2.pt"), 30, [[], [3, 4], [3, 4, 6, 11]]); fake(P("g.pt"), 50, [[], [0, 1, 2]])
r = subprocess.run([sys.executable, gb, P("out.pt"), f"8+12={P('s1.pt')}", f"3+4+6+11={P('s2.pt')}", f"gen={P('g.pt')}"], capture_output=True, text=True)
print(r.stdout[-800:], r.stderr[-800:]); assert r.returncode == 0
d = torch.load(P("out.pt")); assert len(d["obs"]) == 2 * 40 + 2 * 30 + 50, len(d["obs"])
dead = d["ctx"][:, -16:] < -1.5
mir1 = dead[40:80]; assert not mir1[:, [i for i in range(16) if i not in (9, 13)]].any() and mir1.any(), "mirror of 8+12 must be within 9+13"
mir2 = dead[110:140]; assert not mir2[:, [i for i in range(16) if i not in (2, 5, 7, 10)]].any() and mir2[:, [2, 5, 7, 10]].all(-1).any(), "mirror of 3+4+6+11 must be within 2+5+7+10"
fake(P("bad.pt"), 10, [[8, 13]])
r = subprocess.run([sys.executable, gb, P("out2.pt"), f"8+12={P('bad.pt')}", f"gen={P('g.pt')}"], capture_output=True, text=True)
assert r.returncode != 0 and "dead set not" in r.stderr, "a dead motor outside the set must fail"
print("UT gsl_build N-specialist form OK")
