# 12-08 S2 (coordinator's design): one MLP shared by the four legs (switch GRAM_LEGSHARE=1, default off).
# The same MLP is applied 4 times, once per leg, each time on the full observation + context re-expressed in that
# leg's frame, and outputs only that leg's 4 actions (hip, thigh, knee, wheel).
#   frame FL: identity; FR: left-right mirror M (validated in P8); RL: front-rear swap S (FL<->RL, FR<->RR, NO sign
#   flips); RR: S(M(x)). In every frame the FL slot is the own leg, FR slot the lateral neighbour, RL slot the
#   longitudinal neighbour, RR slot the diagonal leg (joint-type-major layout kept, i.e. a fixed permutation of the
#   coordinator's [global; own; lateral; longitudinal; diagonal; per-joint ctx; other ctx] layout).
#   Extra input bit: own leg front (0) / rear (1). Input 53 + 30 + 1 = 84. Outputs mapped back; hip sign flipped back
#   for right legs. Normalization: the stored observation is un-normalized with the runner's normalizer, re-expressed
#   in the frame, then normalized with ONE statistic (the runner statistics averaged over the 4 frames), so that the
#   policy is exactly left-right equivariant in raw space.
import os

import torch
import torch.nn as nn

OBS, CTX, NA = 53, 30, 16


def _joint_map(lp, sg):
    pm = [T * 4 + lp[L] for T in range(4) for L in range(4)]
    sv = [sg[T] for T in range(4) for L in range(4)]
    return pm, sv


def _maps():
    out = {}
    for nm, lp, sg, glob in (("M", [1, 0, 3, 2], [-1, 1, 1, 1], [-1, 1, -1, 1, -1, 1, 1, -1, -1]),
                             ("S", [2, 3, 0, 1], [1, 1, 1, 1], [1] * 9)):
        pm, sv = _joint_map(lp, sg)
        op = list(range(9)) + [9 + i for i in pm[:12]] + [21 + i for i in pm] + [37 + i for i in pm]
        os_ = glob + sv[:12] + sv + sv
        cp = [0, 1] + [2 + i for i in pm[:12]] + [14 + i for i in pm]
        cs = [1, 1] + sv[:12] + [1] * 16
        out[nm] = (op, os_, cp, cs)
    return out


def _compose(a, b):
    """y = b(a(x)) for index/sign maps a, b: x[:, pa][:, pb] * sa[pb] * sb."""
    pa, sa = a
    pb, sb = b
    return [pa[i] for i in pb], [sa[i] * s for i, s in zip(pb, sb)]


