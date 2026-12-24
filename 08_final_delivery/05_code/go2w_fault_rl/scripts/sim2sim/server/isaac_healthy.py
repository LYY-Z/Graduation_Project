"""Read-only: healthy (no fault) robots of the seed-1/2 main0 results. Writes sim2sim/isaac_healthy.json only."""
import json, os, numpy as np
R = os.environ["GRAM_ROOT"] + "/results/ca/"
names = {("phc",1):"R18PHC9999",("msym",1):"R18MSYM10000",("lsc",1):"R18LSC10000",("phc",2):"R18PHCS29999",("msym",2):"R18MSYMS210000",("lsc",2):"R18LSCS210000"}
out = {}
for (net,s), k in names.items():
    f = R + "G1W_" + k + "_main0"
    if not os.path.exists(f + ".npz"): print("missing", f); continue
    J = json.load(open(f + ".json")); z = np.load(f + ".npz"); m = "dep"
    h = z["fmask"].astype(float).sum(1) == 0
    surv = z[m+"_surv"] > 0.5; up = z[m+"_up998"] > 0.5; nofall = z[m+"_tb_tevalfall"] < 0
    ab = z["p0_w0_ab"]; L = float(ab[1]-ab[0]); al = z[m+"_p0_w0_along"]/L; cm = z[m+"_p0_w0_cmd"]/L
    ok = surv & up & nofall & ((cm < 0.2) | (al >= 0.5*cm))
    st = surv & up & nofall
    mv = st & (cm >= 0.2)
    ve = (z[m+"_win_verr_5_10"] + z[m+"_win_verr_10_20"]) / np.maximum(z[m+"_win_n_5_10"] + z[m+"_win_n_10_20"], 1)
    wz = z[m+"_p0_w0_wz"]/np.maximum(z[m+"_p0_w0_n"],1)
    d = dict(n=int(h.sum()), success=float(ok[h].mean()), alive_end=float(surv[h].mean()), upright_nocontact=float(st[h].mean()),
             along_ratio=float((al[h&mv]/cm[h&mv]).mean()), verr_xy=float(ve[h&st].mean()), cmd_mean=float(cm[h].mean()),
             yawrate_abs=float(np.abs(wz[h&st]).mean()), ckpt=os.path.basename(os.path.dirname(J["checkpoint"]))+"/"+os.path.basename(J["checkpoint"]))
    out[f"{net}_s{s}"] = d; print(net, s, json.dumps(d))
json.dump(out, open("isaac_healthy.json","w"), indent=1)
z = np.load(R+"G1W_R18PHC9999_main0.npz"); print("jdefault", z["jdefault"].round(4).tolist()); print("jlim(soft)", z["jlim"].round(4).tolist())
