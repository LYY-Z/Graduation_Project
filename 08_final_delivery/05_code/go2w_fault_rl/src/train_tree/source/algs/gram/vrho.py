"""12-12 V-rho diagnostic (master plan v3, branch B supplement item 9; cause_analysis §7.58), default off: GRAM_TEACH_RHO=<rho> | inf.
Per minibatch, actor parameters P = actor.net (all tensors) + log_std ("whole actor", same set as grad_meas.py group "all"):
  g_rl   = grad of the loss WITHOUT the teacher term (surrogate - entropy; the value loss does not reach P),
  g_imit = grad of the teacher term (beta * mean ||mu - teacher||^2),
  applied gradient on P = g_rl + s * g_imit, s = min(1, rho * ||g_rl|| / ||g_imit||) (plain numbers, no gradient through s).
  rho = inf: the original code path is kept unchanged (loss + teacher term, one backward); g_imit is measured by an extra
  autograd.grad call before it (does not touch .grad), g_rl for the log = total - g_imit.
The cap is applied to .grad BEFORE the update()'s clip_grad_norm_ calls (which act only on the first minibatch after process start).
Per-iteration log line [VRHO] (runner, after update): minibatch means of ||g_rl|| and ||g_imit|| for the last layer (head) and the
rest, ratio ||g_imit|| / ||g_rl|| on the head raw and after s, s mean / min, s * beta, lr, mean KL (the adaptive-lr KL of each
minibatch), mean Adam exp_avg_sq of the head, per-teacher imitation distance of this iteration (direct / mirror) and their mean."""
import math
import os

import torch


def _norm(gs):
    return float(torch.sqrt(sum((g.double() ** 2).sum() for g in gs))) if gs else 0.0


class VRho:
    def __init__(self, alg, rho):
        self.rho = float(rho); self.inf = math.isinf(self.rho)
        ac = alg.actor_critic
        lin = [m for m in ac.actor.net if isinstance(m, torch.nn.Linear)]
        self.head = list(lin[-1].parameters()); hid = {id(p) for p in self.head}
        self.rest = [p for p in ac.actor.net.parameters() if id(p) not in hid] + [ac.log_std]
        self.P = self.rest + self.head; self.nr = len(self.rest)
        self.prev = None; self.reset()
        print(f"[VRHO] GRAM_TEACH_RHO={rho}: applied actor gradient = g_rl + s * g_imit, s = min(1, rho * |g_rl| / |g_imit|) over "
              f"{len(self.P)} actor tensors (head {len(self.head)}, rest {self.nr} incl. log_std); "
              f"{'original single backward kept (rho = inf)' if self.inf else 'two gradients per minibatch'}; cap before the clip calls", flush=True)

    def reset(self):
        self.a = dict(n=0, rl_h=0.0, rl_r=0.0, im_h=0.0, im_r=0.0, rl=0.0, im=0.0, s=0.0, smin=1.0, rh=0.0, rh_eff=0.0, kl=0.0, nkl=0)

    def kl_add(self, kl_mean):
        self.a["kl"] += float(kl_mean); self.a["nkl"] += 1

    def backward(self, loss, tlv):
        """replaces loss.backward(); loss excludes the teacher term when rho is finite, includes it when rho = inf."""
        P = self.P; z = lambda gs: [torch.zeros_like(p) if g is None else g for p, g in zip(P, gs)]
        if self.inf:
            gi = z(torch.autograd.grad(tlv, P, retain_graph=True, allow_unused=True))
            loss.backward()
            gr = [(torch.zeros_like(p) if p.grad is None else p.grad) - g for p, g in zip(P, gi)]
            s = 1.0
        else:
            loss.backward(retain_graph=True)
            gr = [torch.zeros_like(p) if p.grad is None else p.grad.clone() for p in P]
            gi = z(torch.autograd.grad(tlv, P, allow_unused=True))
            nr_, ni_ = _norm(gr), _norm(gi)
            s = min(1.0, self.rho * nr_ / ni_) if ni_ > 0 else 1.0
            for p, g in zip(P, gi):
                if p.grad is None:
                    p.grad = s * g
                else:
                    p.grad.add_(g, alpha=s)
        k = self.nr; a = self.a
        rl_h, rl_r, im_h, im_r = _norm(gr[k:]), _norm(gr[:k]), _norm(gi[k:]), _norm(gi[:k])
        a["n"] += 1; a["rl_h"] += rl_h; a["rl_r"] += rl_r; a["im_h"] += im_h; a["im_r"] += im_r
        a["rl"] += _norm(gr); a["im"] += _norm(gi); a["s"] += s; a["smin"] = min(a["smin"], s)
        a["rh"] += im_h / max(rl_h, 1e-12); a["rh_eff"] += s * im_h / max(rl_h, 1e-12)
        self.last = dict(s=s, gr=gr, gi=gi)
        return s

    def report(self, it, alg):
        a = self.a; n = max(a["n"], 1); TL = alg.teach
        st = [alg.optimizer.state.get(p, {}).get("exp_avg_sq") for p in self.head]
        v2 = float(torch.cat([x.reshape(-1) for x in st if x is not None]).mean()) if any(x is not None for x in st) else float("nan")
        pt = ""
        pa = getattr(TL, "pacc", None)
        if pa is not None:
            cur = pa.clone(); d = cur - self.prev if (self.prev is not None and bool((cur[..., 1] >= self.prev[..., 1]).all())) else cur
            self.prev = cur
            m = d[..., 0] / d[..., 1].clamp(min=1)
            vals = [float(m[i, j]) for i in range(len(TL.names)) for j in (0, 1) if d[i, j, 1] > 0]
            pt = (" | per-teacher dist (direct/mirror) " + " ".join(f"{nm} {float(m[i, 0]):.3f}/{float(m[i, 1]):.3f}" for i, nm in enumerate(TL.names))
                  + f" | mean over {len(vals)} combos {sum(vals) / max(len(vals), 1):.4f}")
        print(f"[VRHO] it {it}: rho {self.rho} | |g_rl| head {a['rl_h'] / n:.4f} rest {a['rl_r'] / n:.4f} all {a['rl'] / n:.4f} | "
              f"|g_imit| head {a['im_h'] / n:.4f} rest {a['im_r'] / n:.4f} all {a['im'] / n:.4f} | head ratio imit/rl raw {a['rh'] / n:.3f} "
              f"after s {a['rh_eff'] / n:.3f} | s mean {a['s'] / n:.4f} min {a['smin']:.4f} s*beta {a['s'] / n * TL.beta:.4f} | "
              f"lr {alg.learning_rate:.3e} | KL mean {a['kl'] / max(a['nkl'], 1):.5f} | head Adam exp_avg_sq mean {v2:.4e} | "
              f"minibatches {a['n']}" + pt, flush=True)
        self.reset()
