import json,os,sys
b=sys.argv[1]
for n in sys.argv[2:]:
    out=[]
    for sc in ["mass6","slope10","rough10","fric002","backhip"]:
        f=os.path.join(b,n,sc+".json")
        if not os.path.exists(f): out.append(sc+"=NA"); continue
        r=json.load(open(f))
        out.append(sc+"="+"/".join("%s %.2f(s%.0f%%)"%(m,v["norm_return_mean"],100*v["survival_rate"]) for m,v in r["modes"].items()))
    print(n.ljust(16)," | ".join(out))
