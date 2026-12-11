"""Create moe_eval.py = copy of the server's code/gram_w/source/ca_eval.py + MoE-FT policy modes (12-08).
ca_eval.py itself is not touched. Usage: python make_moe_eval.py <ca_eval.py> <out moe_eval.py>; run the output like
ca_eval (`python -m source.moe_eval` is NOT needed: copy it next to ca_eval only in a private copy of the tree, or run it
with PYTHONPATH=<gram_w root> from any directory; it imports `source.*` and `source.wrench_util`).

Added (everything else = ca_eval: the same B2 fault masks W_DMASK, onset W_ONSET, metrics, json/npz outputs):
  W_MOE_JIT=<exported/policy.pt>   TorchScript MoE-FT actor (train_moe_ft.py export; loads without rsl-rl 5.5.1)
  modes  moe    = MoE-FT actor with the TRUE 16-dim health (1 ok / 0 dead, from the onset step on), expert index from it
                  by the authors' rule (moe_ft_env.expert_index)                       -> evaluation (a)
         xcmoe  = health from the DAgger/EXP-I classifier W_XC_CLF: the name starts with "xc", so ca_eval's own xc
                  branch runs unchanged (warm-up, threshold 0.5, no latch, identification stats xc_tc/xc_tff/xc_fin) and
                  its `pdead` is used as the MoE health; previous action fed to the classifier = the MoE action
                                                                                       -> evaluation (b)
  The GRAM runner is still built from --load_run/--checkpoint (any GRAM Go2-W checkpoint, e.g. EXP-P go2w_pp_s1) because
  ca_eval uses it for bookkeeping; in these modes its action is computed and then REPLACED by the MoE-FT action.
  MoE observation = 5-step history (zeros at the start of each mode, newest last) of [raw policy obs 53 (after ca_eval's
  corruptions, no normaliser), health 16] + expert index = moe_ft_env.MoeFtVecEnv "policy" layout.
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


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
open(dst, "w").write(s)
print("wrote", dst)
