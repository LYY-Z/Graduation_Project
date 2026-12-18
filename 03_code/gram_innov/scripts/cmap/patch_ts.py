"""12-13 coordinator (c): GRAM_TEACH_FAST=1 (default off) in TeachLoss. Same teacher forwards on the same sample subsets in the same order
(so the same targets and the same RNG consumption by ac.act), but the masks of all teachers are stacked once, the subset indices come
from ONE nonzero + ONE host transfer per minibatch (instead of ~30 host syncs per teacher from .any() / boolean indexing / float(sum)),
and the per-teacher imitation sums (GRAM_TEACH_PERT) are one matrix product. Off -> code path unchanged. Backup .bak_20261213ts."""
import shutil
F = "/data3/robotic_dog/lyy_ws/gram_innov/code/gram_wfam/source/algs/gram/gram_ppo.py"
s = open(F).read()
old_t = '''    def targets(self, obs_n, ctx, hist, rmask):
        """returns (sel, target): sel (N,) bool samples with a teacher; target (N, 16) teacher mean (zeros elsewhere)."""
        N = obs_n.shape[0]; sel = torch.zeros(N, dtype=torch.bool, device=obs_n.device); tgt = torch.zeros(N, 16, device=obs_n.device)
'''
new_t = '''    def targets(self, obs_n, ctx, hist, rmask):
        """returns (sel, target): sel (N,) bool samples with a teacher; target (N, 16) teacher mean (zeros elsewhere)."""
        if getattr(self, "fast", None) is None:
            self.fast = os.environ.get("GRAM_TEACH_FAST", "0") == "1"
            if self.fast:
                print("[TEACH-FAST] GRAM_TEACH_FAST=1: same teacher forwards on the same subsets; masks stacked, one host sync per minibatch", flush=True)
        if self.fast:
            return self._targets_fast(obs_n, ctx, hist, rmask)
        N = obs_n.shape[0]; sel = torch.zeros(N, dtype=torch.bool, device=obs_n.device); tgt = torch.zeros(N, 16, device=obs_n.device)
'''
assert s.count(old_t) == 1; s = s.replace(old_t, new_t)
anchor = '''    def anchor_loss(self, mu, obs_n, ctx, hist, rmask, sel):'''
fast_fn = '''    def _targets_fast(self, obs_n, ctx, hist, rmask):
        """12-13 GRAM_TEACH_FAST: as targets(), same forwards / order; keeps the stacked masks in self._M for the per-teacher sums."""
        N = obs_n.shape[0]; ms = self.masks(ctx); T = len(ms)
        tgt = torch.zeros(N, 16, device=obs_n.device)
        if T == 0:
            self._M = None; self.nsamp += N
            return torch.zeros(N, dtype=torch.bool, device=obs_n.device), tgt
        M = torch.stack([torch.stack([d_, m_]) for d_, m_ in ms]).reshape(2 * T, N)
        nz = M.nonzero(); cl = M.sum(-1).tolist()                      # the one host sync
        sp = torch.split(nz[:, 1], cl)
        raw = self._raw(obs_n, self.snorm)
        with torch.no_grad():
            for i in range(T):
                ac, tn = self.acs[i], self.tnorms[i]
                if cl[2 * i]:
                    ix = sp[2 * i]
                    ac.act(self._nrm(raw.index_select(0, ix), tn), ctx.index_select(0, ix), hist.index_select(0, ix), rmask.index_select(0, ix))
                    tgt[ix] = ac.action_mean
                if cl[2 * i + 1]:
                    ix = sp[2 * i + 1]
                    ac.act(self._nrm(raw.index_select(0, ix)[:, self.op] * self.os, tn), ctx.index_select(0, ix)[:, self.cp] * self.cs,
                           hist.index_select(0, ix), rmask.index_select(0, ix))
                    tgt[ix] = ac.action_mean[:, self.ap] * self.as_
                self.cnt[i, 0] += float(cl[2 * i]); self.cnt[i, 1] += float(cl[2 * i + 1])
        self.nsamp += N; self._M = M
        return M.any(0), tgt

'''
assert s.count(anchor) == 1; s = s.replace(anchor, fast_fn + anchor)
old_p = '''            self.pacc += per_teacher_sums(mu, tgt, self.masks(ctx))'''
new_p = '''            if getattr(self, "fast", False) and getattr(self, "_M", None) is not None:   # 12-13 GRAM_TEACH_FAST: same sums as one matrix product
                with torch.no_grad():
                    _Mf = self._M.float(); _e = (mu - tgt).pow(2).sum(-1)
                    self.pacc += torch.stack([_Mf @ _e, _Mf.sum(-1)], -1).reshape(len(self.sets), 2, 2).cpu()
            else:
                self.pacc += per_teacher_sums(mu, tgt, self.masks(ctx))'''
assert s.count(old_p) == 1; s = s.replace(old_p, new_p)
shutil.copy(F, F + ".bak_20261213ts"); open(F, "w").write(s); print("patched")
