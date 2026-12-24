import numpy as np, sys
a, b = np.load(sys.argv[1]), np.load(sys.argv[2])
for q in ("fgrp", "mask", "cmd0", "pos0", "quat0", "jpos0", "jvel0", "vel0", "strength", "offset", "mass", "material"):
    if q in a and q in b:
        print(q, a[q].shape, "max abs diff", float(np.abs(a[q].astype(float) - b[q].astype(float)).max()), "| spread of values", float(np.std(a[q].astype(float))))
