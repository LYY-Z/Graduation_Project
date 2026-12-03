"""gram_dec worktree: sustained random base wrench during TRAINING (nuisance, not in context) via TRAIN_WRENCH env var.
Wrench is sampled once per env at start (same as GRAM's startup context randomization) and applied every step.
Idempotent; preserves line endings."""
import pathlib
p = pathlib.Path("source/envs/context_env_wrapper.py")
raw = p.read_bytes().decode(); crlf = "\r\n" in raw; s = raw.replace("\r\n", "\n")
if "TRAIN_WRENCH" in s:
    raise SystemExit("already patched")
old = "        self._setup_context_args(inputs_cfg)\n        self._set_context()\n"
assert s.count(old) == 1
s = s.replace(old, old +
    "        # [innov 7.25] sustained nuisance wrench during training (not part of the context)\n"
    "        self._train_wrench = None\n"
    "        if os.environ.get(\"TRAIN_WRENCH\", \"\"):\n"
    "            from source.wrench_util import Wrench\n"
    "            self._train_wrench = Wrench(self, self.device, os.environ[\"TRAIN_WRENCH\"])\n\n"
    "    def step(self, actions):\n"
    "        if self._train_wrench is not None:\n"
    "            self._train_wrench.apply()\n"
    "        return super().step(actions)\n")
p.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode())
print("dec patch applied, crlf =", crlf)
