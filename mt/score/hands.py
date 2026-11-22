"""Hand (staff) assignment: fixed split baseline and a two-centre tracking split."""

import math
from typing import List

GROUP_WINDOW = 0.030
SPAN_MAX = 14
SPAN_PENALTY = 12.0


def split_fixed(notes, pitch: int = 60) -> List[int]:
    """Baseline: staff 1 when pitch >= `pitch`, else staff 2."""
    return [1 if n["pitch"] >= pitch else 2 for n in notes]


def split_tracking(notes) -> List[int]:
    """Two hand centres (upper 72, lower 48 initially) tracked over onset groups; per group the
    cheapest split of the pitch-sorted notes. Returns staff numbers in input order."""
    order = sorted(range(len(notes)), key=lambda i: (notes[i]["onset"], notes[i]["pitch"], i))
    staff = [0] * len(notes)
    cu, cl = 72.0, 48.0
    last = {"u": None, "l": None}
    k = 0
    while k < len(order):
        t0 = notes[order[k]]["onset"]
        j = k
        while j < len(order) and notes[order[j]]["onset"] - t0 <= GROUP_WINDOW:
            j += 1
        grp = sorted(order[k:j], key=lambda i: (notes[i]["pitch"], i))
        ps = [notes[i]["pitch"] for i in grp]
        m = len(ps)
        best = None
        for s in range(m + 1):
            lo, up = ps[:s], ps[s:]
            cost = sum(abs(p - cl) for p in lo) + sum(abs(p - cu) for p in up)
            if lo and lo[-1] - lo[0] > SPAN_MAX:
                cost += SPAN_PENALTY
            if up and up[-1] - up[0] > SPAN_MAX:
                cost += SPAN_PENALTY
            if s == 0:
                boundary = ps[0] - 0.5
            elif s == m:
                boundary = ps[-1] + 0.5
            else:
                boundary = (ps[s - 1] + ps[s]) / 2.0
            key = (cost, abs(boundary - 60))
            if best is None or key < best[0]:
                best = (key, s)
        s = best[1]
        for r, i in enumerate(grp):
            staff[i] = 2 if r < s else 1
        for name, sel in (("l", ps[:s]), ("u", ps[s:])):
            if not sel:
                continue
            mean = sum(sel) / len(sel)
            a = 0.5 if last[name] is None else 1 - math.exp(-(t0 - last[name]) / 2.0)
            if name == "l":
                cl += a * (mean - cl)
            else:
                cu += a * (mean - cu)
            last[name] = t0
        if cu - cl < 7:
            mid = (cu + cl) / 2.0
            cu, cl = mid + 3.5, mid - 3.5
        k = j
    return staff
