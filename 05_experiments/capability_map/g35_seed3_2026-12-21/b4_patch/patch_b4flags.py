#!/usr/bin/env python3
"""patch_b4flags.py <copy_tree_dir> -- applies the B4 patch to a COPY of the evaluation tree (never to code/gram_w). Idempotent check: refuses if already patched.
 1. source/flag_edit.py (new file, shipped next to this script)
 2. source/ca_eval.py: (a) switches W_FLAG_DROP / W_FLAG_SWAP (default off) read next to W_P0_DEPDET, (b) the flag edit in the det-family branch for modes deto / deto:D,
    (c) the mirror-averaged actor may read the deployable context also in the det-family modes (deto, deto:D, fa, det) when W_P0_MAVG_DEP=1 (was: dep only)."""
import sys, os, shutil, re
T = sys.argv[1]; f = os.path.join(T, "source", "ca_eval.py"); s = open(f, encoding="utf-8", newline="").read()
assert "FLAGEDIT" not in s, "already patched"
def sub1(old, new, s):
    assert s.count(old) == 1, ("anchor count", s.count(old), old[:80]); return s.replace(old, new)
# (a)
m = re.search(r'^    DEPDET = P0 and E\("W_P0_DEPDET", "0"\) == "1".*$', s, re.M); assert m
s = s[:m.end()] + '''
    # 12-21 B4 (default off): wrong flags in the oracle-flag modes deto / deto:D, see source/flag_edit.py (drop = missed alarm, leg / mirror = misplaced flag)
    FDROP = E("W_FLAG_DROP", "0") == "1"; FSWAP = E("W_FLAG_SWAP", ""); FLAGEDIT = FDROP or FSWAP != ""
    assert FSWAP in ("", "leg", "mirror") and not (FDROP and FSWAP != ""), (FDROP, FSWAP)
    if FLAGEDIT:
        assert E("W_DET", "0") == "1" and P0, "W_FLAG_DROP / W_FLAG_SWAP need W_DET=1 and W_P0=1 (modes deto, deto:D)"
        from source.flag_edit import flag_edit
        print(f"[FLAGEDIT] W_FLAG_DROP={int(FDROP)} W_FLAG_SWAP={FSWAP or 'off'}: smallest flagged motor id per robot is dropped / moved (modes deto, deto:D only)", flush=True)''' + s[m.end():]
# (b)
s = sub1('''                    elif lat_mode == "fa":
                        ctx_hat = dets[0].apply(ctx_hat, t, nact)
                    z = ac.encode_context(ctx_hat)
''', '''                    elif lat_mode == "fa":
                        ctx_hat = dets[0].apply(ctx_hat, t, nact)
                    if FLAGEDIT and (lat_mode == "deto" or lat_mode.startswith("deto:")):   # 12-21 B4 wrong flags (default off)
                        _fe0 = ctx_hat[:, -nact:].clone(); ctx_hat[:, -nact:] = flag_edit(_fe0, drop=FDROP, swap=FSWAP)
                        if t in (onset - 1, onset + 1, onset + 50):
                            print(f"[FLAGEDIT] {mode} t={t}: robots with a changed flag vector {(ctx_hat[:, -nact:] != _fe0).any(-1).float().mean().item():.4f} | "
                                  f"flags per robot before/after {(_fe0 < -1.5).sum(-1).float().mean().item():.3f}/{(ctx_hat[:, -nact:] < -1.5).sum(-1).float().mean().item():.3f}", flush=True)
                    z = ac.encode_context(ctx_hat)
''', s)
# (c)
m = re.search(r'^( +)_madep = os\.environ\.get\("W_P0_MAVG_DEP", "0"\) == "1" and P0 and lat_mode == "dep"(.*)$', s, re.M); assert m
s = s[:m.start()] + m.group(1) + '_madep = os.environ.get("W_P0_MAVG_DEP", "0") == "1" and P0 and (lat_mode == "dep" or (DET and (lat_mode in ("det", "deto", "fa") or lat_mode.startswith("deto:"))))   # 12-21 B4: det-family modes too' + m.group(2) + s[m.end():]
open(f, "w", encoding="utf-8", newline="").write(s)
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "flag_edit.py"), os.path.join(T, "source", "flag_edit.py"))
print("patched", f)
