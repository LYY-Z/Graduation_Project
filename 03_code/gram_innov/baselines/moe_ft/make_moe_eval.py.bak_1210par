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
        print("[MOE] MoE-FT TorchScript policy:", E("W_MOE_JIT"), "history", MOE_H, flush=True)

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
        return ix
    DUMP = E("W_DUMP", "");''')
rep('xc_buf = None; xc_last_a = None; xc_cnt = None', 'xc_buf = None; xc_last_a = None; xc_cnt = None; moe_h = None')
rep('''                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''', '''                elif lat_mode == "moe":
                    z = zg   # placeholder: the GRAM action is replaced below
                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''')
rep('''                ac.update_distribution(obs, z, rmask)
                a = ac.action_mean.clone()
''', '''                ac.update_distribution(obs, z, rmask)
                a = ac.action_mean.clone()
                if lat_mode in ("moe", "xcmoe"):
                    assert MOE is not None, "set W_MOE_JIT"
                    if lat_mode == "moe":
                        dead_now = (MASK & (t >= onset)) if MASK is not None else torch.zeros((n, nact), dtype=torch.bool, device=dev)
                    else:
                        dead_now = pdead
                    hl_ = (~dead_now).float()
                    fr_ = torch.cat([obs_raw.to(dev).float(), hl_], -1)
                    if moe_h is None:
                        moe_h = torch.zeros((n, MOE_H, fr_.shape[1]), device=dev)
                    moe_h = torch.cat([moe_h[:, 1:], fr_[:, None]], 1)
                    ix_ = moe_idx(hl_, act_leg)
                    a = MOE(torch.cat([moe_h.reshape(n, -1), ix_.float()[:, None]], -1)).clone()
                    if t in (onset - 1, onset, onset + 50, T - 2):
                        print(f"[MOE] {mode} t={t}: expert-index histogram (alive envs) {torch.bincount(ix_[alive > 0], minlength=6).tolist()}"
                              f" | |a| mean {a.abs().mean().item():.3f}", flush=True)
''')
open(dst, "w").write(s)
print("wrote", dst)
