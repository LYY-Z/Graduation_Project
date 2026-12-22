"""Blind path check of the fault branch: 2 fault classes x 10 robots. Only completion, warning counts and the presence of
the output fields are shown; success rates are neither printed nor kept (the temporary directory is deleted).
usage: python check_blind.py <weights_dir>"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = {"env_id", "success", "alive_end", "upright_nocontact", "fall_step", "along", "cmd", "wz", "verr", "fric_mult",
          "mass_add", "diverged", "warnings"}
with open(os.path.join(HERE, "dev_classes.txt"), encoding="utf-8") as f:
    lines = [x.strip() for x in f if x.strip()]
pick = [next(x for x in lines if len(x.split("+")) == k) for k in (2, 4)]
with tempfile.TemporaryDirectory() as tmp:
    cls, out = os.path.join(tmp, "c.txt"), os.path.join(tmp, "blind")
    with open(cls, "w", encoding="utf-8") as f:
        f.write("\n".join(pick) + "\n")
    for net in ("phc", "msym", "lsc"):
        p = subprocess.run([sys.executable, os.path.join(HERE, "run_eval.py"), "--weights", sys.argv[1], "--net", net,
                            "--classes", cls, "--n", "10", "--workers", "2", "--out", f"{out}_{net}"],
                           capture_output=True, text=True, cwd=tmp)
        z = np.load(f"{out}_{net}.npz") if p.returncode == 0 else None
        ok = p.returncode == 0 and set(z.files) == FIELDS and len(z["env_id"]) == 20
        print(f"{'PASS' if ok else 'FAIL'} {net}: classes {pick}, " +
              (p.stdout.strip().splitlines()[-1] if ok else p.stderr[-2000:]))
        if z is not None:
            z.close()
print("temporary outputs deleted")
