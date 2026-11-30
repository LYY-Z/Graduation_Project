import json,sys,os
base=sys.argv[1]
for name,sc in [(a.split(":")[0],a.split(":")[1]) for a in sys.argv[2:]]:
    f=os.path.join(base,name,sc+".json")
    if not os.path.exists(f): print("missing",name,sc); continue
    r=json.load(open(f)); k=r["midrun_step"]
    for m,v in r["modes"].items():
        rt=v["reward_trace"]; at=v.get("alpha_trace") or []
        def avg(a,b,arr): s=arr[a:b]; return sum(s)/max(len(s),1)
        pre=avg(k-50,k,rt)/0.03
        win=[avg(k+i,k+i+25,rt)/0.03 for i in (0,25,50,100,200,400)]
        line="%s %s %-14s pre=%.2f post[0-25,25-50,50-75,100-125,200-225,400-425 steps]=%s"%(name,sc,m,pre," ".join("%.2f"%w for w in win))
        if at:
            ap=avg(k-50,k,at); aw=[avg(k+i,k+i+10,at) for i in (0,10,20,40,80)]
            line+=" | alpha pre=%.3f post[0,10,20,40,80]=%s"%(ap," ".join("%.3f"%w for w in aw))
        print(line)
