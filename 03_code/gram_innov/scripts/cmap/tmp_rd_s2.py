import sys,numpy as np
sys.argv=['x']; exec(open('scripts/cmap/a2_struct.py').read().split('M = {')[0])
def tcv(K):
    v=[]
    for x in ("bFL","aFL","g","m","f"):
        ok,g=rob(f"results/ca/P1TW_{x}_{K}"); v+= [ok[g==0].mean(), ok[g==1].mean()]
    return np.mean(v)
for K in ("R18LSC10000","R18LSCS210000","R18LSC5000","R18LSCS25000"):
    s=cls_scores(K); kind=lambda c:"none" if c=="none" else f"k{len(c.split('+'))}"
    r=[np.mean([s[c][0] for c in s if kind(c)==k]) for k in ("none","k1","k2","k3","k4")]
    print(K," ".join(f"{x:.3f}" for x in r),"| tc %.3f"%tcv(K))
