"""12-07 dead-motor investigation: diagnostics shared by w_eval.py (our GRAM port) and rl_eval.py (robot_lab), enabled by W_DIAG=1.

Measured per episode (one mode):
  pre   (t = onset-1): mean joint position and |applied torque| by kind (hip / thigh / calf), base height
  force (onset+10 .. onset+60): mean |PhysX projected joint force| on dead leg joints vs healthy leg joints, by kind
        (a dead joint transmits ~0 unless it rests on a joint limit or other constraint)
  sag   (onset+50): mean |q - q_onset| of dead leg joints by kind; fraction of dead leg joints within 0.05 rad of a hard limit;
        mean |wheel speed| of dead vs healthy wheels
  end   (T-2): among envs still 'alive' under the script's own fall rule: mean base height, fraction below 0.20 / 0.25 m,
        fraction with ground contact (> 1 N) on any non-wheel body, and the bodies that touch most often
"""
import torch


class DeadDiag:
    def __init__(self, robot, sensor, Mart, act_j, kind, nonfoot_ids, nonfoot_names, onset, T, origins_z):
        self.r, self.s, self.M = robot, sensor, Mart
        self.act_j, self.kind = act_j, kind
        self.nf_ids, self.nf_names = list(nonfoot_ids), list(nonfoot_names)
        self.onset, self.T, self.oz = max(int(onset), 1), int(T), origins_z
        self.out = {}
        self.leg_kind = {k: act_j[[i for i, kk in enumerate(kind) if kk == k]] for k in ("hip", "thigh", "calf", "wheel")}
        self.fsum = {}; self.fn = 0
        self.has_physx = True

    def _pf(self):
        try:
            return self.r.root_physx_view.get_dof_projected_joint_forces().to(self.M.device).abs()
        except Exception as ex:
            if self.has_physx:
                self.out["physx_force_error"] = repr(ex)[:200]
            self.has_physx = False
            return None

    def step(self, t, alive, q0a):
        d = self.r.data
        if t == self.onset - 1:
            pre = {"base_h": float((d.root_pos_w[:, 2] - self.oz).mean())}
            pf = self._pf()
            for k, ids in self.leg_kind.items():
                pre[k] = {"q": float(d.joint_pos[:, ids].mean()), "q_default": float(d.default_joint_pos[:, ids].mean()),
                          "tau_applied": float(d.applied_torque[:, ids].abs().mean()),
                          "tau_physx": float(pf[:, ids].mean()) if pf is not None else None}
            self.out["pre"] = pre
        if self.onset + 10 <= t < self.onset + 60:
            pf = self._pf()
            if pf is not None:
                for k, ids in self.leg_kind.items():
                    m = self.M[:, ids]
                    for tag, sel in (("dead", m), ("healthy", ~m)):
                        key = f"{k}_{tag}"
                        a = self.fsum.setdefault(key, [0.0, 0])
                        a[0] += float(pf[:, ids][sel].sum()); a[1] += int(sel.sum())
        if t == self.onset + 50:
            sag = {}
            lim = d.joint_pos_limits
            for k, ids in self.leg_kind.items():
                m = self.M[:, ids]
                if not m.any():
                    continue
                q = d.joint_pos[:, ids]
                if k == "wheel":
                    sag["wheel_speed_dead"] = float(d.joint_vel[:, ids][m].abs().mean())
                    sag["wheel_speed_healthy"] = float(d.joint_vel[:, ids][~m].abs().mean()) if (~m).any() else None
                    continue
                dq = (q - q0a[:, ids]).abs()
                near = torch.minimum(q - lim[:, ids, 0], lim[:, ids, 1] - q) < 0.05
                sag[k] = {"n_dead": int(m.sum()), "sag_rad": float(dq[m].mean()), "frac_at_limit": float(near[m].float().mean()),
                          "q_dead": float(q[m].mean())}
            self.out["sag_t+50"] = sag
        if t == self.T - 2:
            al = alive > 0
            h = d.root_pos_w[:, 2] - self.oz
            end = {"n_alive": int(al.sum())}
            if al.any():
                hh = h[al]
                end.update({"h_mean": float(hh.mean()), "frac_h<0.20": float((hh < 0.20).float().mean()),
                            "frac_h<0.25": float((hh < 0.25).float().mean())})
                f = torch.norm(self.s.data.net_forces_w[:, self.nf_ids, :], dim=-1) > 1.0   # (n, bodies)
                fa = f[al]
                end["frac_any_nonwheel_contact"] = float(fa.any(1).float().mean())
                per = fa.float().mean(0)
                top = torch.argsort(per, descending=True)[:6].tolist()
                end["touching_bodies"] = {self.nf_names[i]: round(float(per[i]), 3) for i in top if per[i] > 0}
            self.out["end_survivors"] = end

    def result(self):
        if self.fsum:
            self.out["physx_force_t+10..60"] = {k: (v[0] / v[1] if v[1] else None) for k, v in sorted(self.fsum.items())}
        return self.out
