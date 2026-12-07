"""Create moe_eval.py = copy of scripts/cmap/ca_eval.py + MoE-FT policy modes (12-08). ca_eval.py itself is not touched.
Usage: python make_moe_eval.py <path/to/ca_eval.py> <out/moe_eval.py>

Added (everything else = ca_eval, i.e. the same B2 fault masks, onset, metrics and json/npz outputs):
  W_MOE_JIT=<exported/policy.pt>   TorchScript MoE-FT actor (train_moe_ft.py export; loads without rsl-rl 5.5.1)
  modes  moe    = MoE-FT actor with the TRUE 16-dim health (1 ok / 0 dead, from the onset step on) and the expert index
                  computed from it by the authors' rule (moe_ft_env.expert_index)
         moexc  = same, health from the EXP-I/DAgger classifier W_XC_CLF (thresh 0.5, no latch; same input as mode xc:
                  last 16 raw observations + previous action)
  The GRAM runner is still built from --load_run/--checkpoint (any GRAM Go2-W checkpoint, e.g. EXP-P) because ca_eval
  uses it for bookkeeping; in the moe modes its action is computed and then REPLACED by the MoE-FT action.
  MoE observation = 5-step history (zeros at the start of each mode, newest last) of [raw policy obs 53 (after ca_eval's
  corruptions, no normaliser), health 16] + expert index; same layout as moe_ft_env.MoeFtVecEnv "policy".
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)


rep('    DUMP = E("W_DUMP", "")',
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
    DUMP = E("W_DUMP", "")''')
rep('xc_buf = None; xc_last_a = None', 'xc_buf = None; xc_last_a = None; moe_h = None; moe_cnt = None')
rep('''                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''', '''                elif lat_mode in ("moe", "moexc"):
                    z = zg   # placeholder: the GRAM action is replaced below
                elif lat_mode == "zero":
                    z = torch.zeros_like(zg)''')
rep('''                ac.update_distribution(obs, z, rmask)
                a = ac.action_mean.clone()
''', '''                ac.update_distribution(obs, z, rmask)
                a = ac.action_mean.clone()
                if lat_mode in ("moe", "moexc"):
                    if lat_mode == "moe":
                        dead_now = (MASK & (t >= onset)) if MASK is not None else torch.zeros((n, nact), dtype=torch.bool, device=dev)
                    else:
                        if xc_last_a is None:
                            xc_last_a = torch.zeros((n, nact), device=dev)
                        f_ = torch.cat([obs_raw.to(dev).float(), xc_last_a], -1)
                        xc_buf = f_[:, None].repeat(1, XC["H"], 1) if xc_buf is None else torch.cat([xc_buf[:, 1:], f_[:, None]], 1)
                        dead_now = torch.sigmoid(XC["net"](((xc_buf - XC["mu"]) / XC["sd"]).reshape(n, -1))) > 0.5
                    hl_ = (~dead_now).float()
                    fr_ = torch.cat([obs_raw.to(dev).float(), hl_], -1)
                    if moe_h is None:
                        moe_h = torch.zeros((n, MOE_H, fr_.shape[1]), device=dev); moe_cnt = torch.zeros((n, 6), device=dev)
                    moe_h = torch.cat([moe_h[:, 1:], fr_[:, None]], 1)
                    ix_ = moe_idx(hl_, act_leg)
                    moe_cnt[torch.arange(n, device=dev), ix_] += alive
                    a = MOE(torch.cat([moe_h.reshape(n, -1), ix_.float()[:, None]], -1)).clone()
                    if t in (onset - 1, onset, onset + 50, T - 2):
                        print(f"[MOE] {mode} t={t}: expert-index histogram (alive envs) {torch.bincount(ix_[alive > 0], minlength=6).tolist()}"
                              f" | |a| mean {a.abs().mean().item():.3f}", flush=True)
''')
rep('''                if lat_mode == "xc":
                    xc_last_a = a.float().clone()''', '''                if lat_mode in ("xc", "moexc"):
                    xc_last_a = a.float().clone()''')
open(dst, "w").write(s)
print("wrote", dst)