class LegShareActor(nn.Module):
    def __init__(self, hidden_dims, activation):
        super().__init__()
        # 12-09 S7.18 GRAM_LEGSHARE_FR=1 (default off): all hidden layers shared by the 4 legs, the final linear layer
        # duplicated: outputs 0:4 = front-pair head (FL, FR), 4:8 = rear-pair head (RL, RR); left-right still shares.
        # Implemented as one Linear(h, 8) so that the GRAM init (xavier on actor[-1]) covers both heads.
        self.fr = os.environ.get("GRAM_LEGSHARE_FR", "0") == "1"
        layers = [nn.Linear(OBS + CTX + 1, hidden_dims[0]), activation]
        for i in range(len(hidden_dims)):
            if i == len(hidden_dims) - 1:
                layers.append(nn.Linear(hidden_dims[i], 8 if self.fr else 4))
            else:
                layers += [nn.Linear(hidden_dims[i], hidden_dims[i + 1]), activation]
        self.net = nn.Sequential(*layers)
        if self.fr:
            npar = sum(p.numel() for p in self.net.parameters()); nlast = sum(p.numel() for p in self.net[-1].parameters())
            print(f"[LS-FR] GRAM_LEGSHARE_FR=1: shared trunk {npar - nlast} params; last layer Linear({hidden_dims[-1]}, 8) = "
                  f"front head {nlast // 2} + rear head {nlast // 2} params (single head would be {nlast // 2}); total actor {npar}", flush=True)
        self._norm = [None]   # runner's obs normalizer (list: not registered as a submodule, not saved twice)
        m = _maps()
        idO, idC = (list(range(OBS)), [1] * OBS), (list(range(CTX)), [1] * CTX)
        MO, MC = (m["M"][0], m["M"][1]), (m["M"][2], m["M"][3])
        SO, SC = (m["S"][0], m["S"][1]), (m["S"][2], m["S"][3])
        frames_o = [idO, MO, SO, _compose(MO, SO)]   # FL, FR, RL, RR
        frames_c = [idC, MC, SC, _compose(MC, SC)]
        self.register_buffer("fo_p", torch.tensor([f[0] for f in frames_o]), persistent=False)
        self.register_buffer("fo_s", torch.tensor([f[1] for f in frames_o], dtype=torch.float32), persistent=False)
        self.register_buffer("fc_p", torch.tensor([f[0] for f in frames_c]), persistent=False)
        self.register_buffer("fc_s", torch.tensor([f[1] for f in frames_c], dtype=torch.float32), persistent=False)
        self.register_buffer("bit", torch.tensor([0.0, 0.0, 1.0, 1.0]), persistent=False)
        # 12-18 G34 GRAM_LS_FIXED=1 (default off; reviewer's "shared-fixed" control): the 4 input rows are I, M, I, M instead of
        # I, M, S, SM, i.e. the rear legs read the observation / context in the front-first order (no front-rear swap); left-right
        # mirror, front/rear bit, output back-mapping and the normalization statistic (still averaged over the 4 frames I, M, S, SM,
        # fo_p / fo_s) are unchanged. Only the indices that build the inputs change (fi_p / fi_s, fci_p / fci_s).
        self.fixed = os.environ.get("GRAM_LS_FIXED", "0") == "1"
        if self.fixed:
            fin_o = [idO, MO, idO, MO]
            fin_c = [idC, MC, idC, MC]
            self.register_buffer("fi_p", torch.tensor([f[0] for f in fin_o]), persistent=False)
            self.register_buffer("fi_s", torch.tensor([f[1] for f in fin_o], dtype=torch.float32), persistent=False)
            self.register_buffer("fci_p", torch.tensor([f[0] for f in fin_c]), persistent=False)
            self.register_buffer("fci_s", torch.tensor([f[1] for f in fin_c], dtype=torch.float32), persistent=False)
            print("[LSFIX] GRAM_LS_FIXED=1: shared-fixed input rows (FL, FR, RL, RR) = (I, M, I, M); bit (0, 0, 1, 1); "
                  "normalization statistic over (I, M, S, SM) as before", flush=True)
        if os.environ.get("GRAM_LS_NOBIT", "0") == "1":   # 12-08 S2b (coordinator "why" test): front/rear bit set to 0 for all legs
            self.bit.zero_(); print("[LS] GRAM_LS_NOBIT=1: front/rear bit = 0 for all legs", flush=True)
        # back-mapping: action index T*4+L takes output T of leg L's frame; hip sign -1 for right legs (FR, RR)
        self.register_buffer("out_sign", torch.tensor([[-1.0 if (T == 0 and L in (1, 3)) else 1.0 for T in range(4)] for L in range(4)]), persistent=False)
        self.register_buffer("type_idx", torch.tensor([T for T in range(4) for _ in range(4)]), persistent=False)

    def __getitem__(self, i):   # so that GRAM's init code can reach self.actor[-1]
        return self.net[i]

    def frame_inputs(self, obs_n, ctx):
        n = self._norm[0]
        if n is not None and hasattr(n, "_mean"):
            mu, sd = n._mean.reshape(-1), n._std.reshape(-1) + n.eps
            raw = obs_n * sd + mu
            mu_f = (mu[self.fo_p] * self.fo_s).mean(0)
            sd_f = sd[self.fo_p].mean(0)
        else:
            raw, mu_f, sd_f = obs_n, torch.zeros(OBS, device=obs_n.device), torch.ones(OBS, device=obs_n.device)
        N = obs_n.shape[0]
        if self.fixed:   # 12-18 G34 GRAM_LS_FIXED: input rows I, M, I, M (statistic mu_f / sd_f above unchanged)
            op_, os_, cp_, cs_ = self.fi_p, self.fi_s, self.fci_p, self.fci_s
        else:
            op_, os_, cp_, cs_ = self.fo_p, self.fo_s, self.fc_p, self.fc_s
        xo = torch.stack([raw[:, op_[f]] * os_[f] for f in range(4)], 0)        # (4, N, 53)
        xo = (xo - mu_f) / sd_f
        xc = torch.stack([ctx[:, cp_[f]] * cs_[f] for f in range(4)], 0)        # (4, N, 30)
        b = self.bit[:, None, None].expand(4, N, 1)
        return torch.cat([xo, xc, b], -1)                                                     # (4, N, 84)

    def forward(self, obs_n, ctx):
        y = self.net(self.frame_inputs(obs_n, ctx))            # (4 legs, N, 4 types)   [FR: (4 legs, N, 8)]
        if self.fr:   # legs FL, FR use the front head (0:4), RL, RR the rear head (4:8)
            y = torch.cat([y[:2, :, :4], y[2:, :, 4:]], 0)
        y = y * self.out_sign[:, None, :]
        return y.permute(1, 2, 0).reshape(obs_n.shape[0], NA)  # (N, type*4 + leg)
