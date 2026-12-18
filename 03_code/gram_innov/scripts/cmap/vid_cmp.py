"""12-14 videos: compare two eval npz files array by array (NaN == NaN for float arrays). Usage: vid_cmp.py a.npz b.npz"""
import sys
import numpy as np
a = np.load(sys.argv[1], allow_pickle=True); b = np.load(sys.argv[2], allow_pickle=True)
def eq(u, v):
    if u.shape != v.shape: return False
    return bool(np.array_equal(u, v, equal_nan=True)) if u.dtype.kind in "fc" else bool(np.array_equal(u, v))
bad = [k for k in sorted(set(a.files) | set(b.files)) if k not in a.files or k not in b.files or not eq(a[k], b[k])]
print(f"SAME (all {len(a.files)} arrays bit-identical)" if not bad else f"DIFF {bad[:8]}")
