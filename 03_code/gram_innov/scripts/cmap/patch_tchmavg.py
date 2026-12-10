# -*- coding: utf-8 -*-
"""12-10 §7.33 D: allow GRAM_TEACH together with GRAM_MIRROR_AVG=1 (student = mirror-averaged plain actor). Teachers are still built
as shared-leg actors: _mk now also hides GRAM_MIRROR_AVG while constructing a teacher (the mirror-average wrapper asserts a
non-shared actor) and restores it afterwards. Without GRAM_MIRROR_AVG nothing changes. Usage: patch_tchmavg.py <runner> (in place)."""
import sys
R = sys.argv[1]; r = open(R, encoding="utf-8").read()


def rep(s, old, new):
    assert s.count(old) == 1, (old[:80], s.count(old))
    return s.replace(old, new)


r = rep(r, """            assert os.environ.get("GRAM_MIRROR_AVG", "0") != "1" and os.environ.get("GRAM_LEGSHARE_FR", "0") != "1\"""",
        """            assert os.environ.get("GRAM_LEGSHARE_FR", "0") != "1"   # 12-10 S7.33 D: GRAM_MIRROR_AVG=1 student allowed (teachers built without it)""")
r = rep(r, """                _keep = {k: os.environ.get(k) for k in ("GRAM_LEGSHARE", "GRAM_LS_NOBIT")}
                os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_LS_NOBIT", None)""",
        """                _keep = {k: os.environ.get(k) for k in ("GRAM_LEGSHARE", "GRAM_LS_NOBIT", "GRAM_MIRROR_AVG")}
                os.environ["GRAM_LEGSHARE"] = "1"; os.environ.pop("GRAM_LS_NOBIT", None); os.environ.pop("GRAM_MIRROR_AVG", None)""")
open(R, "w", encoding="utf-8", newline="\n").write(r)
print("patched")
