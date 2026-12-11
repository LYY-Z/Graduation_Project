# -*- coding: utf-8 -*-
"""12-11 S7.50 patch for code/gram_w/source/ca_eval.py (default off, switch W_DET=1): torque-residual detector in the eval loop
(source/det_rule.py). Apply to the ORIGINAL file (ca_eval.py.bak_1211det). New modes, only accepted with W_DET=1:
  det  = the policy's 16 motor-health context entries come from the detector's latched flags (flag -> -5, else 0 = nominal 1.0)
  detv = detector runs passively; the policy reads the TRUE context (identical to mode full). W_DET_GRID=<wins> -> DetGrid
         (all cells: windows x W_DET_GRID_F floor fractions x W_DET_GRID_S stats x W_DET_NOISE/W_DET_LAG settings)
  deto = true dead flags from onset (zero delay), healthy entries = nominal 0 (attribution control for det)
  fa   = false-alarm cost: one random motor per robot reported dead (-5) from a random step in W_DET_FA (default 100,700);
         all other entries true
Statistic W_DET_STAT = proj (default) | abs. W_DET_ALIGN = steps the demand is delayed before the ratio (det: one value;
detv grid: comma list = extra grid dimension). Without W_DET every inserted branch is skipped and the one changed expression
(_xcls) evaluates exactly as before. Usage: patch_det.py <ca_eval.py>  (writes <ca_eval.py>.bak_1211det first if missing)"""
import os, shutil, sys

R = []   # (old, new) replacements, each old must occur exactly once

R.append(("""    XC = None
""", """    # 12-11 S7.50 torque-residual detector (default off; source/det_rule.py): modes det / detv / deto, see patch_det.py
    DET = E("W_DET", "0") == "1"
    if DET:
        from source.det_rule import DetRule, DetGrid, FalseAlarm
        DETP = {"win": int(E("W_DET_WIN", "3")), "floor": float(E("W_DET_FLOOR", "1.0")), "ratio": float(E("W_DET_RATIO", "0.2")),
                "floor_w": float(E("W_DET_FLOOR_W", E("W_DET_FLOOR", "1.0"))), "seed": int(E("W_DET_SEED", "0")),
                "cal_wins": [int(x) for x in E("W_DET_CAL", "").split(",") if x], "stat": E("W_DET_STAT", "proj"),
                "grid": [int(x) for x in E("W_DET_GRID", "").split(",") if x],
                "grid_f": [float(x) for x in E("W_DET_GRID_F", "0.02,0.05,0.10").split(",") if x],
                "grid_s": [x for x in E("W_DET_GRID_S", "proj,abs").split(",") if x],
                "fa": [int(x) for x in E("W_DET_FA", "100,700").split(",")],
                "align": [int(x) for x in E("W_DET_ALIGN", "0").split(",")]}
        _nz = [float(x) for x in E("W_DET_NOISE", "0").split(",")]; _lg = [float(x) for x in E("W_DET_LAG", "0").split(",")]
        assert len(_nz) == len(_lg), "W_DET_NOISE and W_DET_LAG need the same number of entries"
        DETNL = list(zip(_nz, _lg))
        print("[DET] W_DET=1", DETP, "noise/lag", DETNL, flush=True)
    XC = None
"""))

R.append(("""            xc_buf = None; xc_last_a = None; xc_cnt = None; xc_ffw = None   # mode xc (EXP-I closed loop): rolling [raw obs, previous action] history
""", """            xc_buf = None; xc_last_a = None; xc_cnt = None; xc_ffw = None   # mode xc (EXP-I closed loop): rolling [raw obs, previous action] history
            dets = None   # 12-11 S7.50 detector instances of this mode (W_DET=1 and mode det / detv / deto only)
"""))

