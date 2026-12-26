"""flag_edit.py -- B4 wrong-flag injection (12-21, default off; used by ca_eval only when W_FLAG_DROP=1 or W_FLAG_SWAP=leg|mirror).
Input  entries (n, 16): the 16 motor-health context entries as given by DetRule/Cusum.context_entries(): -5.0 where flagged dead, 0.0 elsewhere.
Motor id a = 4*type + leg  (type 0 hip, 1 thigh, 2 calf, 3 wheel; leg 0 FL, 1 FR, 2 RL, 3 RR); mirror leg = [1, 0, 3, 2][leg].
Rule (plan v3.1 B4, fixed before any result): per robot the SMALLEST flagged motor id a* is edited, all other flags stay:
  drop   : flag of a* removed (never given)                       -> W_FLAG_DROP=1   (plan condition 4, "漏报")
  leg    : flag of a* moved to the first motor of the same leg that is not flagged, trying types (type+1, type+2, type+3) mod 4; if all other motors of the leg are
           flagged the flag stays where it is (no error injected)  -> W_FLAG_SWAP=leg    (condition 6)
  mirror : flag of a* moved to the same-type motor of the mirror leg; if that motor is already flagged the two flags merge (net effect = a* dropped)   -> W_FLAG_SWAP=mirror (condition 7)
Robots without any flag are unchanged.  The output uses exactly the values of context_entries(): -5.0 flagged / 0.0 else (entries that were neither -5 nor 0 are kept)."""
import torch
MIRROR_LEG = (1, 0, 3, 2)
def flag_edit(entries, drop=False, swap=""):
    assert swap in ("", "leg", "mirror") and not (drop and swap), (drop, swap)
    if not drop and not swap:
        return entries
    flag = entries < -1.5; n, na = flag.shape; assert na == 16
    ar = torch.arange(na, device=flag.device); new = flag.clone()
    first = torch.where(flag, ar.expand(n, na), torch.full_like(ar.expand(n, na), na)).min(1).values   # smallest flagged id (16 = none)
    rows = torch.nonzero(first < na).squeeze(1); a = first[rows]
    new[rows, a] = False
    if swap == "leg":
        t, l = a // 4, a % 4; done = torch.zeros_like(a, dtype=torch.bool)
        for k in (1, 2, 3):
            tgt = 4 * ((t + k) % 4) + l; free = ~flag[rows, tgt] & ~done
            new[rows[free], tgt[free]] = True; done |= free
        new[rows[~done], a[~done]] = True            # no free motor on the leg: the flag stays
    elif swap == "mirror":
        tgt = 4 * (a // 4) + torch.tensor(MIRROR_LEG, device=a.device)[a % 4]
        new[rows, tgt] = True
    return torch.where(new, torch.full_like(entries, -5.0), torch.where(flag, torch.zeros_like(entries), entries))
