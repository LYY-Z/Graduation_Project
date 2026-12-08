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
        layers = [nn.Linear(OBS + CTX + 1, hidden_dims[0]), activation]
        for i in range(len(hidden_dims)):
            if i == len(hidden_dims) - 1:
                layers.append(nn.Linear(hidden_dims[i], 4))
            else:
                layers += [nn.Linear(hidden_dims[i], hidden_dims[i + 1]), activation]
        self.net = nn.Sequential(*layers)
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
        xo = torch.stack([raw[:, self.fo_p[f]] * self.fo_s[f] for f in range(4)], 0)        # (4, N, 53)
        xo = (xo - mu_f) / sd_f
        xc = torch.stack([ctx[:, self.fc_p[f]] * self.fc_s[f] for f in range(4)], 0)        # (4, N, 30)
        b = self.bit[:, None, None].expand(4, N, 1)
        return torch.cat([xo, xc, b], -1)                                                     # (4, N, 84)

    def forward(self, obs_n, ctx):
        y = self.net(self.frame_inputs(obs_n, ctx))            # (4 legs, N, 4 types)
        y = y * self.out_sign[:, None, :]
        return y.permute(1, 2, 0).reshape(obs_n.shape[0], NA)  # (N, type*4 + leg)