R.append(("""                elif lat_mode == "hist":   # 12-11 S7.47 RJF""", """                elif DET and lat_mode in ("det", "detv", "deto", "fa"):   # 12-11 S7.50 torque-residual detector
                    if dets is None:
                        _ll = torch.as_tensor(legs.effort_limit, device=dev).float().reshape(-1, nl).expand(n, nl)
                        _lim = torch.cat([_ll, torch.as_tensor(wheels.effort_limit, device=dev).float().reshape(-1, nact - nl).expand(n, nact - nl)], -1) if wheels is not None else _ll
                        if lat_mode == "fa":
                            dets = [FalseAlarm(n, nact, DETP["fa"][0], DETP["fa"][1], seed=DETP["seed"], dev=dev, mask=MASK)]
                        elif lat_mode == "detv" and DETP["grid"]:
                            dets = [DetGrid(n, nact, _lim, DETP["grid"], DETP["grid_f"], DETP["grid_s"], DETNL, onset, ratio=DETP["ratio"], seed=DETP["seed"], dev=dev, aligns=DETP["align"])]
                        else:
                            assert lat_mode == "detv" or len(DETNL) == 1, "det / deto take one noise / lag setting"
                            dets = [DetRule(n, nact, _lim, DETP["win"], DETP["floor"], DETP["ratio"], nz_, lg_, onset, dead_mask=MASK, seed=DETP["seed"] + 1000 * i_,
                                            dev=dev, floor_w=DETP["floor_w"], n_legs=nl, cal_wins=DETP["cal_wins"], stat=DETP["stat"], align=DETP["align"][0]) for i_, (nz_, lg_) in enumerate(DETNL)]
                        print(f"[DET] {mode}: {type(dets[0]).__name__} x{len(dets)} | step_dt {u.step_dt} s | effort limit legs {_lim[0, :nl].tolist()} wheels {_lim[0, nl:].tolist()}", flush=True)
                    cm_ = ctx[:, -nact:]
                    ctx_hat = ctx.clone()
                    if lat_mode == "det":
                        ctx_hat[:, -nact:] = dets[0].context_entries()
                    elif lat_mode == "deto":
                        ctx_hat[:, -nact:] = dets[0].context_entries(oracle_t=t)
                    elif lat_mode == "fa":
                        ctx_hat = dets[0].apply(ctx_hat, t, nact)
                    z = ac.encode_context(ctx_hat)
                    if t in (0, onset - 1, onset + 10, onset + 50, T - 2):
                        _td = cm_ < -1.5
                        print(f"[DET] {mode} t={t}: flagged frac {dets[0].flag.float().mean().item():.4f} | whole vector right {(dets[0].flag == _td).all(-1).float().mean().item():.3f}"
                              f" | |true healthy ctx| max {(cm_[~_td].abs().max().item() if (~_td).any() else 0.0):.3f} | ctx_hat motor entries != true "
                              f"{(ctx_hat[:, -nact:] != cm_).float().mean().item():.4f}", flush=True)
                elif lat_mode == "hist":   # 12-11 S7.47 RJF"""))

R.append(("""                        _xcls = os.environ.get("W_XC_LS", "0") == "1" and lat_mode in ("xc", "xcp")   # 12-11 S7.47 E2: estimated context
""", """                        _xcls = (os.environ.get("W_XC_LS", "0") == "1" and lat_mode in ("xc", "xcp")) or (DET and lat_mode in ("det", "detv", "deto", "fa"))   # 12-11 S7.47 E2: estimated context; S7.50 detector
"""))

R.append(("""                unc = ac.calculate_uncertainty_metric(oh)
                tot += rew * alive
""", """                unc = ac.calculate_uncertainty_metric(oh)
                if dets is not None:   # 12-11 S7.50: detector reads the torques of the step just simulated; its flags act from the next step
                    for _dt in dets:
                        _dt.update(t, robot.data.computed_torque[:, act_j], robot.data.applied_torque[:, act_j], alive > 0)
                tot += rew * alive
"""))

R.append(("""            if xc_cnt is not None:
                npz[mode + "_xc_tc"]""", """            if dets is not None:   # 12-11 S7.50
                m["det"] = []
                for i_, _dt in enumerate(dets):
                    _dt.save(npz, mode if i_ == 0 else f"{mode}_v{i_}"); m["det"].append(_dt.summary(u.step_dt))
                print(f"[DET] {mode}:", json.dumps(m["det"]), flush=True)
            if xc_cnt is not None:
                npz[mode + "_xc_tc"]"""))


def patch(s):
    assert "W_DET" not in s, "already patched"
    for a, b in R:
        assert s.count(a) == 1, ("anchor count", s.count(a), a[:80])
        s = s.replace(a, b)
    return s


if __name__ == "__main__":
    P = sys.argv[1]; s = open(P, encoding="utf-8").read()
    t = patch(s)
    if os.path.basename(os.path.dirname(os.path.abspath(P))) == "source" and not os.path.exists(P + ".bak_1211det"):
        shutil.copy2(P, P + ".bak_1211det"); print("backup", P + ".bak_1211det")
    open(P, "w", encoding="utf-8").write(t); print("patched", P, "replacements", len(R))
