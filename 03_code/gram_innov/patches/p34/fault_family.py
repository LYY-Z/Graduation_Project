"""[wfam] Extended training fault family for Go2-W (new file; not part of the original GRAM code).

Enabled only when GRAM_FAULT_FAMILY=1 and the env is a TRAINING env (inputs_cfg.eval_mode False). When disabled nothing
in this file runs and training behaves exactly as before (one fixed dead actuator per env, drawn at actuator construction).

Behaviour when enabled (per env, resampled at EVERY episode reset):
  healthy with prob GRAM_FF_HEALTHY (0.5); otherwise one fault type drawn with weights GRAM_FF_W
  (default "dead:1,weak:1,lock:1,two:1"):
    dead  one actuator of 16 (12 legs + 4 wheels), torque scale 0
    weak  one actuator, torque scale s ~ U[GRAM_FF_WEAK_MIN, GRAM_FF_WEAK_MAX] = U[0, 0.5]
    lock  one actuator, torque scale 0 + joint held at its angle q0 at onset (same mechanism as w_eval.py `hardlock`,
          mode both): PhysX position limit [q0-eps, q0+eps] (eps GRAM_FF_LOCK_EPS 0.005; legs only, wheels are continuous
          joints) + PhysX drive stiffness GRAM_FF_LOCK_K 1e5 / damping GRAM_FF_LOCK_D 1e3 toward q0. Soft limits and
          default joint pos (rewards, action clamp, resets) are restored to the original values.
    two   two actuators on two DIFFERENT legs, both torque scale 0
  onset: step 0 of the episode with prob GRAM_FF_ONSET0 (0.5), else uniform integer in [1, GRAM_FF_ONSET_MAX] (750 = 15 s).
  Before onset the env is healthy (and its context says so).
Context (privileged input of the GRAM teacher): unchanged layout (mass 1 + friction 1 + joint bias 12 + motor strength 16).
  The 16 motor-strength entries are updated in place at onset / reset with the same scaling as the original code:
  -1 + 2*(scale - 0.8)/0.4, scale = base strength (U[0.8,1.2] drawn once per env, as before) x fault multiplier.
  dead -> scale 0; weak -> s*base; two -> two zeros; lock -> 0, i.e. lock is NOT distinguishable from dead in the context.
GRAM_FF_MODE=kdead (12-07, EXP-P privileged generalist): instead of the types above, every episode draws a set of DEAD
  actuators (torque scale 0): with prob GRAM_FF_WHOLELEG (0.05) one whole leg (hip+thigh+knee+wheel of a random leg), otherwise
  k dead with probabilities GRAM_FF_KP for k = 0..4 (default 0.30,0.25,0.25,0.10,0.10), the k actuators uniform without
  replacement over all 16. Onset as above (GRAM_FF_ONSET0 at step 0, else uniform in [1, GRAM_FF_ONSET_MAX]). Context: the
  16 motor entries show every dead actuator (same scaling, dead -> -5) from onset on.
GRAM_FF_BAL=1 (12-08 §7.11, GRAM_FF_MODE=sets only; default off = old behaviour, no extra random draws): step-balanced sampling.
  For every distinct non-empty set k of GRAM_FF_SETS an EMA L_k of "steps with the fault active in the episode" (updated
  when an episode of set k ends, by termination or timeout; rate GRAM_FF_BAL_RATE 0.02 per finished episode; start 1000).
  On reset: no fault with exactly the list's share of empty entries; otherwise set k with probability
  proportional to n_k / clip(L_k, GRAM_FF_BAL_LO 50, GRAM_FF_BAL_HI 1000) (n_k = its number of list entries). Onset unchanged.
  Every GRAM_FF_BAL_LOG (250) iterations (x 24 env steps) one "[FFBAL]" line: min / median / max L_k, 8 largest probabilities.
GRAM_FF_MULTI=1 (12-08 T1, kdead only): multi-onset schedule. Each episode is a sequence of segments of length
  U[GRAM_FF_SEG_MIN, GRAM_FF_SEG_MAX] steps (100-250 = 2-5 s). First segment: with prob GRAM_FF_ONSET0 (0.5) the drawn
  kdead set is active from step 0, otherwise the first segment is healthy. At every segment end a NEW set is drawn from
  the same kdead distribution (incl. "none" with its usual probability) and becomes active at once; motors dead in the
  previous set come back. Context shows the current true set. Onset events (a segment start that kills at least one
  motor that was alive) are counted and printed every GRAM_FF_MULTI_LOG (24) env steps; the first GRAM_FF_MULTI_TRACE
  segment changes of envs 0-3 are printed with dead set, context dims < -1.5 and zero torque scales (must agree).
GRAM_FF_DEBUG=1 prints per-type statistics every GRAM_FF_DEBUG_EVERY (200) env steps (smoke test).
"""
import os

import numpy as np
import torch

TYPES = ["dead", "weak", "lock", "two"]
_MIR = [1, 0, 3, 2]   # left-right leg map (FL<->FR, RL<->RR); actuator a = type * 4 + leg


def _code(ids):
    return sum(1 << int(a) for a in ids)


