import re, itertools, math
B='/data3/robotic_dog/lyy_ws/gram_innov/runs/_console/'
def eps(f, hi):
    it=None; tot=0.0; n=0; Ls=[]
    for ln in open(B+f, errors='ignore'):
        m=re.search(r'Learning iteration (\d+)/', ln)
        if m: it=int(m.group(1)); continue
        m=re.search(r'Mean episode length: ([\d.]+)', ln)
        if m and it is not None and it < hi:
            L=float(m.group(1)); tot+=4096*24/L; n+=1; Ls.append(L)
    return tot, n, sum(Ls)/len(Ls)
# orbits
LRm=[1,0,3,2]; FBm=[2,3,0,1]
def img(c, lm): return tuple(sorted((a//4)*4+lm[a%4] for a in c))
G=[[0,1,2,3],LRm,FBm,[3,2,1,0]]
for k in range(1,5):
    cs=list(itertools.combinations(range(16),k))
    lr=len({min(c, img(c,LRm)) for c in cs}); kl=len({min(img(c,g) for g in G) for c in cs})
    selfm=sum(1 for c in cs if img(c,LRm)==c)
    print(f"k{k}: combos {len(cs)}, LR-mirror classes {lr} (self-mirror {selfm}), 4-element leg group classes {kl}")
tot_lr=sum(len({min(c, img(c,LRm)) for c in itertools.combinations(range(16),k)}) for k in range(1,5))
tot_kl=sum(len({min(img(c,g) for g in G) for c in itertools.combinations(range(16),k)}) for k in range(1,5))
print("total combos 2516, LR classes", tot_lr, "leg-group classes", tot_kl)
pk={1:.95*.25/16, 2:.95*.25/120, 3:.95*.10/560, 4:.95*.10/1820}
print("P(combo) per reset:", {k: f"{v:.3e}" for k,v in pk.items()}, "whole-leg combo +", 0.05/4)
for f,hi in [('go2w_r18phc_s1.log',10000),('go2w_r18phc_s1.log',5000),('go2w_r18lsc_s1.log',10000),('go2w_r18lsc_s1.log',5000)]:
    E,n,Lm=eps(f,hi)
    print(f"{f} it<{hi}: iterations {n}, mean ep length {Lm:.0f} steps, episodes ~{E:.3e}; per combo: "+", ".join(f"k{k} {E*p:,.0f}" for k,p in pk.items())+f"; whole-leg combo {E*(0.05/4+pk[4]):,.0f}")
