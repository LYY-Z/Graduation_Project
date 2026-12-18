"""12-14 定心 item 3 (equal-compute control DXC 9000 it): GRAM_SAVE_AT="n1,n2,..." (default off) = extra checkpoint iterations on top of
GRAM_SAVE_EVERY (needed because 24998 / 26498 / ... are not multiples of 100). Off: save condition identical to the original
(it % save_interval == 0). Backup .bak_20261214sat. Usage: python patch_saveat.py <gram_on_policy_runner.py>"""
import shutil, sys
p = sys.argv[1]; s = open(p).read()
a = '''        self.save_interval = int(os.environ.get("GRAM_SAVE_EVERY", self.cfg["save_interval"]))   # 12-08 T1: pure setting
'''
b = a + '''        self._gram_save_at = {int(x) for x in os.environ.get("GRAM_SAVE_AT", "").split(",") if x.strip()}   # 12-14 (default off): extra save iterations
        if self._gram_save_at:
            print(f"[SAVEAT] GRAM_SAVE_AT: extra checkpoints at iterations {sorted(self._gram_save_at)} (plus every {self.save_interval})", flush=True)
'''
c = '''            if it % self.save_interval == 0:
'''
d = '''            if self._gram_save_now(it):
'''
e = '''    def learn(self, num_learning_iterations: int, init_at_random_ep_len: bool = False):
'''
f = '''    def _gram_save_now(self, it):   # 12-14: original condition, or an extra GRAM_SAVE_AT iteration (empty set when off)
        return it % self.save_interval == 0 or it in getattr(self, "_gram_save_at", ())

''' + e
assert s.count(a) == 1 and s.count(c) == 1 and s.count(e) == 1 and "GRAM_SAVE_AT" not in s
shutil.copy(p, p + ".bak_20261214sat")
open(p, "w").write(s.replace(a, b).replace(c, d).replace(e, f)); print("patched", p)
