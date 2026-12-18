"""12-14 §7.75 (reviewer ruling 1): GRAM_RESUME_LR=1 (default off). In GRAMOnPolicyRunner.load, after the optimizer state is restored,
set the adaptive-lr Python variable alg.learning_rate to the checkpoint optimizer's param_group lr (instead of the config initial
value). Backup .bak_20261214rlr. Usage: python patch_resumelr.py <gram_on_policy_runner.py>"""
import shutil, sys
p = sys.argv[1]; s = open(p).read()
old = '''        if load_optimizer:
            self.alg.optimizer.load_state_dict(loaded_dict["optimizer_state_dict"])
'''
new = '''        if load_optimizer:
            self.alg.optimizer.load_state_dict(loaded_dict["optimizer_state_dict"])
        if os.environ.get("GRAM_RESUME_LR", "0") == "1":   # 12-14 §7.75 (default off): resume the adaptive lr from the checkpoint
            assert load_optimizer and not os.environ.get("GRAM_LR_FIXED"), "GRAM_RESUME_LR needs the optimizer state and no GRAM_LR_FIXED"
            _lrs = sorted(set(float(_g["lr"]) for _g in self.alg.optimizer.param_groups))
            assert len(_lrs) == 1, f"GRAM_RESUME_LR: param groups with different lr {_lrs}"
            _lr0 = self.alg.learning_rate; self.alg.learning_rate = _lrs[0]
            print(f"[RESUMELR] GRAM_RESUME_LR=1: adaptive-lr variable set to the checkpoint optimizer's param_group lr {_lrs[0]:.6g} "
                  f"(was the config initial value {_lr0}); schedule {self.alg.schedule}; iter {loaded_dict['iter']}", flush=True)
'''
assert s.count(old) == 1 and "GRAM_RESUME_LR" not in s
shutil.copy(p, p + ".bak_20261214rlr")
open(p, "w").write(s.replace(old, new)); print("patched", p)
