"""Numpy re-implementation of the deployed (deterministic) forward pass of the three actor networks.

Source of truth on the training server: algs/gram/gram_actor_critic.py and algs/gram/legshare.py; the call sequence is the
one of ca_eval.py mode 'dep' (normalise obs -> encode deploy context -> action mean, clamped to +-20). Checked against the
original code by check_policy.py.
"""
import numpy as np

NETS = ("phc", "msym", "lsc")   # plain / left-right mirror-averaged / shared-leg


def _perm(lp):
    return [T * 4 + lp[L] for T in range(4) for L in range(4)]


def _maps():
    out = {}
    for nm, lp, sg, glob in (("M", [1, 0, 3, 2], [-1, 1, 1, 1], [-1, 1, -1, 1, -1, 1, 1, -1, -1]),
                             ("S", [2, 3, 0, 1], [1, 1, 1, 1], [1] * 9)):
        pm = _perm(lp)
        sv = [sg[T] for T in range(4) for _ in range(4)]
        op = list(range(9)) + [9 + i for i in pm[:12]] + [21 + i for i in pm] + [37 + i for i in pm]
        os_ = glob + sv[:12] + sv + sv
        cp = [0, 1] + [2 + i for i in pm[:12]] + [14 + i for i in pm]
        cs = [1, 1] + sv[:12] + [1] * 16
        out[nm] = tuple(np.array(a) for a in (op, os_, cp, cs))
    out["I"] = (np.arange(53), np.ones(53), np.arange(30), np.ones(30))
    a, b = out["M"], out["S"]   # SM: first M, then S
    out["SM"] = (a[0][b[0]], a[1][b[0]] * b[1], a[2][b[2]], a[3][b[2]] * b[3])
    return out


def _elu(x):
    return np.where(x > 0, x, np.expm1(np.minimum(x, 0)))


def _mlp(layers, x):
    for W, b in layers[:-1]:
        x = _elu(x @ W.T + b)
    W, b = layers[-1]
    return x @ W.T + b


class Policy:
    def __init__(self, net, npz_path):
        assert net in NETS
        self.net = net
        z = np.load(npz_path)

        def layers(prefix, idx):
            return [(z[f"{prefix}.{i}.weight"].astype(np.float32), z[f"{prefix}.{i}.bias"].astype(np.float32)) for i in idx]

        self.actor = layers("actor.net" if net == "lsc" else "actor", (0, 2, 4, 6))
        self.enc = None if net == "lsc" else layers("context_encoder", (0, 2, 4))
        self.mean = z["norm_mean"].reshape(53).astype(np.float32)
        self.sd = z["norm_std"].reshape(53).astype(np.float32) + np.float32(z["norm_eps"])
        m = _maps()
        self.maps = {k: (v[0], v[1].astype(np.float32), v[2], v[3].astype(np.float32)) for k, v in m.items()}
        frames = [self.maps[k] for k in ("I", "M", "S", "SM")]   # FL, FR, RL, RR
        self.frames = frames
        self.mu_f = np.mean([self.mean[f[0]] * f[1] for f in frames], axis=0, dtype=np.float32)
        self.sd_f = np.mean([self.sd[f[0]] for f in frames], axis=0, dtype=np.float32)
        self.out_sign = np.array([[-1 if (T == 0 and L in (1, 3)) else 1 for T in range(4)] for L in range(4)], np.float32)

    def __call__(self, obs_raw, ctx):
        """obs_raw (N, 53) raw observation, ctx (N, 30) deployable context -> (N, 16) action mean."""
        o = np.asarray(obs_raw, np.float32)
        c = np.asarray(ctx, np.float32)
        on = (o - self.mean) / self.sd
        N = o.shape[0]
        if self.net == "lsc":
            raw = on * self.sd + self.mean
            x = np.stack([np.concatenate([(raw[:, f[0]] * f[1] - self.mu_f) / self.sd_f, c[:, f[2]] * f[3],
                                          np.full((N, 1), float(leg >= 2), np.float32)], 1)
                          for leg, f in enumerate(self.frames)], 0)          # (4, N, 84)
            y = _mlp(self.actor, x.reshape(4 * N, 84)).reshape(4, N, 4) * self.out_sign[:, None, :]
            a = y.transpose(1, 2, 0).reshape(N, 16)
        else:
            a = _mlp(self.actor, np.concatenate([on, _mlp(self.enc, c)], 1))
            if self.net == "msym":
                op, os_, cp, cs = self.maps["M"]
                om = ((on * self.sd + self.mean)[:, op] * os_ - self.mean) / self.sd
                am = _mlp(self.actor, np.concatenate([om, _mlp(self.enc, c[:, cp] * cs)], 1))
                ap = op[21:37] - 21
                a = 0.5 * (a + am[:, ap] * os_[21:37])
        return np.clip(a, -20.0, 20.0)
