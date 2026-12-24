"""12-12 P1 batch 1 (§7.54) eval job lines (ca_worker format). Every line carries --checkpoint.
Usage (from gram_innov): p1b_jobs.py tc  <KEY> <ckpt>    10 teacher combinations: 5 lines 'combo;mirror' x 1000 robots, MIRPAIR, W dep
                                                          (= the P1GW lines of §7.53.12 with another model -> paired with P1GW_<k>_BBASEX)
                         p1b_jobs.py dev <KEY> <ckpt>    development set, W dep = the 9 D1W_BBASEX_*xa lines of §7.53.9 (same env / robots /
                                                          grouping; mode dep only; ca_eval reseeds at each mode start -> paired with BBASEX dep)
                         p1b_jobs.py p15 <KEY> <ckpt> <rep>[,<rep>...]   P1-5: one line per rep 'rep;mirror' x 1000, MIRPAIR, W dep
                         p1b_jobs.py qual <KEY> <ckpt> <name>:<combo>[,<name>:<combo>...]   12-14 定心 teacher qualification (reviewer
                                                          item 5): as tc ('combo;mirror' x 1000, MIRPAIR, W dep) but with evaluation seeds
                                                          not used by any selection (W_MASK_SEED=13, --seed 3; selection / P1-1 used 11 / 1)"""
import sys
kind, key, ck = sys.argv[1:4]
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
B = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1"
if kind == "tc":
    for k, c in [("bFL", "8+12"), ("aFL", "4+8"), ("g", "3+4+6+11"), ("m", "1+6+13"), ("f", "4+8+11")]:
        print(f"P1TW_{k}_{key}|ca|{key}|2000|{B} W_P0_MIRPAIR=1 W_P0_PASSIVE=0.2,0.5 W_DMASK=grp:{c};{mir(c)}|--checkpoint {ck}|dep")
elif kind == "dev":
    for l in open("scripts/cmap/ca_jobs_g1_template.txt"):
        f = l.rstrip("\n").split("|")
        assert f[0].startswith("D1W_BBASEX_") and f[0].endswith("xa") and f[2] == "BBASEX" and f[5] == "--checkpoint model_14497.pt" and f[6] == "dep,det"
        print("|".join([f"G1W_{key}_{f[0][11:-2]}", f[1], key, f[3], f[4], f"--checkpoint {ck}", "dep"]))
elif kind == "qual":
    BQ = B.replace("W_MASK_SEED=11", "W_MASK_SEED=13"); assert BQ != B
    for nc in sys.argv[4].split(","):
        n, c = nc.split(":")
        print(f"Q3W_{n}_{key}|ca|{key}|2000|{BQ} W_P0_MIRPAIR=1 W_P0_PASSIVE=0.2,0.5 W_DMASK=grp:{c};{mir(c)}|--checkpoint {ck} --seed 3|dep")
elif kind == "p15":
    for r in sys.argv[4].split(","):
        print(f"P15W_{r.replace('+', 'p')}_{key}|ca|{key}|2000|{B} W_P0_MIRPAIR=1 W_P0_PASSIVE=0.2,0.5 W_DMASK=grp:{r};{mir(r)}|--checkpoint {ck}|dep")
