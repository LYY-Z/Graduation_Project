"""12-13 plan item 14 (13-R), default-off switches; backups <file>.bak_20261213ar.
(1) gram_ppo.py TeachLoss: GRAM_TEACH_LIST="<teacher set>=<combo>,<combo>;<teacher set>=..." (default empty). A sample is guided by
    teacher i if its context dead set equals teacher i's set OR one of its list combos (direct side), or the mirror of either (mirror
    side, mirrored teacher as before). The teacher reads the sample's own context (true flags of the list combo, same input as the
    student). Masks are only OR-ed, so with an empty list everything is bit-identical to before. All guided sets (own, mirror, list,
    list mirrors) must be pairwise distinct (asserted).
(2) fault_family.py: GRAM_TEACH_UPW2=<p2> + GRAM_TEACH_UPW_LIST="<combo>;<combo>..." (default 0 / empty). Among faulted episodes,
    the same uniform draw r that decides UPW (r < p -> one of the teacher sets / mirrors) also decides p <= r < p + p2 -> one of the
    list combos or their mirrors (uniform). With p2 = 0 no extra random draw happens (bit-identical). The count of list episodes is
    added to the [UPW] line only when p2 > 0.
Usage: patch_ar.py <code/gram_wfam/source dir>"""
import os, shutil, sys
D = sys.argv[1]
P = os.path.join(D, "algs/gram/gram_ppo.py"); F = os.path.join(D, "envs/fault_family.py")
for f in (P, F):
    b = f + ".bak_20261213ar"
    if not os.path.exists(b): shutil.copy2(f, b)
s = open(P).read()
a = """        self.dacc = [0.0, 0.0, 0.0]; self.dsel = 0.0; self.dn = 0   # 12-10 S7.33 C1 distillation stats
"""
b = a + """        # 12-13 plan item 14 (13-R), default off: GRAM_TEACH_LIST="<teacher set>=<combo>,<combo>;..." extends teacher i to its list combos
        self.lsets = [[] for _ in self.sets]; self.lnames = [[] for _ in self.sets]
        _tl = os.environ.get("GRAM_TEACH_LIST", "")
        if _tl:
            for _part in _tl.split(";"):
                _t, _cs = _part.split("=")
                _i = self.names.index("+".join(str(a) for a in sorted(int(x) for x in _t.split("+"))))
                for _c in _cs.split(","):
                    m = torch.zeros(16, dtype=torch.bool, device=device); m[[int(x) for x in _c.split("+")]] = True
                    self.lsets[_i].append((m, m[self.ap])); self.lnames[_i].append(_c)
            _all = [s_ for s_ in self.sets] + [s_ for s_ in self.msets] + [p_ for l_ in self.lsets for q_ in l_ for p_ in q_]
            for _a in range(len(_all)):
                for _b in range(_a + 1, len(_all)):
                    assert not torch.equal(_all[_a], _all[_b]), "GRAM_TEACH_LIST: guided sets must be pairwise distinct"
            print(f"[TEACH-LIST] GRAM_TEACH_LIST: " + " | ".join(f"{n}: {', '.join(l)}" for n, l in zip(self.names, self.lnames)) +
                  " (direct side; mirrors of each list combo go to the mirrored teacher)", flush=True)
"""
assert s.count(a) == 1; s = s.replace(a, b)
a = """    def masks(self, ctx):
        dead = ctx[:, -16:] < -1.5
        return [((dead == s).all(-1), (dead == ms).all(-1)) for s, ms in zip(self.sets, self.msets)]
"""
b = """    def masks(self, ctx):
        dead = ctx[:, -16:] < -1.5
        out = [((dead == s).all(-1), (dead == ms).all(-1)) for s, ms in zip(self.sets, self.msets)]
        if any(getattr(self, "lsets", [])):   # 12-13 plan item 14 (13-R): OR in the teacher's list combos (and mirrors)
            for i, l_ in enumerate(self.lsets):
                d_, m_ = out[i]
                for ls, lms in l_:
                    d_ = d_ | (dead == ls).all(-1); m_ = m_ | (dead == lms).all(-1)
                out[i] = (d_, m_)
        return out
"""
assert s.count(a) == 1; s = s.replace(a, b)
if "import os" not in s.split("class TeachLoss")[0]:
    s = "import os\n" + s
