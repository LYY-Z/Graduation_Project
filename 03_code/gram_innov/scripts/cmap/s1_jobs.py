"""12-12 §7.60 S1 eval lines (own combination + mirror, 1000 robots, MIRPAIR, W dep = the existing specialist job lines P15W_/P1GW_).
Usage (from gram_innov): s1_jobs.py new  <key>   -> S1CW<ck>_<key>_S1C<key> for the retrained run at model_14550/14600/14650/14700/14800/14996
                         s1_jobs.py orig          -> S1OW<ck>_<key>_<orig KEY> for the original specialists at model_15000 / 15500
keys: s1 s2 s3 (P1-5 S1-S3), bFL (8+12), g (3+4+6+11)."""
import sys
C = {"s1": ("2+6+8+13", "P15S1"), "s2": ("0+1+4+14", "P15S2"), "s3": ("0+5+8+14", "P15S3"), "bFL": ("8+12", "P1SbFL"), "g": ("3+4+6+11", "P1Sg")}
MIR = {0: 1, 1: 0, 2: 3, 3: 2}
mir = lambda c: "+".join(str(x) for x in sorted(4 * (a // 4) + MIR[a % 4] for a in map(int, c.split("+"))))
B = "GRAM_LEGSHARE=1 W_ONSET=250 W_MASK_SEED=11 W_TERMBASE=1 W_P0=1 W_P0_MIRPAIR=1 W_P0_PASSIVE=0.2,0.5"
line = lambda i, K, c, ck: f"{i}|ca|{K}|2000|{B} W_DMASK=grp:{c};{mir(c)}|--checkpoint model_{ck}.pt|dep"
# same text as the existing lines (checked):
for l in open("scripts/cmap/ca_jobs_d1c.txt"):
    p = l.rstrip("\n").split("|")
    if p[0] in ("P15W_2p6p8p13_P15S1", "P1GW_bFL_P1SbFL"):
        c, K = ("2+6+8+13", "P15S1") if p[0].startswith("P15W") else ("8+12", "P1SbFL")
        assert line(p[0], K, c, 15996) == l.rstrip("\n"), (l, line(p[0], K, c, 15996))
if sys.argv[1] == "new":
    k = sys.argv[2]; c = C[k][0]
    for ck in (14550, 14600, 14650, 14700, 14800, 14996):
        print(line(f"S1CW{ck}_{k}_S1C{k}", f"S1C{k}", c, ck))
else:
    for k, (c, K) in C.items():
        for ck in (15000, 15500):
            print(line(f"S1OW{ck}_{k}_{K}", K, c, ck))
