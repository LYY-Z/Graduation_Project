"""12-10 S7.37 RJMm (coordinator): default-off switch GRAM_RJM_STAGE0 = initial RJM stage (default 0 = unchanged).
GRAM_RJM_STAGE0=3 -> all 13 conditions (normal + 12 leg joints) equally likely from it 0; the runner's advance test
(`rjm_stage < 3`) never fires, so there is no curriculum (Kim et al. Table II "+Masking" column).
Usage: python patch_rjmm.py <fault_family.py>   (writes a .bak_1210rjmm backup, replaces atomically)."""
import os
import shutil
import sys

p = sys.argv[1]
s = open(p).read()
old = 'self.rjm = e("GRAM_FF_RJM", "0") == "1"; self.rjm_stage = 0\n'
new = ('self.rjm = e("GRAM_FF_RJM", "0") == "1"; self.rjm_stage = int(e("GRAM_RJM_STAGE0", "0"))   # 12-10 RJMm: initial stage\n'
       '        if self.rjm and self.rjm_stage:\n'
       '            print(f"[RJM] GRAM_RJM_STAGE0={self.rjm_stage}: start at stage {self.rjm_stage} (3 = all 13 conditions equally likely, '
       'no curriculum)", flush=True)\n')
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
shutil.copy2(p, p + ".bak_1210rjmm")
open(p + ".tmp", "w").write(s)
os.replace(p + ".tmp", p)
print("patched", p)
