import re,sys
for f in sys.argv[1:]:
    t=open(f,errors="replace").read()
    its=[int(x) for x in re.findall(r"Learning iteration (\d+)/",t)]
    rs=[float(x) for x in re.findall(r"Mean reward: ([-\d.]+)",t)]
    ls=[float(x) for x in re.findall(r"Mean episode length: ([-\d.]+)",t)]
    ev=[float(x) for x in re.findall(r"error_vel_xy: ([-\d.]+)",t)]
    print("==",f.split("/")[-1])
    for k in [0,500,1000,2000,3000,5000,7000,9000,9999]:
        if k in its:
            i=its.index(k)
            print("  it %5d reward %7.2f len %6.1f vel_err %s"%(k,rs[i] if i<len(rs) else float('nan'),ls[i] if i<len(ls) else float('nan'),ev[i] if i<len(ev) else "-"))
