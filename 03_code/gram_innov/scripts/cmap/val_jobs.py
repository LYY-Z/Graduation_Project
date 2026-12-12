"""12-12 §7.56 validity check of the BLW baseline rows (coordinator 21:3x). For each of the 11 old baseline checkpoints: one old eval block
re-run through today's eval worker with its ORIGINAL job line (privileged input as before, no passive resistance, its old switches, same
robots / seeds), only the id changed to VAL_<old id> and the checkpoint made explicit (= the checkpoint file the old result json recorded).
Prints, per key: old block, old json checkpoint, cm_models run for the key, BLW checkpoint, and flags any mismatch.
Also builds the no-passive cell lines BLN_<K>_<blk> = the BLW line (BLWm for RJA/RJM, i.e. with W_MASK_ACTION=1) with the W-cell-only
tokens removed (W_P0_PASSIVE, W_DET*, W_P0_DEPDET), checked against D1N_BBASEX_<blk> vs D1W_BBASEX_<blk>xa.
usage: val_jobs.py val > lines | val_jobs.py bln > lines | val_jobs.py table"""
import glob, json, os, re, sys
OLD = {"TCHw15": "TCHw15_S3", "TCHx00": "TCHx00_B2", "TCHx10": "TCHx10_S3", "RJAm100": "S3_RJAm100", "RJMm100": "S3_RJMm100",
       "PLR100": "S3_PLR100", "MML5k": "MIDN_MML5k", "MAS5k": "MIDN_MAS5k", "PAN50": "S3_PAN50", "PAV100": "MIDN_PAV100", "PHP100": "S3_PHP100"}
BLWCK = {"TCHw15": "model_11498.pt", "TCHx00": "model_1299.pt", "TCHx10": "model_2399.pt", "RJAm100": "model_9999.pt", "RJMm100": "model_9999.pt",
         "PLR100": "model_9999.pt", "MML5k": "model_4999.pt", "MAS5k": "model_4999.pt", "PAN50": "model_4999.pt", "PAV100": "model_9999.pt",
         "PHP100": "model_9999.pt"}
lines = {}
for f in sorted(glob.glob("scripts/cmap/*.txt")):
    for l in open(f, errors="replace"):
        p = l.rstrip("\n").split("|")
        if len(p) >= 7 and p[1] == "ca" and p[0] not in lines:
            lines[p[0]] = (p, f)
cm = {}
for l in open("scripts/cmap/cm_models.txt"):
    p = l.strip().split("|")
    if len(p) >= 2: cm.setdefault(p[0], p)
mode = sys.argv[1]
if mode in ("val", "table"):
    for K, oid in OLD.items():
        p, f = lines[oid]; j = json.load(open(f"results/ca/{oid}.json")); ck = j["checkpoint"]
        run = os.path.basename(os.path.dirname(ck)); cmrun = cm[K][1] if K in cm else "?"
        ckf = re.findall(r"--checkpoint \S+", p[5])
        if mode == "table":
            print(f"{K}|{oid} ({os.path.basename(f)})|old ckpt {run}/{os.path.basename(ck)}|cm_models {cm.get(K)}|BLW {BLWCK[K]}|"
                  f"same file {os.path.basename(ck) == BLWCK[K]}|old line ckpt field '{ckf}' env '{p[4][:60]}...'")
        else:
            q = list(p); q[0] = "VAL_" + oid
            q[5] = (re.sub(r"--checkpoint \S+", "", p[5]).strip() + " --checkpoint " + os.path.basename(ck)).strip()
            print("|".join(q))
elif mode == "bln":
    DROP = re.compile(r"\s*\b(W_P0_PASSIVE|W_DET[A-Z_]*|W_P0_DEPDET)=\S+")
    for blk in ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]:
        w = lines[f"D1W_BBASEX_{blk}xa"][0]; n = lines[f"D1N_BBASEX_{blk}"][0]
        assert DROP.sub("", w[4]).split() == n[4].split() and w[3] == n[3], (blk, DROP.sub("", w[4]), n[4])
    for K in OLD:
        for blk in ["main0", "main1", "main2", "main3", "main4", "k10", "w20", "fb0", "fa0"]:
            src = f"BLWm_{K}_{blk}" if K in ("RJAm100", "RJMm100") else f"BLW_{K}_{blk}"
            p = list(lines[src][0]); p[0] = f"BLN_{K}_{blk}"; p[4] = DROP.sub("", p[4]).strip(); p[6] = "dep,full"
            print("|".join(p))
