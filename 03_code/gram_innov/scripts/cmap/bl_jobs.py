"""12-12 baseline re-evaluation (stage 1 a): every existing literature-baseline checkpoint on the dev set, W cell, modes dep (deployable)
and full (true context, the input they were trained with), same job lines (robots, seeds, W settings) as D1W_BBASEX_<blk>xa.
Architecture env / extra args copied from each model's earlier job lines; --checkpoint always explicit. Output lines BLW_<KEY>_<blk>."""
import glob, re
M = {"TCHw15": "model_11498.pt", "TCHx00": "model_1299.pt", "TCHx10": "model_2399.pt", "RJAm100": "model_9999.pt", "RJMm100": "model_9999.pt",
     "PLR100": "model_9999.pt", "MML5k": "model_4999.pt", "MAS5k": "model_4999.pt", "PAN50": "model_4999.pt", "PAV100": "model_9999.pt",
     "PHP100": "model_9999.pt"}
prior = {}
for f in glob.glob("scripts/cmap/*.txt"):
    for l in open(f, errors="replace"):
        p = l.rstrip("\n").split("|")
        if len(p) >= 7 and p[1] == "ca" and p[2] in M and p[2] not in prior:
            prior[p[2]] = (" ".join(re.findall(r"GRAM_[A-Z_0-9]+=\S+", p[4])), re.sub(r"--checkpoint \S+", "", p[5]).strip())
tpl = [l.rstrip("\n").split("|") for l in open("scripts/cmap/ca_jobs_g1_template.txt")]
for K, ck in M.items():
    ge, ar = prior[K]
    for p in tpl:
        blk = p[0][11:-2]; env = p[4].replace("GRAM_LEGSHARE=1 ", "")
        print("|".join([f"BLW_{K}_{blk}", "ca", K, p[3], (ge + " " + env).strip(), (ar + " --checkpoint " + ck).strip(), "dep,full"]))
