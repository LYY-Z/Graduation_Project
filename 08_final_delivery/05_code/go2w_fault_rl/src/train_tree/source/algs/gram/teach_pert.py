"""12-12 A3-d (default off, GRAM_TEACH_PERT=1): per-teacher imitation distance. per_teacher_sums(mu, tgt, masks) ->
(n_teachers, 2 sides [direct, mirror], 2 [sum of ||mu - tgt||^2 over the 16 actions, sample count]) for one minibatch;
masks = TeachLoss.masks(ctx) = [(direct mask, mirror mask)] per teacher. No gradient."""
import torch


@torch.no_grad()
def per_teacher_sums(mu, tgt, masks):
    e = (mu - tgt).pow(2).sum(-1)
    out = torch.zeros(len(masks), 2, 2)
    for i, (d_, m_) in enumerate(masks):
        for s, mk in enumerate((d_, m_)):
            if mk.any():
                out[i, s, 0] = float(e[mk].sum()); out[i, s, 1] = float(mk.sum())
    return out
