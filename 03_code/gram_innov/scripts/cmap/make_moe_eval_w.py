"""12-13 S7.70 (coordinator items 1-4): MoE-FT evaluation for the NEW evaluation caliber.
Creates code/gram_w/source/ca_eval_moe.py = copy of the CURRENT code/gram_w/source/ca_eval.py + the MoE-FT policy modes.
ca_eval.py itself is not touched (read only). Every replacement point is an exact-match assert: if ca_eval.py changes
at one of them, generation fails loudly instead of producing a silently different script.

Replacement points PAR_REPS = byte-identical to moe_ws/moe_ft/make_moe_eval_par.py (12-10 parity version, the generator
of the moe_eval.py that produced the old MOE200_* numbers; old moe_eval.py == par(ca_eval.py.bak_1211xcls), md5 checked
by ut_moe_eval_w.py). EXTRA_REPS (12-13, bookkeeping only, no effect on actions or metrics): json fields moe_input /
moe_env (MOEFT_* and GRAM_* switches) so every result says which input the MoE read.

New-caliber switches W_P0, W_P0_PASSIVE, W_P0_ENVSEED, W_DET, W_P0_DEPDET, W_TERMBASE come unchanged from the current
ca_eval.py (they are generic: env seeding, passive resistance, base-contact termination, P0Rec window sums are written
for every mode; detector / deploy-context code only runs in modes det / detv / deto / fa / dep, never in mode moe).
Mode for the MoE: "moe" (true health from the onset on) -> npz keys "moe_*", json modes["moe"].
INPUT: the MoE reads PRIVILEGED inputs (true base linear velocity, MOEFT_LINVEL=1, and the true failure mask); it reads no
GRAM context. All numbers from this script are "privileged-input readings" (特权输入下的读数).
Usage: python make_moe_eval_w.py <ca_eval.py> <out.py> [--par-only]   (--par-only: only PAR_REPS, for the unit test)
Run the output from code/gram_w as `python -u -m source.ca_eval_moe ...` (the name contains "source.ca_eval", so the
slot guards of d1_worker*.sh count it as one of our GPU processes).
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
PAR_ONLY = "--par-only" in sys.argv
s = open(src).read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


# ---------------- PAR_REPS: copied verbatim from moe_ws/moe_ft/make_moe_eval_par.py (12-10) ----------------
rep('    DUMP = E("W_DUMP", "");',
    '''    MOE = None
    if E("W_MOE_JIT", ""):   # 12-08 MoE-FT baseline (moe_eval.py)
        MOE = torch.jit.load(E("W_MOE_JIT"), map_location="cuda:0"); MOE.eval()
        MOE_H = int(E("MOEFT_HIST", "5"))
        MOE_NE = int(E("MOEFT_NUM_EXPERTS", "6")); MOE_LV = E("MOEFT_LINVEL", "0") == "1"
        MOE_CLIP = float(E("MOEFT_ACT_CLIP", "0")); MOE_EMA = float(E("MOEFT_ACT_EMA", "0"))
        print("[MOE] MoE-FT TorchScript policy:", E("W_MOE_JIT"), "history", MOE_H, f"| 12-10 parity: experts {MOE_NE}, linvel {MOE_LV}, "
              f"action clip {MOE_CLIP}, EMA {MOE_EMA} (last-action obs = clamped action when clip or EMA is on)", flush=True)

    def moe_idx(health_, act_leg_):
        dead_ = health_ < 0.5
        ld = torch.zeros((health_.shape[0], 4), dtype=torch.bool, device=health_.device)
        for a__ in range(health_.shape[1]):
            ld[:, int(act_leg_[a__])] |= dead_[:, a__]
        nd = ld.sum(1); ix = torch.zeros(health_.shape[0], dtype=torch.long, device=health_.device)
        ix[(ld[:, 0] | ld[:, 1]) & (nd == 1)] = 1
        ix[(ld[:, 2] | ld[:, 3]) & (nd == 1)] = 2
        ix[ld[:, 2] & ld[:, 3] & (nd == 2)] = 3
        ix[((ld[:, 0] & ld[:, 2]) | (ld[:, 1] & ld[:, 3])) & (nd == 2)] = 4
        ix[((ld[:, 0] & ld[:, 3]) | (ld[:, 1] & ld[:, 2])) & (nd == 2)] = 5
        if int(E("MOEFT_NUM_EXPERTS", "6")) == 4:   # 12-10 parity with moe_ft_env.expert_index (published policy: 4 experts)
            ix[ix >= 4] = 0
        return ix
    DUMP = E("W_DUMP", "");''')
rep('xc_buf = None; xc_last_a = None; xc_cnt = None', 'xc_buf = None; xc_last_a = None; xc_cnt = None; moe_h = None; moe_f = None; moe_lc = None')
rep('''                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''', '''                elif lat_mode == "moe":
                    z = zg   # placeholder: the GRAM action is replaced below
                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''')
rep('''                    ac.update_distribution(obs, z, rmask)
                    a = ac.action_mean.clone()
''', '''                    ac.update_distribution(obs, z, rmask)
                    a = ac.action_mean.clone()
                    if lat_mode in ("moe", "xcmoe"):
                        assert MOE is not None, "set W_MOE_JIT"
                        if lat_mode == "moe":
                            dead_now = (MASK & (t >= onset)) if MASK is not None else torch.zeros((n, nact), dtype=torch.bool, device=dev)
                        else:
                            dead_now = pdead
                        hl_ = (~dead_now).float()
                        o_ = obs_raw.to(dev).float()
                        moe_pipe = MOE_CLIP > 0 or MOE_EMA > 0
                        if moe_pipe:   # 12-10 parity: the policy saw the CLAMPED previous action as its last action (0 at start)
                            if moe_lc is None:
                                moe_lc = torch.zeros((n, nact), device=dev); moe_f = torch.zeros((n, nact), device=dev)
                            o_ = o_.clone(); o_[:, -nact:] = moe_lc
                        if MOE_LV:     # 12-10 parity: true base linear velocity in front of the observation (moe_ft_env._build)
                            o_ = torch.cat([robot.data.root_lin_vel_b.to(dev).float(), o_], -1)
                        fr_ = torch.cat([o_.clamp(-100.0, 100.0), hl_], -1)
                        if moe_h is None:
                            moe_h = torch.zeros((n, MOE_H, fr_.shape[1]), device=dev)
                        moe_h = torch.cat([moe_h[:, 1:], fr_[:, None]], 1)
                        ix_ = moe_idx(hl_, act_leg)
                        a = MOE(torch.cat([moe_h.reshape(n, -1), ix_.float()[:, None]], -1)).clone()
                        if moe_pipe:   # 12-10 parity: authors' order clamp -> EMA; the env gets the filtered action
                            a_c_ = torch.clamp(a, -MOE_CLIP, MOE_CLIP) if MOE_CLIP > 0 else a
                            moe_f = MOE_EMA * a_c_ + (1.0 - MOE_EMA) * moe_f if MOE_EMA > 0 else a_c_
                            moe_lc = a_c_.clone(); a = moe_f.clone()
                        if t in (onset - 1, onset, onset + 50, T - 2):
                            print(f"[MOE] {mode} t={t}: expert-index histogram (alive envs) {torch.bincount(ix_[alive > 0], minlength=6).tolist()}"
                                  f" | |a| mean {a.abs().mean().item():.3f}", flush=True)
''')
# ---------------- EXTRA_REPS (12-13 S7.70): labels only ----------------
if not PAR_ONLY:
    rep('''    res["cmap_env"] = {k: v for k, v in os.environ.items() if k.startswith("W_") or k == "WRENCH"}
''', '''    res["cmap_env"] = {k: v for k, v in os.environ.items() if k.startswith("W_") or k == "WRENCH"}
    if MOE is not None:   # 12-13 S7.70 ca_eval_moe: which input the MoE read (privileged) + its switches
        res["moe_input"] = ("PRIVILEGED (特权输入下的读数): true base linear velocity (MOEFT_LINVEL=1) + health mask (mode moe: true "
                            "failure mask from the onset on; xcmoe: classifier); no GRAM context. GRAM runner = bookkeeping only")
        res["moe_env"] = {k: v for k, v in os.environ.items() if k.startswith("MOEFT_") or k.startswith("GRAM_")}
''')
    rep('''        print("[MOE] MoE-FT TorchScript policy:", E("W_MOE_JIT"), "history", MOE_H,''',
        '''        assert E("GRAM_LEGSHARE", "0") != "1", "ca_eval_moe: GRAM_LEGSHARE is a GRAM-model switch; the bookkeeping runner is go2w_pp_s1"
        print("[MOE] ca_eval_moe (12-13 S7.70, from the current ca_eval.py); input PRIVILEGED: true lin vel + health mask, no GRAM context", flush=True)
        print("[MOE] MoE-FT TorchScript policy:", E("W_MOE_JIT"), "history", MOE_H,''')
open(dst, "w").write(s)
print("wrote", dst, "(par-only)" if PAR_ONLY else "")
