import json,os,sys
b=sys.argv[1]
for n in sorted(os.listdir(b)):
    d=os.path.join(b,n); print("=== "+n)
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"): continue
        r=json.load(open(os.path.join(d,f))); line=f[:-5].ljust(11)
        for m,v in r["modes"].items():
            line+=" %s=%.3f/s%.0f%%"%(m,v["norm_return_mean"],100*v["survival_rate"])
        print(line)
