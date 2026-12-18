"""12-13 coordinator (item 6 (b)): GRAM_TEACH_SELFMIR=1 (default off). A teacher whose set equals its own left-right mirror
(e.g. 2+3, 6+7, 8+9) only uses its direct path: its mirror mask is all False (no mirrored forward, no mirror-side target, so each
of its samples is guided exactly once by the teacher's direct output). UPW draw: such a set is listed once (no duplicate mirror).
Non-self-mirror teachers / sets are untouched. Run from code/gram_wfam. Backups .bak_20261213sm."""
import shutil

P = "source/algs/gram/gram_ppo.py"; F = "source/envs/fault_family.py"
for f in (P, F):
    shutil.copy2(f, f + ".bak_20261213sm")

s = open(P).read()
old = '''        for i in range(len(self.sets)):
            assert not torch.equal(self.sets[i], self.msets[i]), "set equal to its mirror not supported"
'''
new = '''        # 12-13 coordinator (b), default off: GRAM_TEACH_SELFMIR=1 lets a self-mirror teacher (set == its mirror) use its direct path only
        self.selfm = [bool(torch.equal(s_, ms_)) for s_, ms_ in zip(self.sets, self.msets)]
        if os.environ.get("GRAM_TEACH_SELFMIR", "0") == "1" and any(self.selfm):
            assert not os.environ.get("GRAM_TEACH_LIST", ""), "GRAM_TEACH_SELFMIR: not wired together with GRAM_TEACH_LIST"
            print(f"[TEACH-SELFMIR] GRAM_TEACH_SELFMIR=1: self-mirror teachers {[n for n, f in zip(self.names, self.selfm) if f]} "
                  f"use the direct path only (no mirror-side target)", flush=True)
        else:
            self.selfm = [False] * len(self.sets)
            for i in range(len(self.sets)):
                assert not torch.equal(self.sets[i], self.msets[i]), "set equal to its mirror not supported"
'''
assert s.count(old) == 1; s = s.replace(old, new)
old2 = '''                out[i] = (d_, m_)
        return out
'''
new2 = '''                out[i] = (d_, m_)
        if any(getattr(self, "selfm", [])):   # 12-13 GRAM_TEACH_SELFMIR: self-mirror teachers have no mirror side
            out = [(d_, torch.zeros_like(m_)) if f_ else (d_, m_) for (d_, m_), f_ in zip(out, self.selfm)]
        return out
'''
assert s.count(old2) == 1; s = s.replace(old2, new2)
open(P, "w").write(s)

t = open(F).read()
old3 = '''                ss_ += [a_, [(x // 4) * 4 + lm_[x % 4] for x in a_]]
'''
new3 = '''                m_a_ = [(x // 4) * 4 + lm_[x % 4] for x in a_]
                # 12-13 GRAM_TEACH_SELFMIR=1 (default off): a self-mirror set counts as one set in the draw
                ss_ += [a_] + ([] if e("GRAM_TEACH_SELFMIR", "0") == "1" and sorted(m_a_) == sorted(a_) else [m_a_])
'''
assert t.count(old3) == 1; t = t.replace(old3, new3)
open(F, "w").write(t)
print("patched", P, F)