def holdout_lut(path, dev):
    """12-18 G34: bool table over 16-bit dead-set codes, True = held-out triple; the file's triples plus their left-right mirrors."""
    lut = torch.zeros(65536, dtype=torch.bool)
    for ln in open(path):
        ln = ln.split("#")[0].strip()
        if not ln:
            continue
        a = [int(x) for x in ln.split("+")]
        assert len(a) == 3 and len(set(a)) == 3 and all(0 <= x < 16 for x in a), ln
        lut[_code(a)] = True
        lut[_code([4 * (x // 4) + _MIR[x % 4] for x in a])] = True
    return lut.to(dev)


def superset_lut(lut3):
    """12-18 G34 (referee B2): bool table over 16-bit codes, True = 4-set that contains at least one held-out triple of lut3."""
    from itertools import combinations
    l3 = lut3.cpu()
    out = torch.zeros(65536, dtype=torch.bool)
    for s in combinations(range(16), 4):
        if any(bool(l3[_code(t)]) for t in combinations(s, 3)):
            out[_code(s)] = True
    return out.to(lut3.device)


def three_leg_codes(dev):
    """12-18 G34: codes of the 256 triples with one dead motor on each of three different legs."""
    from itertools import combinations, product
    out = []
    for legs in combinations(range(4), 3):
        for ty in product(range(4), repeat=3):
            out.append(_code([4 * t + l for t, l in zip(ty, legs)]))
    return torch.tensor(sorted(out), dtype=torch.long, device=dev)


class FaultFamily:
    def __init__(self, wrapper):
        self.w = wrapper
        u = wrapper.unwrapped
        self.u = u
        self.robot = u.scene["robot"]
        self.dev = wrapper.device
        self.n = wrapper.num_envs
        r = self.robot
        self.legs = r.actuators["base_legs"]
        self.wheels = r.actuators["wheels"]

        def jidx(a):
            j = a.joint_indices
            return torch.arange(r.num_joints, device=self.dev)[j] if isinstance(j, slice) else torch.as_tensor(j, device=self.dev)

        self.leg_j, self.wheel_j = jidx(self.legs), jidx(self.wheels)
        self.act_j = torch.cat([self.leg_j, self.wheel_j])  # actuator id (0-11 legs, 12-15 wheels) -> articulation joint
        self.nl = len(self.leg_j)
        self.na = len(self.act_j)
        names = [r.joint_names[i] for i in self.act_j.tolist()]
        legn = ["FL", "FR", "RL", "RR"]
        self.act_leg = torch.tensor([legn.index(nm[:2]) for nm in names], device=self.dev)
        self.is_wheel = torch.zeros(self.na, dtype=torch.bool, device=self.dev)
        self.is_wheel[self.nl:] = True
        print("[FF] actuators:", list(enumerate(names)), flush=True)
        print("[FF] wheel joint limits (env0):", r.data.joint_pos_limits[0, self.wheel_j].tolist(), flush=True)
        if os.environ.get("GRAM_FF_QUIET_PHYSX", "1") == "1":
            # writing per-env leg limits re-sends the whole limit array; PhysX rejects the (unlimited) wheel entries with
            # one error line per env and wheel (same as w_eval.py hardlock); the leg limits are applied. Silence that channel.
            try:
                import carb

                carb.settings.get_settings().set_string("/log/channels/omni.physx.plugin", "fatal")
                print("[FF] set /log/channels/omni.physx.plugin = fatal", flush=True)
            except Exception as ex:  # noqa: BLE001
                print("[FF] could not silence physx channel:", ex, flush=True)

        # base strength: the original U[min,max] draw; entries zeroed by the original fault mask get a fresh draw
        lo, hi = self.legs.cfg.motor_strength_mult_min, self.legs.cfg.motor_strength_mult_max
        base = torch.cat([self.legs._effort_scale, self.wheels._effort_scale], dim=-1).clone()
        fresh = torch.empty_like(base).uniform_(lo, hi)
        self.base = torch.where(base == 0, fresh, base)
        self.ctx_lo = getattr(wrapper, "motor_strength_mult_context_scale_min", 0.8)
        self.ctx_rng = getattr(wrapper, "motor_strength_mult_context_scale_range", 0.4)

        e = os.environ.get
        self.p_healthy = float(e("GRAM_FF_HEALTHY", "0.5"))
        wts = dict(kv.split(":") for kv in e("GRAM_FF_W", "dead:1,weak:1,lock:1,two:1").split(","))
        p = torch.tensor([float(wts.get(t, 0)) for t in TYPES])
        self.type_p = (p / p.sum()).to(self.dev)
        self.weak_lo, self.weak_hi = float(e("GRAM_FF_WEAK_MIN", "0.0")), float(e("GRAM_FF_WEAK_MAX", "0.5"))
        self.p_onset0 = float(e("GRAM_FF_ONSET0", "0.5"))
        self.onset_max = int(e("GRAM_FF_ONSET_MAX", "750"))
        self.eps = float(e("GRAM_FF_LOCK_EPS", "0.005"))
        self.K, self.D = float(e("GRAM_FF_LOCK_K", "1e5")), float(e("GRAM_FF_LOCK_D", "1e3"))
        self.mode = e("GRAM_FF_MODE", "types")
        self.kp = torch.tensor([float(x) for x in e("GRAM_FF_KP", "0.30,0.25,0.25,0.10,0.10").split(",")])
        self.kp = (self.kp / self.kp.sum()).to(wrapper.device)
        self.p_wholeleg = float(e("GRAM_FF_WHOLELEG", "0.05"))
        self.debug = e("GRAM_FF_DEBUG", "0") == "1"
        self.multi = e("GRAM_FF_MULTI", "0") == "1"
        self.bal = e("GRAM_FF_BAL", "0") == "1"
        # 12-09 S7.26 GRAM_FF_H2E=1 (default off; kdead only, no BAL / MULTI): hard-to-easy curriculum over the fault mix.
        # P(no fault) unchanged ((1 - whole leg) * KP[0]). Among faulted episodes, categories (whole leg, 1, 2, 3, 4 dead):
        # q(it) = (1 - lam) q0 + lam q_std, q0 = (0, 0, 0, 0.5, 0.5), q_std = the standard faulted mix, lam = min(1, it / GRAM_FF_H2E_ITS)
        # (5000; it = env steps // 24). Onset logic unchanged. One [H2E] line every 500 its.
        self.h2e = e("GRAM_FF_H2E", "0") == "1"
        if self.h2e:
            assert self.mode == "kdead" and not self.bal and not self.multi, "GRAM_FF_H2E only wired for kdead without BAL / MULTI"
            self.h2e_its = int(e("GRAM_FF_H2E_END", e("GRAM_FF_H2E_ITS", "5000"))); self.h2e_last = -1   # 12-09: GRAM_FF_H2E_END = coordinator name
        # 12-09 S7.27 GRAM_TEACH_UPW=<p> (default 0): kdead only; among faulted episodes, with prob p the dead set is replaced
        # by one of GRAM_TEACH_SETS or their left-right mirrors (uniform); onset and P(no fault) unchanged. No extra draws if p = 0.
        self.upw = float(e("GRAM_TEACH_UPW", "0"))
        if self.upw > 0:
            assert self.mode == "kdead" and not self.h2e and not self.bal and not self.multi, "GRAM_TEACH_UPW only wired for plain kdead"
            lm_ = [1, 0, 3, 2]; ss_ = []
            for s_ in e("GRAM_TEACH_SETS").split(";"):
                a_ = [int(x) for x in s_.split("+")]
                m_a_ = [(x // 4) * 4 + lm_[x % 4] for x in a_]
                # 12-13 GRAM_TEACH_SELFMIR=1 (default off): a self-mirror set counts as one set in the draw
                ss_ += [a_] + ([] if e("GRAM_TEACH_SELFMIR", "0") == "1" and sorted(m_a_) == sorted(a_) else [m_a_])
            self.tsets = torch.zeros((len(ss_), 16), dtype=torch.bool, device=wrapper.device)
            for i_, a_ in enumerate(ss_):
                self.tsets[i_, a_] = True
            print(f"[UPW] GRAM_TEACH_UPW={self.upw}: faulted episodes use one of {len(ss_)} sets {['+'.join(map(str, a)) for a in ss_]} "
                  f"with this prob", flush=True)
        # 12-13 plan item 14 (13-R), default off: GRAM_TEACH_UPW2=<p2>, GRAM_TEACH_UPW_LIST="<combo>;...": same draw r, p <= r < p + p2 ->
        # one of the list combos or their mirrors (uniform)
        self.upw2 = float(e("GRAM_TEACH_UPW2", "0")); self.upw2_n = 0
        if self.upw2 > 0:
            assert self.upw > 0 and self.upw + self.upw2 <= 1.0, "GRAM_TEACH_UPW2 needs GRAM_TEACH_UPW > 0"
            lm_ = [1, 0, 3, 2]; ls_ = []
            for s_ in e("GRAM_TEACH_UPW_LIST").split(";"):
                a_ = [int(x) for x in s_.split("+")]
                ls_ += [a_, [(x // 4) * 4 + lm_[x % 4] for x in a_]]
            self.lsets_up = torch.zeros((len(ls_), 16), dtype=torch.bool, device=wrapper.device)
            for i_, a_ in enumerate(ls_):
                self.lsets_up[i_, a_] = True
            print(f"[UPW] GRAM_TEACH_UPW2={self.upw2}: faulted episodes use one of {len(ls_)} list sets {['+'.join(map(str, a)) for a in ls_]} "
                  f"with this prob (same draw as UPW)", flush=True)
        if self.bal:
            assert self.mode in ("sets", "kdead") and not self.multi, "GRAM_FF_BAL only wired for GRAM_FF_MODE=sets/kdead without MULTI"
            self.bal_rate = float(e("GRAM_FF_BAL_RATE", "0.02"))
            self.bal_lo, self.bal_hi = float(e("GRAM_FF_BAL_LO", "50")), float(e("GRAM_FF_BAL_HI", "1000"))
            self.bal_log = int(e("GRAM_FF_BAL_LOG", "250")) * 24
            print(f"[FFBAL] step-balanced set sampling ON: EMA rate {self.bal_rate}, clip [{self.bal_lo}, {self.bal_hi}], "
                  f"log every {self.bal_log} env steps", flush=True)
        if self.multi:
            assert self.mode == "kdead", "GRAM_FF_MULTI only wired for GRAM_FF_MODE=kdead"
            self.seg_lo, self.seg_hi = int(e("GRAM_FF_SEG_MIN", "100")), int(e("GRAM_FF_SEG_MAX", "250"))
            self.mlog_every = int(e("GRAM_FF_MULTI_LOG", "24"))
            self.mtrace = int(e("GRAM_FF_MULTI_TRACE", "40"))
            print(f"[FF] MULTI-ONSET schedule: segments U[{self.seg_lo},{self.seg_hi}] steps; first segment faulted from step 0 "
                  f"with prob {self.p_onset0}, else healthy; new kdead set at every segment end", flush=True)
        self.debug_every = int(e("GRAM_FF_DEBUG_EVERY", "200"))
        # 12-10 S7.37 (default off): RJM draw / action mask / PLR draw
        self.rjm = e("GRAM_FF_RJM", "0") == "1"; self.rjm_stage = int(e("GRAM_RJM_STAGE0", "0"))   # 12-10 RJMm: initial stage
        if self.rjm and self.rjm_stage:
            print(f"[RJM] GRAM_RJM_STAGE0={self.rjm_stage}: start at stage {self.rjm_stage} (3 = all 13 conditions equally likely, no curriculum)", flush=True)
        self.mask_action = e("GRAM_FF_MASK_ACTION", "0") == "1"; self._mcol = None; self._mlog = 0
        self.plr = None
        if self.rjm or e("GRAM_FF_PLR", "0") == "1":
            assert self.mode == "kdead" and not (self.h2e or self.bal or self.multi or self.upw > 0), "S7.37 draws only wired for plain kdead"
            assert not (self.rjm and e("GRAM_FF_PLR", "0") == "1")
        if self.rjm:
            print("[RJM] GRAM_FF_RJM=1: one leg joint (of 12, no wheels) dead per faulted episode; stage 0 normal only, 1 + knees "
                  "(calf 8-11), 2 + hip pitch (thigh 4-7), 3 + hip roll (hip 0-3); normal and the allowed joints equally likely", flush=True)
        if e("GRAM_FF_PLR", "0") == "1":
            from source.envs.plr_sampler import PLRSampler, enumerate_levels
            lv_, cl_ = enumerate_levels(self.na)
            self.plr_strat = e("GRAM_FF_PLR_STRAT", "0") == "1"   # 12-14 §7.73 PLR part 2 (default off): PLR within each dead count
            if self.plr_strat:
                from source.envs.plr_sampler import StratPLR
                assert self.mode == "kdead" and not self.rjm, "GRAM_FF_PLR_STRAT needs kdead"
                self.plr = StratPLR(np.array([len(c_) for c_ in lv_]), float(e("GRAM_PLR_BETA", "0.1")), float(e("GRAM_PLR_RHO", "0.1")), seed=int(torch.initial_seed()) % (2 ** 32))
                self.plr_cat = np.zeros(6, dtype=np.int64)   # resets since the last report: no fault, 1, 2, 3, 4 dead (PLR), whole leg (outside PLR)
            else:
                self.plr = PLRSampler(len(lv_), float(e("GRAM_PLR_BETA", "0.1")), float(e("GRAM_PLR_RHO", "0.1")), seed=int(torch.initial_seed()) % (2 ** 32))
            self.plr_masks = torch.zeros((len(lv_), self.na), dtype=torch.bool, device=self.dev)
            for i_, c_ in enumerate(lv_):
                self.plr_masks[i_, list(c_)] = True
            self.plr_cls = cl_; self.plr_names = ["+".join(map(str, c_)) for c_ in lv_]
            self.plr_pnone = (1 - self.p_wholeleg) * float(self.kp[0])   # the generalist's no-fault share (kdead draw), outside PLR
            self.level = torch.full((self.n,), -1, dtype=torch.long, device=self.dev)
            self.plr_nf = [0, 0]; self.plr_nscored = 0
            print(f"[PLR] GRAM_FF_PLR=1: {len(lv_)} levels (dead sets of 1-4 of {self.na}; whole legs {int((cl_ == 5).sum())} of the 4-sets), "
                  f"score mean |GAE| per episode, rank beta {self.plr.beta}, staleness rho {self.plr.rho}, replay prob |seen|/|levels|; "
                  f"P(no fault, outside PLR) {self.plr_pnone:.3f}; onset as kdead", flush=True)
        if self.mask_action:
            print("[FF-MASK] GRAM_FF_MASK_ACTION=1: actions of active dead actuators set to 0 before env.step (also what the "
                  "last-action observation shows)", flush=True)
        # 12-18 G34 GRAM_FF_HOLDOUT=<file> (default off; plain kdead only): the file lists dead triples "a+b+c" (one per line);
        # the list is closed under the left-right mirror. In _sample, a drawn set equal to a held-out triple (only possible when
        # 3 motors are drawn, not whole leg) is redrawn uniformly among the 3-sets until it is not held out (rejection sampling):
        # the drawn count k, the whole-leg draw, the onset and every other draw are kept, so the shares of none / 1 / 2 / 3 / 4
        # dead / whole leg are those of the base; the removed mass of each held-out triple is spread uniformly over the allowed
        # 3-sets (560 - |held out|). 12-18 referee B2: likewise a drawn 4-set that CONTAINS a held-out triple is redrawn uniformly
        # among the 4-sets until it contains none (with fold B held out 620 of the 1820 4-sets remain); whole-leg sets contain no
        # cross-leg triple and are untouched. Exposure: draws and onsets per dead set are counted; one "[HOLD]" line every
        # 1200 env steps (50 its), incl. draws / onsets of held-out triples and of their 4-set supersets (both must stay 0).
        self.hold = None
        if e("GRAM_FF_HOLDOUT", ""):
            assert self.mode == "kdead" and not (self.h2e or self.bal or self.multi or self.upw > 0 or self.rjm or self.plr is not None), \
                "GRAM_FF_HOLDOUT only wired for plain kdead"
            self.hold = holdout_lut(e("GRAM_FF_HOLDOUT"), self.dev)
            self.hold4 = superset_lut(self.hold)                                      # 4-sets containing a held-out triple
            self.hold_any = self.hold | self.hold4
            self.bitw = (2 ** torch.arange(self.na, device=self.dev)).long()
            self.hold_draw = torch.zeros(65536, dtype=torch.long, device=self.dev)   # draws per dead-set code (reset)
            self.hold_on = torch.zeros(65536, dtype=torch.long, device=self.dev)     # onsets (fault became active) per code
            self.hold_cat = torch.zeros(6, dtype=torch.long, device=self.dev)        # draws: none, 1, 2, 3, 4 dead, whole leg
            self.hold_redraw = 0
            tl_ = three_leg_codes(self.dev)
            self.hold_own = tl_[~self.hold[tl_]]                                     # three-leg triples left for training
            print(f"[HOLD] GRAM_FF_HOLDOUT={e('GRAM_FF_HOLDOUT')}: {int(self.hold.sum())} held-out triples (mirror-closed); "
                  f"three-leg triples left for training {len(self.hold_own)}; held-out triples redrawn uniformly among the allowed 3-sets; "
                  f"4-sets containing a held-out triple {int(self.hold4.sum())} of 1820, redrawn uniformly among the other "
                  f"{1820 - int(self.hold4.sum())}; count shares unchanged", flush=True)
        if self.mode in ("kdead", "sets"):
            print(f"[FF] mode kdead: P(k dead, k=0..4) {self.kp.tolist()} whole leg {self.p_wholeleg}", flush=True)
        print(f"[FF] enabled: healthy={self.p_healthy} types={dict(zip(TYPES, self.type_p.tolist()))} weak=U[{self.weak_lo},{self.weak_hi}]"
              f" onset0={self.p_onset0} onset_max={self.onset_max} lock eps={self.eps} K={self.K} D={self.D}", flush=True)

        n, dev = self.n, self.dev
        self.ftype = torch.full((n,), -1, dtype=torch.long, device=dev)   # -1 healthy, else index in TYPES
        self.kmask = torch.zeros((n, self.na), dtype=torch.bool, device=dev)   # kdead mode: dead actuators of each env
        self.a1 = torch.zeros(n, dtype=torch.long, device=dev)
        self.a2 = torch.full((n,), -1, dtype=torch.long, device=dev)
        self.sval = torch.zeros(n, device=dev)
        self.onset = torch.zeros(n, dtype=torch.long, device=dev)
        self.active = torch.zeros(n, dtype=torch.bool, device=dev)
        self.locked = torch.zeros(n, dtype=torch.bool, device=dev)
        self.q0 = torch.zeros(n, device=dev)
        self.ar = torch.arange(n, device=dev)
        self.orig_lim = r.data.joint_pos_limits.clone()
        self.orig_soft = r.data.soft_joint_pos_limits.clone()
        self.orig_def = r.data.default_joint_pos.clone()
        self.pas = None   # 12-12 D1 / branch B: GRAM_PASSIVE_RAND="cmax,Fmax" passive resistance of dead joints (default off)
        if os.environ.get("GRAM_PASSIVE_RAND", ""):
            from source.algs.gram.d1_train import PassiveRes
            assert getattr(self, "mode", None) in ("kdead", "sets") and not getattr(self, "multi", False), "GRAM_PASSIVE_RAND: kdead / sets, one onset"
            _cm, _fm = [float(x) for x in os.environ["GRAM_PASSIVE_RAND"].split(",")]
            self.pas = PassiveRes(r.root_physx_view, self.act_j, n, _cm, _fm, float(os.environ.get("GRAM_PASSIVE_CORNER", "0")))
            self.pas_init = True
            print(f"[PASSIVE] GRAM_PASSIVE_RAND: dead joints (legs and wheels) get PhysX joint friction static = dynamic = F, viscous = c from "
                  f"the fault onset; per episode c ~ U[0, {_cm}] N m s/rad, F ~ U[0, {_fm}] N m; in faulted episodes with prob "
                  f"{self.pas.pc} exactly ({_cm}, {_fm}); cleared at reset; friction props before: max {self.pas.before:.3f}", flush=True)
        self.nstep = 0
        self.stats = {}
        if self.multi:
            self.seg_end = torch.zeros(n, dtype=torch.long, device=dev)
            self.n_on = torch.zeros(n, dtype=torch.long, device=dev)      # mid-episode onset events in the current episode
            self.n_t0 = torch.zeros(n, dtype=torch.long, device=dev)      # faulted from step 0 (0/1)
            self.m_acc = [0, 0, 0, 0, 0]   # completed episodes, their mid onsets, their t0 faults, their steps, mismatch env-steps
        if self.bal:
            self.sid = torch.full((n,), -1, dtype=torch.long, device=dev)   # distinct-set index of each env (-1 no fault)
            self.fsteps = torch.zeros(n, dtype=torch.long, device=dev)      # steps with the fault active in this episode
        # start: every env healthy (base strength), then draw a fault for every env
        self._write_scale(self.ar)
        self._sample(self.ar)
        if self.multi:
            self._multi_reset(self.ar)
        self._update_context(self.ar)

    # ------------------------------------------------------------------ sampling / applying
    def _sample(self, ids):
        k = len(ids)
        if k == 0:
            return
        dev = self.dev
        healthy = torch.rand(k, device=dev) < self.p_healthy
        t = torch.multinomial(self.type_p, k, replacement=True)
        t[healthy] = -1
        a1 = torch.randint(0, self.na, (k,), device=dev)
        # second actuator on a different leg: draw among the 12 actuators of the other three legs
        leg1 = self.act_leg[a1]
        cand = torch.stack([torch.nonzero(self.act_leg != l).squeeze(-1) for l in range(4)])  # (4, 12)
        a2 = cand[leg1, torch.randint(0, cand.shape[1], (k,), device=dev)]
        a2[t != 3] = -1
        s = torch.empty(k, device=dev).uniform_(self.weak_lo, self.weak_hi)
        on = torch.randint(1, self.onset_max + 1, (k,), device=dev)
        on[torch.rand(k, device=dev) < self.p_onset0] = 0
        self.ftype[ids], self.a1[ids], self.a2[ids], self.sval[ids], self.onset[ids] = t, a1, a2, s, on
        if self.mode in ("kdead", "sets"):
            kk = torch.multinomial(self.kp, k, replacement=True)
            sc_ = torch.rand((k, self.na), device=dev)
            rank = sc_.argsort(-1).argsort(-1)                     # random permutation rank per env
            km = rank < kk[:, None]                                # k random actuators
            wl = torch.rand(k, device=dev) < self.p_wholeleg
            if wl.any():
                lg = torch.randint(0, 4, (k,), device=dev)
                km[wl] = (self.act_leg[None, :] == lg[:, None])[wl]
            if getattr(self, "hold", None) is not None:   # 12-18 G34 GRAM_FF_HOLDOUT: held-out triples (and, B2, 4-sets containing one) redrawn, same size (see __init__)
                cd_ = (km.long() * self.bitw).sum(-1)
                bad_ = self.hold_any[cd_]
                while bool(bad_.any()):
                    nb_ = int(bad_.sum()); self.hold_redraw += nb_
                    sz_ = km[bad_].sum(-1)                                   # 3 or 4
                    km[bad_] = torch.rand((nb_, self.na), device=dev).argsort(-1).argsort(-1) < sz_[:, None]
                    cd_ = (km.long() * self.bitw).sum(-1)
                    bad_ = self.hold_any[cd_]
                self.hold_draw += torch.bincount(cd_, minlength=65536)
                self.hold_cat += torch.bincount(torch.where(wl, torch.full_like(kk, 5), km.sum(-1)), minlength=6)
            if self.mode == "sets":
                if not hasattr(self, "setmask"):
                    S_ = os.environ.get("GRAM_FF_SETS", "").split(";")
                    sm_ = torch.zeros((len(S_), self.na), dtype=torch.bool, device=dev)
                    for i_, s_ in enumerate(S_):
                        for a_ in (s_.split("+") if s_ else []):
                            sm_[i_, int(a_)] = True
                    self.setmask = sm_
                    print(f"[FF] mode sets: {len(S_)} equally likely sets {S_}", flush=True)
                    if self.bal:
                        self._bal_init()
                if self.bal:
                    km, sid_ = self._bal_draw(k)
                    self.sid[ids] = sid_
                else:
                    km = self.setmask[torch.randint(0, len(self.setmask), (k,), device=dev)]
            elif self.h2e:   # 12-09 S7.26: the draws above are discarded; new draw from the curriculum mix
                pw_, kp_ = self.p_wholeleg, self.kp
                pe_ = (1 - pw_) * float(kp_[0])
                qs_ = torch.cat([torch.tensor([pw_], device=dev), (1 - pw_) * kp_[1:].to(dev)]); qs_ = qs_ / qs_.sum()
                q0_ = torch.tensor([0.0, 0.0, 0.0, 0.5, 0.5], device=dev)
                it_ = self.nstep // 24; lam_ = min(1.0, it_ / self.h2e_its)
                q_ = (1 - lam_) * q0_ + lam_ * qs_
                cat_ = torch.multinomial(q_, k, replacement=True)                      # 0 whole leg, 1..4 = k dead
                hl_ = torch.rand(k, device=dev) < pe_
                km = rank < torch.where(cat_ == 0, torch.zeros_like(cat_), cat_)[:, None]
                lg_ = torch.randint(0, 4, (k,), device=dev)
                wl_ = cat_ == 0
                km[wl_] = (self.act_leg[None, :] == lg_[:, None])[wl_]
                km[hl_] = False
                if it_ // 500 != self.h2e_last:
                    self.h2e_last = it_ // 500
                    print(f"[H2E] it~{it_}: lam {lam_:.3f} P(no fault) {pe_:.3f} | faulted mix whole leg / 1 / 2 / 3 / 4 dead "
                          + " / ".join(f"{float(x):.3f}" for x in q_), flush=True)
            elif self.bal:   # kdead + GRAM_FF_BAL: the draws above are made (and discarded) so the RNG stream position is unchanged
                if not hasattr(self, "bal_sets"):
                    self._bal_init_kdead()
                km, sid_ = self._bal_draw(k)
                self.sid[ids] = sid_
            if self.rjm:   # 12-10 S7.37 (70): replaces the kdead draw above
                al_ = self.rjm_allowed()
                u_ = torch.randint(0, 1 + len(al_), (k,), device=dev)
                km = torch.zeros((k, self.na), dtype=torch.bool, device=dev)
                if len(al_):
                    sel_ = (u_ > 0).nonzero().squeeze(-1)
                    km[sel_, torch.tensor(al_, device=dev)[u_[sel_] - 1]] = True
            if self.plr is not None and getattr(self, "plr_strat", False):   # 12-14 GRAM_FF_PLR_STRAT: count (kk), no fault and whole leg (wl) from the kdead draw above
                kk_ = torch.where(wl, torch.zeros_like(kk), kk)              # whole leg: outside PLR, as kdead drew it; kk 0 and no wl: no fault
                sel_ = kk_ > 0
                lv_ = torch.full((k,), -1, dtype=torch.long, device=dev)
                if bool(sel_.any()):
                    lv_[sel_] = torch.as_tensor(self.plr.sample_k(kk_[sel_].cpu().numpy()), device=dev)
                    km = km.clone(); km[sel_] = self.plr_masks[lv_[sel_]]   # the kdead set of that count replaced by the stratum's PLR set
                self.level[ids] = lv_
                nf_ = (kk_ == 0) & ~wl
                self.plr_nf[0] += int(nf_.sum()); self.plr_nf[1] += k
                cat_ = torch.where(wl, torch.full_like(kk_, 5), kk_)
                self.plr_cat += np.bincount(cat_.cpu().numpy(), minlength=6)
            elif self.plr is not None:   # 12-10 S7.37 (90): replaces the kdead draw above
                nf_ = torch.rand(k, device=dev) < self.plr_pnone
                m_ = int((~nf_).sum())
                lv_ = torch.full((k,), -1, dtype=torch.long, device=dev)
                if m_:
                    lv_[~nf_] = torch.as_tensor(self.plr.sample(m_), device=dev)
                km = torch.zeros((k, self.na), dtype=torch.bool, device=dev)
                km[~nf_] = self.plr_masks[lv_[~nf_]]
                self.level[ids] = lv_
                self.plr_nf[0] += k - m_; self.plr_nf[1] += k
            if self.upw > 0:   # 12-09 S7.27
                r_ = torch.rand(k, device=dev); f_ = km.any(-1)
                sel_ = f_ & (r_ < self.upw)
                km[sel_] = self.tsets[torch.randint(0, len(self.tsets), (k,), device=dev)][sel_]
                if self.upw2 > 0:   # 12-13 plan item 14 (13-R)
                    sel2_ = f_ & (r_ >= self.upw) & (r_ < self.upw + self.upw2)
                    km[sel2_] = self.lsets_up[torch.randint(0, len(self.lsets_up), (k,), device=dev)][sel2_]
                    self.upw2_n += int(sel2_.sum()); sel_ = sel_ | sel2_
                self._upw_mark(ids, km, sel_)
            self.kmask[ids] = km
            self.ftype[ids] = torch.where(km.any(-1), torch.zeros_like(t), torch.full_like(t, -1))   # 0 = "dead" bookkeeping
            self.a1[ids] = torch.where(km.any(-1), km.float().argmax(-1), self.a1[ids])
            self.a2[ids] = -1
        self.active[ids] = False

    # ------------------------------------------------------------------ 12-08 §7.11 step-balanced set sampling (GRAM_FF_BAL=1)
    def _bal_init(self):
        dev = self.dev
        ne = self.setmask.any(-1)
        uniq, inv = torch.unique(self.setmask[ne].long(), dim=0, return_inverse=True)
        self.bal_sets = uniq.bool()                                           # (K, 16)
        self.bal_cnt = torch.bincount(inv, minlength=len(uniq)).float()       # list entries per distinct set
        self.bal_pempty = 1.0 - float(ne.float().mean())
        self.bal_L = torch.full((len(uniq),), 1000.0, device=dev)
        self.bal_names = ["+".join(str(a) for a in row.nonzero().squeeze(-1).tolist()) for row in self.bal_sets]
        print(f"[FFBAL] {len(uniq)} distinct non-empty sets, entries per set {sorted(set(self.bal_cnt.long().tolist()))}, "
              f"P(no fault) {self.bal_pempty:.4f}", flush=True)

    def _bal_init_kdead(self):
        """12-09 §7.12: all masks the kdead sampler can draw (1-4 of 16 dead; whole legs are 4-subsets) with their prior
        probability under the unmodified sampler; 65536-entry table 16-bit mask code -> index."""
        import itertools, math
        dev, na = self.dev, self.na
        kp = self.kp.tolist(); pw = self.p_wholeleg
        legs_ = [frozenset(i for i in range(na) if int(self.act_leg[i]) == l) for l in range(4)]
        rows, prior, cls = [], [], []
        for kk in range(1, 5):
            for c in itertools.combinations(range(na), kk):
                rows.append(c)
                p = (1 - pw) * kp[kk] / math.comb(na, kk)
                wl = frozenset(c) in legs_
                if wl:
                    p += pw / 4.0
                prior.append(p); cls.append(4 if wl else kk - 1)
        K = len(rows)
        sets = torch.zeros((K, na), dtype=torch.bool, device=dev)
        for i, c in enumerate(rows):
            sets[i, list(c)] = True
        self.bal_sets = sets
        self.bal_cnt = torch.tensor(prior, device=dev)                       # prior mass of each mask (sums to 1 - p_empty)
        self.bal_cls = torch.tensor(cls, device=dev)                         # 0..3 = 1..4 dead (not a whole leg), 4 = whole leg
        self.bal_pempty = (1 - pw) * kp[0]
        self.bal_L = torch.full((K,), 1000.0, device=dev)
        self.bal_names = ["+".join(map(str, c)) for c in rows]
        w2 = (2 ** torch.arange(na, device=dev)).long()
        self.bal_code = torch.full((2 ** na,), -1, dtype=torch.long, device=dev)
        self.bal_code[(sets.long() * w2).sum(-1)] = torch.arange(K, device=dev)
        print(f"[FFBAL] kdead: {K} masks (1/2/3/4 dead {[int((self.bal_cls == c).sum()) for c in range(4)]}, whole legs "
              f"{int((self.bal_cls == 4).sum())}), prior mass {float(self.bal_cnt.sum()):.4f}, P(no fault) {self.bal_pempty:.4f}", flush=True)

    def _bal_probs(self):
        w = self.bal_cnt / self.bal_L.clamp(self.bal_lo, self.bal_hi)
        return w / w.sum()

    def _bal_draw(self, k):
        dev = self.dev
        healthy = torch.rand(k, device=dev) < self.bal_pempty
        s = torch.multinomial(self._bal_probs(), k, replacement=True)
        km = self.bal_sets[s].clone()
        km[healthy] = False
        return km, torch.where(healthy, torch.full_like(s, -1), s)

    def _bal_end(self, ids):
        """episodes of envs ids just ended: EMA update of L_k with their faulted-step counts, then reset the counters."""
        s = self.sid[ids]
        m = s >= 0
        if bool(m.any()):
            s = s[m]
            f = self.fsteps[ids][m].float()
            K = len(self.bal_L)
            nk = torch.bincount(s, minlength=K).float()
            sm = torch.zeros(K, device=self.dev).scatter_add_(0, s, f)
            dec = (1.0 - self.bal_rate) ** nk                                  # nk episodes ended this step, applied as nk EMA steps
            self.bal_L = torch.where(nk > 0, dec * self.bal_L + (1.0 - dec) * sm / nk.clamp(min=1), self.bal_L)
        self.fsteps[ids] = 0

    def _bal_print(self):
        p = self._bal_probs()
        top = torch.topk(p, min(8, len(p)))
        L = self.bal_L
        cm = ""
        if hasattr(self, "bal_cls"):   # kdead: total sampling mass per class, relative to all faulted draws
            cm = " | class mass 1/2/3/4 dead, whole leg: " + "/".join(f"{float(p[self.bal_cls == c].sum()):.3f}" for c in range(5))
        print(f"[FFBAL] it~{self.nstep // 24}: L_k min {float(L.min()):.0f} median {float(L.median()):.0f} max {float(L.max()):.0f}{cm} | top p: "
              + ", ".join(f"{self.bal_names[i]} {float(v):.4f}" for v, i in zip(top.values.tolist(), top.indices.tolist()))
              + f" | uniform {1.0 / len(p):.4f}", flush=True)

    # ------------------------------------------------------------------ 12-10 S7.37 helpers
    def rjm_allowed(self):
        return [a for s_, grp in ((1, (8, 9, 10, 11)), (2, (4, 5, 6, 7)), (3, (0, 1, 2, 3))) if self.rjm_stage >= s_ for a in grp]

    def mask_actions(self, a):
        if self._mcol is None:
            am = self.u.action_manager; jl = []
            for tn, td in zip(am.active_terms, am.action_term_dim):
                j_ = am.get_term(tn)._joint_ids
                j_ = list(range(self.robot.num_joints)) if isinstance(j_, slice) else [int(x) for x in j_]
                jl += j_[:td]
            self._mcol = torch.tensor([jl.index(int(j)) for j in self.act_j.tolist()], device=self.dev)
            print(f"[FF-MASK] action column of each actuator {self._mcol.tolist()} (action joints {jl})", flush=True)
        dead = self.active[:, None] & self.kmask
        dc = torch.zeros_like(dead); dc[:, self._mcol] = dead
        if self._mlog < 3 and self.nstep >= 48:
            self._mlog += 1
            print(f"[FF-MASK] step {self.nstep}: masked action entries {int(dc.sum())}, envs with an active dead actuator "
                  f"{int(dead.any(-1).sum())}", flush=True)
        return a.masked_fill(dc.to(a.device), 0.0)

    def plr_scores(self, lv, absA, dones, acc_s, acc_n):
        from source.envs.plr_sampler import episode_scores
        L_, S_ = episode_scores(lv, absA, dones, acc_s, acc_n)
        if len(L_):
            self.plr.update(L_.cpu().numpy(), S_.float().cpu().numpy())
        self.plr_nscored += len(L_)

    def plr_report(self, it):
        p = self.plr; d = p.n_draw; tot = max(int(d.sum()), 1)
        sh = [float(d[self.plr_cls == c].sum()) / tot for c in (1, 2, 3, 4, 5)]
        top = np.argsort(-p.scores)[:10]
        print(f"[PLR] it {it}: draws {int(d.sum())} (replay {p.n_replay}, new {p.n_new}); share 1/2/3/4 dead/whole leg "
              + "/".join(f"{x:.3f}" for x in sh) + f"; seen {int(p.n - p.unseen.sum())}/{p.n}; episodes scored {self.plr_nscored}; "
              f"no-fault share of resets {self.plr_nf[0] / max(self.plr_nf[1], 1):.3f}; top-10 " + ", ".join(f"{self.plr_names[i]}:{p.scores[i]:.4f}" for i in top),
              flush=True)
        if os.environ.get("GRAM_PLR_LOGDIST", "0") == "1":   # 12-13 item 18 (default off): score distribution, log only
            sn_ = p.unseen < 0.5; sc_ = p.scores
            cm_ = [float(sc_[sn_ & (self.plr_cls == c)].mean()) if (sn_ & (self.plr_cls == c)).any() else float("nan") for c in (1, 2, 3, 4, 5)]
            q_ = np.percentile(sc_[sn_], [10, 50, 90]) if sn_.any() else [float("nan")] * 3
            print(f"[PLR-DIST] it {it}: mean score of seen levels 1/2/3/4 dead/whole leg " + "/".join(f"{x:.4f}" for x in cm_)
                  + "; seen-level score p10/p50/p90 " + "/".join(f"{x:.4f}" for x in q_), flush=True)
        if getattr(self, "plr_strat", False):   # 12-14 GRAM_FF_PLR_STRAT: count shares of all resets (must stay at the kdead prior) + concentration per stratum
            c_ = self.plr_cat; tc_ = max(int(c_.sum()), 1); pw_, kp_ = self.p_wholeleg, self.kp.tolist()
            pri_ = [(1 - pw_) * kp_[0]] + [(1 - pw_) * x for x in kp_[1:]] + [pw_]
            print(f"[PLR-STRAT] it {it}: resets {tc_}; share no fault/1/2/3/4 dead/whole leg " + "/".join(f"{x / tc_:.3f}" for x in c_)
                  + " (kdead prior " + "/".join(f"{x:.3f}" for x in pri_) + "); per count: "
                  + "; ".join(f"k{kq} seen {sv}/{nv} replay {rp}/new {nw} draws {dr} ENL {en:.1f} ({en / nv:.3f} of levels) top10%-share {tp:.3f}"
                              for kq, (nv, sv, rp, nw, dr, en, tp) in p.stratum_stats().items()), flush=True)
            self.plr_cat[:] = 0
        p.n_draw[:] = 0; p.n_replay = 0; p.n_new = 0; self.plr_nscored = 0; self.plr_nf = [0, 0]

    def hold_line(self):   # 12-18 G34 exposure line (cumulative since start)
        c_ = self.hold_cat.float(); s_ = c_.sum().clamp(min=1)
        own_d, own_o = self.hold_draw[self.hold_own], self.hold_on[self.hold_own]
        return (f"[HOLD] it~{self.nstep // 24}: draws {int(s_)} shares none/1/2/3/4/wholeleg " + "/".join(f"{float(x):.4f}" for x in c_ / s_)
                + f" | held-out: draws {int(self.hold_draw[self.hold].sum())} onsets {int(self.hold_on[self.hold].sum())}"
                + f" | supersets: draws {int(self.hold_draw[self.hold4].sum())} onsets {int(self.hold_on[self.hold4].sum())} | redrawn {self.hold_redraw}"
                + f" | training three-leg triples ({len(self.hold_own)}): drawn {int((own_d > 0).sum())} onset {int((own_o > 0).sum())},"
                + f" onsets min/median/max {int(own_o.min())}/{int(own_o.median())}/{int(own_o.max())}")

    def _draw_kdead(self, k):
        dev = self.dev
        kk = torch.multinomial(self.kp, k, replacement=True)
        rank = torch.rand((k, self.na), device=dev).argsort(-1).argsort(-1)
        km = rank < kk[:, None]
        wl = torch.rand(k, device=dev) < self.p_wholeleg
        if wl.any():
            lg = torch.randint(0, 4, (k,), device=dev)
            km[wl] = (self.act_leg[None, :] == lg[:, None])[wl]
        return km

    def _multi_reset(self, ids):
        """first segment of a new episode (after _sample): faulted from step 0 (onset 0) or healthy."""
        k = len(ids)
        f0 = self.onset[ids] == 0
        km = self.kmask[ids].clone()
        km[~f0] = False
        self.kmask[ids] = km
        anyd = km.any(-1)
        self.ftype[ids] = torch.where(anyd, torch.zeros_like(self.ftype[ids]), torch.full_like(self.ftype[ids], -1))
        self.onset[ids] = 0
        self.seg_end[ids] = torch.randint(self.seg_lo, self.seg_hi + 1, (k,), device=self.dev)
        self.n_on[ids] = 0
        self.n_t0[ids] = anyd.long()

    def _multi_switch(self, ids):
        ep = self.u.episode_length_buf[ids]
        old = self.active[ids][:, None] & self.kmask[ids]
        km = self._draw_kdead(len(ids))
        self.kmask[ids] = km
        anyd = km.any(-1)
        self.ftype[ids] = torch.where(anyd, torch.zeros_like(self.ftype[ids]), torch.full_like(self.ftype[ids], -1))
        self.a1[ids] = torch.where(anyd, km.float().argmax(-1), self.a1[ids])
        self.active[ids] = True
        self.n_on[ids] += (km & ~old).any(-1).long()
        self.seg_end[ids] = ep + torch.randint(self.seg_lo, self.seg_hi + 1, (len(ids),), device=self.dev)
        self._write_scale(ids)
        self._update_context(ids)
        if self.mtrace > 0:
            for i in ids[ids < 4].tolist():
                c = self.w.context[i, -self.na:]
                sc = torch.cat([self.legs._effort_scale[i], self.wheels._effort_scale[i]])
                print(f"[FF] MULTI trace env {i} ep_step {int(self.u.episode_length_buf[i])}: dead set {self.kmask[i].nonzero().squeeze(-1).tolist()}"
                      f" | context<-1.5 {(c < -1.5).nonzero().squeeze(-1).tolist()} | torque scale 0 {(sc == 0).nonzero().squeeze(-1).tolist()}"
                      f" | next switch at {int(self.seg_end[i])}", flush=True)
                self.mtrace -= 1

    def _mult(self, ids):
        """fault multiplier (k, 16) for envs ids according to their (active) fault."""
        m = torch.ones((len(ids), self.na), device=self.dev)
        act = self.active[ids]
        if self.mode in ("kdead", "sets"):
            return torch.where(act[:, None] & self.kmask[ids], torch.zeros_like(m), m)
        t = self.ftype[ids]
        r = torch.arange(len(ids), device=self.dev)
        sel = act & (t >= 0)
        val = torch.where(t == 1, self.sval[ids], torch.zeros_like(self.sval[ids]))
        m[r[sel], self.a1[ids][sel]] = val[sel]
        sel2 = act & (t == 3)
        m[r[sel2], self.a2[ids][sel2]] = 0.0
        return m

    def _write_scale(self, ids):
        sc = self.base[ids] * self._mult(ids)
        self.legs._effort_scale[ids] = sc[:, : self.nl]
        self.wheels._effort_scale[ids] = sc[:, self.nl :]

    def _update_context(self, ids):
        sc = self.base[ids] * self._mult(ids)
        c = -1 + 2 * (sc - self.ctx_lo) / self.ctx_rng
        if os.environ.get("GRAM_HIDE_MOTOR_CONTEXT", "0") == "1":
            c = torch.zeros_like(c)
        self.w.context[ids, -self.na :] = c   # in place: the runner / PPO hold references to this tensor

    def _engage_lock(self, ids):
        r = self.robot
        j = self.act_j[self.a1[ids]]
        q0 = r.data.joint_pos[ids, j].clone()
        self.q0[ids] = q0
        k = len(ids)
        rr = torch.arange(k, device=self.dev)
        leg = ~self.is_wheel[self.a1[ids]]
        if leg.any():
            li = ids[leg]
            lim = r.data.joint_pos_limits[li].clone()
            lim[rr[: len(li)], j[leg], 0] = q0[leg] - self.eps
            lim[rr[: len(li)], j[leg], 1] = q0[leg] + self.eps
            r.write_joint_position_limit_to_sim(lim, env_ids=li, warn_limit_violation=False)
            r.data.soft_joint_pos_limits[:] = self.orig_soft
            r.data.default_joint_pos[li] = self.orig_def[li]
        st = torch.zeros((k, r.num_joints), device=self.dev)
        st[rr, j] = self.K
        dm = torch.zeros((k, r.num_joints), device=self.dev)
        dm[rr, j] = self.D
        r.write_joint_stiffness_to_sim(st, env_ids=ids)
        r.write_joint_damping_to_sim(dm, env_ids=ids)
        tgt = r.data.joint_pos.clone()
        tgt[ids, j] = q0
        r.root_physx_view.set_dof_position_targets(tgt, ids)
        r.root_physx_view.set_dof_velocity_targets(torch.zeros_like(tgt), ids)
        self.locked[ids] = True

    def _release_lock(self, ids):
        if len(ids) == 0:
            return
        r = self.robot
        r.write_joint_position_limit_to_sim(self.orig_lim[ids].clone(), env_ids=ids, warn_limit_violation=False)
        r.data.soft_joint_pos_limits[:] = self.orig_soft
        r.data.default_joint_pos[ids] = self.orig_def[ids]
        z = torch.zeros((len(ids), r.num_joints), device=self.dev)
        r.write_joint_stiffness_to_sim(z, env_ids=ids)
        r.write_joint_damping_to_sim(z, env_ids=ids)
        self.locked[ids] = False

    def _upw_mark(self, ids, km, sel):   # 12-09 S7.27: episode category 0 healthy, 1 faulted (standard draw), 2 teacher set
        if not hasattr(self, "upcat"):
            n_ = self.ftype.shape[0]
            self.upcat = torch.zeros(n_, dtype=torch.long, device=self.dev); self.eplen = torch.zeros(n_, device=self.dev)
            self.upacc = torch.zeros(3, 2, device=self.dev)
        self.upcat[ids] = torch.where(sel, 2, torch.where(km.any(-1), 1, 0))

    def _upw_tick(self, rst):   # 12-09 S7.27: lengths of the episodes that just ended, by category; one line every 100 its
        if not hasattr(self, "upcat"):
            return
        if len(rst):
            c_ = self.upcat[rst]
            for j in range(3):
                m_ = c_ == j
                self.upacc[j, 0] += m_.sum(); self.upacc[j, 1] += self.eplen[rst][m_].sum()
            self.eplen[rst] = 0
        self.eplen += 1
        if self.nstep > 0 and self.nstep % (24 * 100) == 0:
            a_ = self.upacc
            print(f"[UPW] it~{self.nstep // 24}: ended episodes (count / mean length in steps): healthy {int(a_[0, 0])} / "
                  f"{float(a_[0, 1] / a_[0, 0].clamp(min=1)):.1f} | faulted, standard draw (not guided) {int(a_[1, 0])} / "
                  f"{float(a_[1, 1] / a_[1, 0].clamp(min=1)):.1f} | teacher sets {int(a_[2, 0])} / {float(a_[2, 1] / a_[2, 0].clamp(min=1)):.1f}"
                  + (f" | list-set episodes drawn since start {self.upw2_n}" if getattr(self, "upw2", 0) > 0 else ""), flush=True)
            self.upacc.zero_()

    # ------------------------------------------------------------------ called after every env.step
    def post_step(self):
        u = self.u
        if self.debug:   # statistics of the physics step just simulated (envs reset in it are excluded)
            self._debug_stats(u.reset_buf.bool())
        rst = u.reset_buf.nonzero(as_tuple=False).squeeze(-1)
        if self.multi and len(rst):   # book-keeping of the episodes that just ended
            self.m_acc[0] += len(rst); self.m_acc[1] += int(self.n_on[rst].sum()); self.m_acc[2] += int(self.n_t0[rst].sum())
        if self.upw > 0:   # 12-09 S7.27
            self._upw_tick(rst)
        if len(rst):
            self._release_lock(rst[self.locked[rst]])
            if self.bal:
                self._bal_end(rst)
            self._sample(rst)
            if self.multi:
                self._multi_reset(rst)
            self._write_scale(rst)
            self._update_context(rst)
        ep = u.episode_length_buf
        if self.multi:
            sw = torch.nonzero((ep >= self.seg_end) & (ep > 0)).squeeze(-1)
            if len(sw):
                self._multi_switch(sw)
            self.m_acc[3] += self.n
            if self.nstep % 6 == 0:   # torque mask vs context consistency
                c = self.w.context[:, -self.na:] < -1.5
                z = torch.cat([self.legs._effort_scale, self.wheels._effort_scale], -1) == 0
                self.m_acc[4] += int((c != z).any(-1).sum())
            if self.nstep % self.mlog_every == 0 and self.m_acc[0]:
                a = self.m_acc
                print(f"[FF] MULTI it~{self.nstep // self.mlog_every}: completed episodes {a[0]}, mid-episode fault onsets per episode "
                      f"{a[1] / a[0]:.2f}, faulted from step 0 {a[2] / a[0]:.2f}, context/torque-mask mismatching env-steps {a[4]}", flush=True)
                self.m_acc = [0, 0, 0, 0, 0]
        go = torch.nonzero((~self.active) & (self.ftype >= 0) & (ep >= self.onset)).squeeze(-1)
        if len(go):
            self.active[go] = True
            self._write_scale(go)
            self._update_context(go)
            lk = go[self.ftype[go] == 2]
            if len(lk):
                self._engage_lock(lk)
            if getattr(self, "hold", None) is not None:   # 12-18 G34: onsets per dead set
                self.hold_on += torch.bincount((self.kmask[go].long() * self.bitw).sum(-1), minlength=65536)
        if getattr(self, "hold", None) is not None and (self.nstep == 240 or (self.nstep > 0 and self.nstep % 1200 == 0)):
            print(self.hold_line(), flush=True)
        if self.bal:
            self.fsteps += (self.active & (self.sid >= 0)).long()
            if self.nstep in (240,) or (self.nstep > 0 and self.nstep % self.bal_log == 0):
                self._bal_print()
        if self.pas is not None:   # 12-12 D1 / branch B: passive resistance follows the dead set (reset, onset)
            _dead = self.active[:, None] & self.kmask
            if self.pas_init:
                self.pas.new_episode(self.ar, self.ftype >= 0); self.pas.write(self.ar, _dead); self.pas_init = False
            else:
                if len(rst):
                    self.pas.new_episode(rst, self.ftype[rst] >= 0)
                _ids = torch.unique(torch.cat([rst, go]))
                if len(_ids):
                    self.pas.write(_ids, _dead[_ids])
            if self.nstep in (240,) or (self.nstep > 0 and self.nstep % 1200 == 0):
                print(self.pas.line(f"it~{self.nstep // 24}", _dead), flush=True)
        self.nstep += 1

    def _debug_stats(self, was_reset):
        r = self.robot
        st = self.stats
        act = self.active & (self.ftype >= 0) & (~was_reset)
        j1 = self.act_j[self.a1]
        for ti, tn in enumerate(TYPES):
            m = act & (self.ftype == ti)
            if not m.any():
                continue
            ids = m.nonzero().squeeze(-1)
            d = st.setdefault(tn, {"n": 0, "app": 0.0, "cmp": 0.0, "dev": 0.0, "devmax": 0.0, "app2": 0.0, "devw": 0.0, "nw": 0, "big": 0})
            app = r.data.applied_torque[ids, j1[ids]].abs()
            cmp = r.data.computed_torque[ids, j1[ids]].abs()
            d["n"] += len(ids); d["app"] += app.sum().item(); d["cmp"] += cmp.sum().item()
            if tn == "two":
                d["app2"] += r.data.applied_torque[ids, self.act_j[self.a2[ids]]].abs().sum().item()
            if tn == "lock":
                dq = (r.data.joint_pos[ids, j1[ids]] - self.q0[ids])
                dq = torch.remainder(dq + np.pi, 2 * np.pi) - np.pi
                wh = self.is_wheel[self.a1[ids]]
                dl = dq[~wh].abs()
                if len(dl):
                    d["dev"] += dl.sum().item(); d["devmax"] = max(d["devmax"], dl.max().item())
                    d["big"] += int((dl > 0.05).sum())
                    if dl.max().item() > 0.05:
                        b = ids[~wh][dl.argmax()]
                        print(f"[FF]   lock dev>0.05: env {int(b)} actuator {int(self.a1[b])} |dq| {dl.max().item():.3f} ep {int(self.u.episode_length_buf[b])}"
                              f" onset {int(self.onset[b])} q0 {float(self.q0[b]):.3f} q {float(r.data.joint_pos[b, j1[b]]):.3f}"
                              f" lim {r.data.joint_pos_limits[b, j1[b]].tolist()} base_h {float(r.data.root_pos_w[b, 2]):.3f}", flush=True)
                if wh.any():
                    d["devw"] += dq[wh].abs().sum().item(); d["nw"] += int(wh.sum())
        if self.nstep % self.debug_every == 0:
            frac = {tn: float(((self.ftype == i)).float().mean()) for i, tn in enumerate(TYPES)}
            print(f"[FF] step {self.nstep}: type fraction {frac} healthy {float((self.ftype < 0).float().mean()):.3f} "
                  f"active {float(act.float().mean()):.3f} locked {int(self.locked.sum())} "
                  f"onset0 frac {float((self.onset[self.ftype >= 0] == 0).float().mean()):.2f}", flush=True)
            for tn, d in st.items():
                nl = d["n"] - d["nw"]
                msg = (f"[FF]   {tn:5s} env-steps {d['n']}: |applied torque| faulted joint mean {d['app'] / d['n']:.4f}"
                       f" (|computed| {d['cmp'] / d['n']:.3f})")
                if tn == "two":
                    msg += f" second joint |applied| {d['app2'] / d['n']:.4f}"
                if tn == "lock":
                    msg += (f" | leg joint |q-q0| mean {d['dev'] / max(nl, 1):.4f} max {d['devmax']:.4f} (>0.05: {d['big']} env-steps)"
                            f" | wheel |q-q0| mean {d['devw'] / max(d['nw'], 1):.4f} (n {d['nw']})")
                print(msg, flush=True)
            wk = self.active & (self.ftype == 1)
            if wk.any():
                ids = wk.nonzero().squeeze(-1)
                cmp = r.data.computed_torque[ids, j1[ids]]
                app = r.data.applied_torque[ids, j1[ids]]
                ok = cmp.abs() > 0.5
                if ok.any():
                    ratio = (app[ok] / cmp[ok])
                    err = (ratio - self.sval[ids][ok] * self.base[ids, self.a1[ids]][ok]).abs()
                    print(f"[FF]   weak now: applied/computed vs s*base: mean |diff| {err.mean().item():.4f} "
                          f"(n {int(ok.sum())}, saturated ones included)", flush=True)
            c = self.w.context[:, -self.na :]
            print(f"[FF]   context motor dims: min {c.min().item():.2f} max {c.max().item():.2f}; "
                  f"envs with a dim < -1.5: {int((c < -1.5).any(-1).sum())} (active faulted {int(act.sum())})", flush=True)
            self.stats = {}
