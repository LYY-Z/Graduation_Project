# -*- coding: utf-8 -*-
"""12-11 S7.50 v2 patch for code/gram_w/source/ca_eval.py, applied ON TOP of the v1 detector patch (patch_det.py) and the P0
patches of S7.51 (the file as it is now). Everything stays behind W_DET=1 (default off):
  W_DET_STAT=cusum  -> detector v2 (source/det_rule.py Cusum): sequential likelihood ratio against a healthy-motor model
                       (PD demand clipped by the actuator's own speed-dependent DC limit at strength 1.0, through the assumed lag)
      W_DET_SIGMA   assumed sensor noise std, fraction of the effort limit (default 0.05)
      W_DET_MLAG    lag (policy steps) the detector assumes for the sensor (default = first W_DET_LAG entry)
      W_DET_H       closed-loop threshold (modes det / deto; required there)
      W_DET_HS      thresholds logged in mode detv (default HS_DEFAULT = 2.5 x 2^(k/2), k = 0..24)
      mode detv: one Cusum over ALL W_DET_NOISE/W_DET_LAG sensor settings (mismatch study); with W_DET_GRID also the v1 DetGrid
                 on the first sensor setting (same data, v1 comparison)
  mode deto:D (any stat) -> true dead flags from onset + D policy steps, healthy entries nominal (P1-6 delay tolerance)
Without W_DET nothing new runs; the one shared expression (_xcls) evaluates as before for every mode not starting with "deto:".
Usage: patch_det2.py <ca_eval.py>  (writes <ca_eval.py>.bak_1211det2 first if missing; writes via a temp file + rename)"""
import os, shutil, sys

R = []

R.append(("""        print("[DET] W_DET=1", DETP, "noise/lag", DETNL, flush=True)
""", """        print("[DET] W_DET=1", DETP, "noise/lag", DETNL, flush=True)
        from source.det_rule import Cusum, dc_clip, HS_DEFAULT   # 12-11 S7.50 v2 (W_DET_STAT=cusum), see patch_det2.py
        DET2 = {"sigma": float(E("W_DET_SIGMA", "0.05")), "mlag": float(E("W_DET_MLAG", str(DETNL[0][1]))), "h": float(E("W_DET_H", "-1")),
                "hs": [float(x) for x in E("W_DET_HS", ",".join(str(h_) for h_ in HS_DEFAULT)).split(",") if x]}
        if DETP["stat"] == "cusum":
            print("[DET] v2 cusum", DET2, flush=True)
"""))

R.append(("""                elif DET and lat_mode in ("det", "detv", "deto", "fa"):   # 12-11 S7.50 torque-residual detector
""", """                elif DET and (lat_mode in ("det", "detv", "deto", "fa") or lat_mode.startswith("deto:")):   # 12-11 S7.50 torque-residual detector (v2: deto:D)
"""))

R.append(("""                        if lat_mode == "fa":
                            dets = [FalseAlarm(n, nact, DETP["fa"][0], DETP["fa"][1], seed=DETP["seed"], dev=dev, mask=MASK)]
""", """                        if DETP["stat"] == "cusum" and lat_mode != "fa":   # 12-11 S7.50 v2
                            _acts = [legs] + ([wheels] if wheels is not None else [])
                            _clipf = lambda c_: dc_clip(c_, _acts)
                            _chkf = lambda c_: dc_clip(c_, _acts, scale=torch.cat([a_._effort_scale for a_ in _acts], -1))
                            _sc0 = torch.cat([a_._effort_scale for a_ in _acts], -1)
                            assert lat_mode == "detv" or (len(DETNL) == 1 and DET2["h"] > 0), "det / deto with cusum: one noise / lag setting and W_DET_H"
                            dets = [Cusum(n, nact, _lim, DET2["sigma"], DETNL, DET2["mlag"], DET2["hs"] if lat_mode == "detv" else [DET2["h"]], onset, _clipf,
                                          dead_mask=MASK, seed=DETP["seed"], dev=dev, h_close=(DET2["h"] if DET2["h"] > 0 else None), n_legs=nl, scale0=_sc0, chkf=_chkf)]
                            if lat_mode == "detv" and DETP["grid"]:
                                dets.append(DetGrid(n, nact, _lim, DETP["grid"], DETP["grid_f"], DETP["grid_s"], DETNL[:1], onset, ratio=DETP["ratio"],
                                                    seed=DETP["seed"] + 7, dev=dev, aligns=DETP["align"]))
                        elif lat_mode == "fa":
                            dets = [FalseAlarm(n, nact, DETP["fa"][0], DETP["fa"][1], seed=DETP["seed"], dev=dev, mask=MASK)]
"""))

R.append(("""                    elif lat_mode == "deto":
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t)
""", """                    elif lat_mode == "deto":
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t)
                    elif lat_mode.startswith("deto:"):   # 12-11 S7.50 P1-6: true dead flags from onset + D policy steps, healthy nominal
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t - int(lat_mode[5:]))
"""))

R.append(("""(DET and lat_mode in ("det", "detv", "deto", "fa"))""",
          """(DET and (lat_mode in ("det", "detv", "deto", "fa") or lat_mode.startswith("deto:")))"""))


def patch(s):
    assert "W_DET_STAT" in s and "DetGrid" in s, "apply on top of the v1 detector patch"
    assert "W_DET_SIGMA" not in s, "already patched"
    for a, b in R:
        assert s.count(a) == 1, ("anchor count", s.count(a), a[:80])
        s = s.replace(a, b)
    return s


if __name__ == "__main__":
    P = sys.argv[1]; s = open(P, encoding="utf-8").read()
    t = patch(s)
    if os.path.basename(os.path.dirname(os.path.abspath(P))) == "source" and not os.path.exists(P + ".bak_1211det2"):
        shutil.copy2(P, P + ".bak_1211det2"); print("backup", P + ".bak_1211det2")
    tmp = P + ".tmp_det2"
    open(tmp, "w", encoding="utf-8").write(t); os.replace(tmp, P); print("patched", P, "replacements", len(R))
