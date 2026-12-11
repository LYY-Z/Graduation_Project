# -*- coding: utf-8 -*-
"""12-11 §7.47 item 4 D1 (X1c) patch for gram_ppo.py (in place; caller makes the .bak copy). Default-off diagnostic:
  GRAM_SYM_RATIO_PROBE=N (needs GRAM_SYM_AUG=1): on updates 0, N, 2N, ... print, for the first minibatch of epoch 1 (before any
  optimizer step of this update) and the first minibatch of epoch 2 (after num_mini_batches steps): PPO ratio mean and 5 / 95 %
  percentiles and mean clipped surrogate separately for the original and the mirrored half, plus the mirror metric on the batch
  (mean |mu(Mo) - M mu(o)| and mean squared). Printing only; no change to the update. Unset = code path unchanged.
Usage: patch_symprobe.py <gram_ppo.py>"""
import sys

A1 = """        if getattr(self, "sym", None) is not None and self.sym.isfix:   # 12-09 §7.21 B: old-policy snapshot (no step taken yet)
"""
S1 = """        if getattr(self, "sym", None) is not None and int(os.environ.get("GRAM_SYM_RATIO_PROBE", "0")) > 0:   # 12-11 S7.47 X1c probe counters
            self.sym.pr_mb = -1; self.sym.pr_upd = getattr(self.sym, "pr_upd", -1) + 1
"""
A2 = """                    _SYM.loss_acc += (mu_batch[B_:2 * B_] - _SYM.act(mu_batch[:B_])).pow(2).mean().item(); _SYM.loss_n += 1
"""
S2 = """                    _PRN = int(os.environ.get("GRAM_SYM_RATIO_PROBE", "0"))
                    if _PRN > 0:   # 12-11 S7.47 X1c ratio probe (printing only)
                        _SYM.pr_mb += 1
                        if _SYM.pr_upd % _PRN == 0 and _SYM.pr_mb in (0, self.num_mini_batches):
                            from source.algs.gram.sym_probe import half_stats as _hs
                            _st = _hs(actions_log_prob_batch, old_actions_log_prob_batch, advantages_batch, B_, self.clip_param)
                            _dm = mu_batch[B_:2 * B_] - _SYM.act(mu_batch[:B_])
                            print(f"[SYMPROBE] update {_SYM.pr_upd} minibatch {_SYM.pr_mb} ({'before any step' if _SYM.pr_mb == 0 else 'after ' + str(_SYM.pr_mb) + ' steps'}; ISFIX {int(_SYM.isfix)}): "
                                  f"ratio mean / p5 / p95 / clipped surrogate: original {_st['orig'][0]:.4f} / {_st['orig'][1]:.4f} / {_st['orig'][2]:.4f} / {_st['orig'][3]:+.5f} | "
                                  f"mirrored {_st['mirr'][0]:.4f} / {_st['mirr'][1]:.4f} / {_st['mirr'][2]:.4f} / {_st['mirr'][3]:+.5f} | "
                                  f"mirror metric mean|mu(Mo)-M mu(o)| {_dm.abs().mean().item():.5f} mean sq {_dm.pow(2).mean().item():.5f}", flush=True)
"""

if __name__ == "__main__":
    P = sys.argv[1]
    p = open(P, encoding="utf-8").read()
    assert p.count(A1) == 1 and p.count(A2) == 1 and "GRAM_SYM_RATIO_PROBE" not in p, (p.count(A1), p.count(A2))
    p = p.replace(A1, S1 + A1).replace(A2, S2 + A2)
    open(P, "w", encoding="utf-8").write(p)
    print("patched", P)
