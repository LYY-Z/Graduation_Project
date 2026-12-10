"""12-10 S7.40: healthy-only anchor guidance (default off, GRAM_TEACH_HEALTHY=1). Uses the GRAM_TEACH machinery with an EMPTY
teachers.txt (no specialist teacher) and GRAM_TEACH_ANCHOR=<ckpt>: the anchor term is restricted to samples whose actor context
shows no dead actuator (all 16 motor dims >= -1.5: pre-onset steps of faulted episodes and no-fault episodes); samples after
onset get zero weight. Anchor beta decays as beta0 * max(0, 1 - k / GRAM_TEACH_DECAY_ITS) (k = iterations since the start of
the run). Prints the guided (healthy) fraction. Usage: patch_s740.py <gram_wfam/source>. Backups .bak_1210s740, atomic."""
import os
import shutil
import sys

W = sys.argv[1]


def patch(p, reps):
    s = open(p, encoding="utf-8").read()
    assert "S7.40" not in s, p
    for a, b in reps:
        assert s.count(a) == 1, (p, a[:90], s.count(a))
        s = s.replace(a, b)
    shutil.copy(p, p + ".bak_1210s740")
    open(p + ".s740tmp", "w", encoding="utf-8", newline="\n").write(s)
    shutil.copymode(p, p + ".s740tmp"); os.replace(p + ".s740tmp", p)
    print("patched", p)


patch(W + "/algs/gram/gram_ppo.py", [
    ("        self.beta0 = beta; self.decay_its = 0\n",
     "        self.beta0 = beta; self.decay_its = 0\n"
     "        self.healthy = False; self.abeta0 = 0.0; self.hacc = 0.0; self.hn = 0; self.hfirst = True   # 12-10 S7.40 (default off)\n"),
    ("        self.anchor, self.atn, self.abeta = ac, tn, float(abeta)\n",
     "        self.anchor, self.atn, self.abeta = ac, tn, float(abeta)\n        self.abeta0 = float(abeta)   # 12-10 S7.40\n"),
    ("        if self.decay_its > 0:\n            self.beta = self.beta0 * max(0.0, 1.0 - k / self.decay_its)\n",
     "        if self.decay_its > 0:\n            self.beta = self.beta0 * max(0.0, 1.0 - k / self.decay_its)\n"
     "            if self.healthy:   # 12-10 S7.40: the healthy-only anchor decays the same way\n"
     "                self.abeta = self.abeta0 * max(0.0, 1.0 - k / self.decay_its)\n"),
    ("        ns = ~sel\n        if not ns.any():\n            return mu.sum() * 0.0\n        with torch.no_grad():\n            self.anchor.act(",
     "        ns = ~sel\n"
     "        if self.healthy:   # 12-10 S7.40: only samples with no dead actuator in the context (healthy so far)\n"
     "            ns = ns & ~(ctx[:, -16:] < -1.5).any(-1)\n"
     "            fr = float(ns.float().mean()); self.hacc += fr; self.hn += 1\n"
     "            if self.hfirst:\n"
     "                print(f\"[TEACH-HEALTHY] first minibatch: guided (healthy) fraction {fr:.4f} of {ns.shape[0]} samples, anchor beta {self.abeta:.4f}\", flush=True)\n"
     "                self.hfirst = False\n"
     "        if not ns.any():\n            return mu.sum() * 0.0\n        with torch.no_grad():\n            self.anchor.act("),
])
patch(W + "/algs/gram/gram_on_policy_runner.py", [
    ("            assert sorted(_ss.split(\";\")) == sorted(self.alg.teach.names), (\"GRAM_TEACH_SETS must list the teacher sets\", _ss, self.alg.teach.names)\n",
     "            if os.environ.get(\"GRAM_TEACH_HEALTHY\", \"0\") == \"1\":   # 12-10 S7.40 (default off): no specialist teacher, healthy-only anchor\n"
     "                assert not self.alg.teach.names and os.environ.get(\"GRAM_TEACH_ANCHOR\", \"\"), \"GRAM_TEACH_HEALTHY needs an empty teachers.txt and GRAM_TEACH_ANCHOR\"\n"
     "                self.alg.teach.healthy = True\n"
     "                print(\"[TEACH-HEALTHY] GRAM_TEACH_HEALTHY=1: no specialist teacher; anchor term only on samples whose context shows no dead \"\n"
     "                      \"actuator; anchor beta decays with GRAM_TEACH_DECAY_ITS\", flush=True)\n"
     "            else:\n"
     "                assert sorted(_ss.split(\";\")) == sorted(self.alg.teach.names), (\"GRAM_TEACH_SETS must list the teacher sets\", _ss, self.alg.teach.names)\n"),
    ("                    _TL.aacc = 0.0; _TL.an = 0\n",
     "                    if _TL.healthy:   # 12-10 S7.40\n"
     "                        print(f\"[TEACH-HEALTHY] it {it}: guided (healthy) fraction mean {_TL.hacc / max(_TL.hn, 1):.4f}, anchor beta now {_TL.abeta:.4f}\", flush=True)\n"
     "                        _TL.hacc = 0.0; _TL.hn = 0\n"
     "                    _TL.aacc = 0.0; _TL.an = 0\n"),
])
