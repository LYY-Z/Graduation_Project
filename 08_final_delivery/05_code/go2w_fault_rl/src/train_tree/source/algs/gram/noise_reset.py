"""12-12 P1-10 (default off; master_plan_v3 P1-10): one-time reset of the policy's action noise at the start of a fine-tune.
new std = cur + frac * (init - cur)   (frac 1.0 = reset to the initial value; 0.5 = halfway, the plan's "减半" variant).
clear_adam: drop the optimizer's moment state of that parameter (default keep)."""
import torch


def reset_noise(ac, s0, frac=1.0, optimizer=None, clear_adam=False):
    ps = dict(ac.named_parameters())
    islog = "log_std" in ps
    p = ps["log_std"] if islog else ps["std"]
    with torch.no_grad():
        cur = p.exp() if islog else p.clone()
        new = cur + frac * (s0 - cur)
        p.copy_(new.log() if islog else new)
    st = "kept"
    if clear_adam and optimizer is not None:
        st = "cleared" if optimizer.state.pop(p, None) is not None else "cleared (was empty)"
    return cur.detach().cpu().tolist(), new.detach().cpu().tolist(), st
