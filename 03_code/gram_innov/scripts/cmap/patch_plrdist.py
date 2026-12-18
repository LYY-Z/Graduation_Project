"""12-13 item 18: GRAM_PLR_LOGDIST=1 (default off) adds to each [PLR] report line a score distribution: per class (1/2/3/4 dead, whole leg)
mean score over seen levels, and p10/p50/p90 of the seen levels' scores. Log only; sampling unchanged. Backup .bak_20261213plrd."""
import shutil, sys
F = sys.argv[1]; s = open(F).read()
o = '''        p.n_draw[:] = 0; p.n_replay = 0; p.n_new = 0; self.plr_nscored = 0; self.plr_nf = [0, 0]
'''
n = '''        if os.environ.get("GRAM_PLR_LOGDIST", "0") == "1":   # 12-13 item 18 (default off): score distribution, log only
            sn_ = p.unseen < 0.5; sc_ = p.scores
            cm_ = [float(sc_[sn_ & (self.plr_cls == c)].mean()) if (sn_ & (self.plr_cls == c)).any() else float("nan") for c in (1, 2, 3, 4, 5)]
            q_ = np.percentile(sc_[sn_], [10, 50, 90]) if sn_.any() else [float("nan")] * 3
            print(f"[PLR-DIST] it {it}: mean score of seen levels 1/2/3/4 dead/whole leg " + "/".join(f"{x:.4f}" for x in cm_)
                  + "; seen-level score p10/p50/p90 " + "/".join(f"{x:.4f}" for x in q_), flush=True)
''' + o
assert s.count(o) == 1 and "GRAM_PLR_LOGDIST" not in s
shutil.copy(F, F + ".bak_20261213plrd"); open(F, "w").write(s.replace(o, n)); print("patched", F)