open(P, "w").write(s)
f = open(F).read()
a = """            print(f"[UPW] GRAM_TEACH_UPW={self.upw}: faulted episodes use one of {len(ss_)} sets {['+'.join(map(str, a)) for a in ss_]} "
                  f"with this prob", flush=True)
"""
b = a + """        # 12-13 plan item 14 (13-R), default off: GRAM_TEACH_UPW2=<p2>, GRAM_TEACH_UPW_LIST="<combo>;...": same draw r, p <= r < p + p2 ->
        # one of the list combos or their mirrors (uniform)
        self.upw2 = float(e("GRAM_TEACH_UPW2", "0")); self.upw2_n = 0
        if self.upw2 > 0:
            assert self.upw > 0 and self.upw + self.upw2 <= 1.0, "GRAM_TEACH_UPW2 needs GRAM_TEACH_UPW > 0"
            lm_ = [1, 0, 3, 2]; ls_ = []
            for s_ in e("GRAM_TEACH_UPW_LIST").split(";"):
                a_ = [int(x) for x in s_.split("+")]
                ls_ += [a_, [(x // 4) * 4 + lm_[x % 4] for x in a_]]
            self.lsets_up = torch.zeros((len(ls_), 16), dtype=torch.bool, device=wrapper.device)
            for i_, a_ in enumerate(ls_):
                self.lsets_up[i_, a_] = True
            print(f"[UPW] GRAM_TEACH_UPW2={self.upw2}: faulted episodes use one of {len(ls_)} list sets {['+'.join(map(str, a)) for a in ls_]} "
                  f"with this prob (same draw as UPW)", flush=True)
"""
assert f.count(a) == 1; f = f.replace(a, b)
a = """            if self.upw > 0:   # 12-09 S7.27
                sel_ = km.any(-1) & (torch.rand(k, device=dev) < self.upw)
                km[sel_] = self.tsets[torch.randint(0, len(self.tsets), (k,), device=dev)][sel_]
                self._upw_mark(ids, km, sel_)
"""
b = """            if self.upw > 0:   # 12-09 S7.27
                r_ = torch.rand(k, device=dev); f_ = km.any(-1)
                sel_ = f_ & (r_ < self.upw)
                km[sel_] = self.tsets[torch.randint(0, len(self.tsets), (k,), device=dev)][sel_]
                if self.upw2 > 0:   # 12-13 plan item 14 (13-R)
                    sel2_ = f_ & (r_ >= self.upw) & (r_ < self.upw + self.upw2)
                    km[sel2_] = self.lsets_up[torch.randint(0, len(self.lsets_up), (k,), device=dev)][sel2_]
                    self.upw2_n += int(sel2_.sum()); sel_ = sel_ | sel2_
                self._upw_mark(ids, km, sel_)
"""
assert f.count(a) == 1; f = f.replace(a, b)
a = """f"{float(a_[1, 1] / a_[1, 0].clamp(min=1)):.1f} | teacher sets {int(a_[2, 0])} / {float(a_[2, 1] / a_[2, 0].clamp(min=1)):.1f}", flush=True)
"""
b = """f"{float(a_[1, 1] / a_[1, 0].clamp(min=1)):.1f} | teacher sets {int(a_[2, 0])} / {float(a_[2, 1] / a_[2, 0].clamp(min=1)):.1f}"
                  + (f" | list-set episodes drawn since start {self.upw2_n}" if getattr(self, "upw2", 0) > 0 else ""), flush=True)
"""
assert f.count(a) == 1; f = f.replace(a, b)
open(F, "w").write(f)
print("patched", P, F)
