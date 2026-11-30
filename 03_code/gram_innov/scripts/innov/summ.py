import json,glob,sys,os
base=sys.argv[1]
for name in sys.argv[2:]:
    d=os.path.join(base,name)
    print("=== "+name)
    for sc in ["id","fault0","weak03","midrun0","midrun03","mass9"]:
        f=os.path.join(d,sc+".json")
        if not os.path.exists(f): continue
        r=json.load(open(f))
        line=sc.ljust(9)
        for m,v in r["modes"].items():
            s=" %s=%.3f/s%.2f"%(m,v["norm_return_mean"],v["survival_rate"])
            if "post_fault_return_mean" in v: s+="/post%.3f"%v["post_fault_return_mean"]
            line+=s
        print(line)
        # per joint type for static faults
        fm=r.get("static_faulty_motor")
        if sc in("fault0","weak03") and fm:
            for m,v in r["modes"].items():
                pe=v["per_env_return"]; out=[]
                for nm,ids in (("hip",range(0,4)),("thigh",range(4,8)),("calf",range(8,12))):
                    xs=[pe[i] for i in range(len(pe)) if fm[i] in ids]
                    out.append("%s %.3f(n%d)"%(nm,sum(xs)/max(len(xs),1),len(xs)))
                print("    %-14s %s"%(m,"  ".join(out)))
