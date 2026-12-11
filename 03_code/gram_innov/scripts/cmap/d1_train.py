# 12-12 D1 / branch B training helpers (design d1_delayed_flag_training_2026-12-11.CN.md §6). Installed at
# code/gram_wfam/source/algs/gram/d1_train.py. All used only behind default-off switches:
#   GRAM_DEP_TRAIN=1        actor reads the deployable input (runner)          -> deploy_context (verbatim copy of
#                           code/gram_w/source/p0_eval.py deploy_context, the evaluation definition of P0-5)
#   GRAM_FLAG_DELAY_MAX=K   per-dead-motor flag delay for the actor (runner)   -> flag_delay.FlagDelay
#   GRAM_PASSIVE_RAND=c,F   passive resistance of dead joints (fault_family)   -> PassiveRes
import torch


def deploy_context(w, ctx, nact=16):
    c = ctx.clone()
    i = 0
    if w.base_mass_context_include:
        c[:, i] = (-1 + 2 * (0.0 - w.base_mass_context_scale_min) / w.base_mass_context_scale_range) if w.base_mass_context_scale else 0.0
        i += 1
    if w.friction_mult_context_include:
        c[:, i] = (-1 + 2 * (1.0 - w.friction_mult_context_scale_min) / w.friction_mult_context_scale_range) if w.friction_mult_context_scale \
            else w.default_friction
        i += 1
    assert not w.action_mult_context_include, "deploy_context: action-multiplier context not handled"
    if w.joint_bias_context_include:
        nj = ctx.shape[1] - i - (nact if w.motor_strength_mult_context_include else 0)
        c[:, i:i + nj] = (-1 + 2 * (0.0 - w.joint_bias_context_scale_min) / w.joint_bias_context_scale_range) if w.joint_bias_context_scale else 0.0
        i += nj
    if w.motor_strength_mult_context_include:
        rob = w.unwrapped.scene["robot"]
        sc = rob.actuators["base_legs"].get_effort_scale()
        if "wheels" in rob.actuators:
            sc = torch.cat([sc, rob.actuators["wheels"].get_effort_scale()], -1)
        dead = (sc == 0).to(c.device)
        nom = (-1 + 2 * (1.0 - w.motor_strength_mult_context_scale_min) / w.motor_strength_mult_context_scale_range) \
            if w.motor_strength_mult_context_scale else 1.0
        c[:, i:i + nact] = torch.where(dead, ctx[:, i:i + nact], torch.full_like(ctx[:, i:i + nact], nom))
        i += nact
    assert i == ctx.shape[1], (i, ctx.shape)
    return c


def nominal_motor(w):
    """the deployable value of a healthy motor-strength entry (same expression as deploy_context)."""
    return (-1 + 2 * (1.0 - w.motor_strength_mult_context_scale_min) / w.motor_strength_mult_context_scale_range) \
        if w.motor_strength_mult_context_scale else 1.0


class PassiveRes:
    """Passive resistance of dead joints, same PhysX joint-friction mechanism as P0-7 (p0_eval.set_passive): per DOF
    (static friction effort, dynamic friction effort [N m], viscous coefficient [N m s/rad]) = (F, F, c) on the joints of
    dead actuators, 0 on all others. c ~ U[0, cmax], F ~ U[0, Fmax] drawn once per episode per env (at its reset);
    written for an env whenever its dead set may change (reset, fault onset). view: robot.root_physx_view (or a fake)."""

    def __init__(self, view, act_j, n, cmax, Fmax, p_corner=0.0, generator=None):
        # design §6.1 J2: in faulted episodes, with prob p_corner exactly the worst corner (cmax, Fmax), else uniform
        self.v, self.n, self.cmax, self.Fmax, self.pc, self.g = view, n, float(cmax), float(Fmax), float(p_corner), generator
        fp = view.get_dof_friction_properties()
        self.before = float(fp.abs().max())
        self.fp = torch.zeros_like(fp)                     # what we want in PhysX (CPU, (n, ndof, 3))
        self.aj = torch.as_tensor(act_j).cpu().long()      # actuator 0..15 -> articulation joint index
        self.c = torch.zeros(n); self.F = torch.zeros(n)
        self.acc = {"ep": 0, "faulted": 0, "corner": 0, "c": [], "F": []}

    def new_episode(self, ids, faulted):
        ids = ids.cpu(); k = len(ids)
        self.c[ids] = torch.rand(k, generator=self.g) * self.cmax
        self.F[ids] = torch.rand(k, generator=self.g) * self.Fmax
        fl = faulted.cpu().bool()
        corner = fl & (torch.rand(k, generator=self.g) < self.pc)
        self.c[ids[corner]] = self.cmax; self.F[ids[corner]] = self.Fmax
        self.acc["ep"] += k; self.acc["faulted"] += int(fl.sum()); self.acc["corner"] += int(corner.sum())
        self.acc["c"].append(self.c[ids[fl]].clone()); self.acc["F"].append(self.F[ids[fl]].clone())

    def write(self, ids, dead16):
        """ids (k,) envs; dead16 (k, 16) bool dead actuators of these envs now."""
        ids = ids.cpu(); dead16 = dead16.cpu()
        rows = torch.zeros((len(ids),) + tuple(self.fp.shape[1:]))
        dj = torch.zeros((len(ids), self.fp.shape[1]), dtype=torch.bool)
        dj[:, self.aj] = dead16
        rows[..., 0] = torch.where(dj, self.F[ids, None], 0.0)
        rows[..., 1] = torch.where(dj, self.F[ids, None], 0.0)
        rows[..., 2] = torch.where(dj, self.c[ids, None], 0.0)
        self.fp[ids] = rows
        self.v.set_dof_friction_properties(self.fp, ids.int())

    def check(self, dead16_all):
        """read back from PhysX: max |readback - wanted|, dead joints with all three > 0 / dead joints, healthy joints nonzero."""
        rb = self.v.get_dof_friction_properties()
        dj = torch.zeros((self.n, self.fp.shape[1]), dtype=torch.bool); dj[:, self.aj] = dead16_all.cpu()
        return (float((rb - self.fp).abs().max()), int((rb[dj] > 0).all(-1).sum()), int(dj.sum()), int((rb[~dj] != 0).any(-1).sum()))

    def line(self, tag, dead16_all):
        a = self.acc
        c = torch.cat(a["c"]) if a["c"] else torch.zeros(1); F = torch.cat(a["F"]) if a["F"] else torch.zeros(1)
        err, dpos, dn, hnz = self.check(dead16_all)
        s = (f"[PASSIVE] {tag}: episodes started {a['ep']}, of which with a fault drawn {a['faulted'] / max(a['ep'], 1):.3f}; "
             f"faulted episodes at the worst corner exactly {a['corner'] / max(a['faulted'], 1):.3f} (target {self.pc}); "
             f"faulted episodes: c drawn min / mean / max {float(c.min()):.4f} / {float(c.mean()):.4f} / {float(c.max()):.4f} N m s/rad, "
             f"F {float(F.min()):.4f} / {float(F.mean()):.4f} / {float(F.max()):.4f} N m | PhysX read-back: max |readback - wanted| {err:.1e}, "
             f"dead joints now {dn}, of which with F, F, c > 0: {dpos}; healthy joints with nonzero friction {hnz}")
        self.acc = {"ep": 0, "faulted": 0, "corner": 0, "c": [], "F": []}
        return s
