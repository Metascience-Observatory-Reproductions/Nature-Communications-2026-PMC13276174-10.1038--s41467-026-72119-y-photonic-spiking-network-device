"""Regenerate values of sheet "Fig. S9" in the Source Data of Lu et al., "Accelerating spiking neural
networks with photonic reconfigurable devices", Nature Communications 17: 5367 (2026),
https://doi.org/10.1038/s41467-026-72119-y, from NumPy's seeded legacy random stream.

Source data: 41467_2026_72119_MOESM3_ESM.xlsx, sheet "Fig. S9" (no header row), transcribed to
fig_s9.csv with the Excel column letters as names and `sheet_row` = Excel row.

Recipe (the same stream, seed 42, is re-seeded for each column; MATLAB equivalent: rng(42); rand):
    u = np.random.RandomState(42).random_sample(93)
    K1:K93  = 3.605 + 2 * u[0:93]       (column K, rows 1-93)
    E2:E93  = 1.836 + 1 * u[0:92]       (column E, rows 2-93; E1 is not reproduced)
The sheet stores three decimals, so a published value must equal the generated one rounded
to three decimals (|published - generated| <= 0.0005).

Run:  python replay.py      (needs only numpy; writes compare.csv; exits non-zero on any mismatch)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 0.0005 + 1e-12      # half of the printed rounding step (3 decimals)

# --- the generating recipe ---------------------------------------------------------------
u = np.random.RandomState(42).random_sample(93)      # MATLAB: rng(42); u = rand(93, 1)
GEN = {
    # column: (first sheet row, a, b, stream positions of the first and last draw used)
    "K": (1, 3.605, 2.0, 0, 93),     # rows 1-93  <- u[0:93]
    "E": (2, 1.836, 1.0, 0, 92),     # rows 2-93  <- u[0:92]
}

# --- compare with the published source data ------------------------------------------------
rows = list(csv.DictReader(open(HERE / "fig_s9.csv", encoding="utf-8")))
pub = {c: {int(r["sheet_row"]): float(r[c]) for r in rows if r[c] != ""} for c in ("E", "K")}

out = []
stats = {c: [0, 0, 0.0] for c in GEN}                 # reproduced, claimed, max |diff|
for r in range(1, 94):
    rec = {"sheet_row": r}
    for c, (r0, a, b, s0, s1) in GEN.items():
        p = pub[c][r]
        if r >= r0:
            g = a + b * u[s0 + (r - r0)]
            d = p - g
            ok = abs(d) <= TOL
            stats[c][0] += ok
            stats[c][1] += 1
            stats[c][2] = max(stats[c][2], abs(d))
            rec.update({f"{c}_published": repr(p), f"{c}_generated": repr(float(g)),
                        f"{c}_diff": "0" if d == 0 else f"{d:.2e}"})
        else:                                          # E1: not reproduced, listed for completeness
            rec.update({f"{c}_published": repr(p), f"{c}_generated": "", f"{c}_diff": ""})
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("column | sheet rows | recipe              | stream draws | reproduced | max |diff|")
for c, (r0, a, b, s0, s1) in GEN.items():
    k, n, m = stats[c]
    print(f"{c:>6} | {r0:>3}-93     | {f'{a} + {b:g}*u':<19} | {f'{s0}-{s1 - 1}':>12} | {k:>3}/{n:<3}    | {m:.2e}")
print("E1 (2.531) is not reproduced by this recipe and is not counted.")
k = sum(v[0] for v in stats.values())
n = sum(v[1] for v in stats.values())
print(f"\n{k} of {n} claimed cells reproduced (K1:K93 and E2:E93 of sheet 'Fig. S9').")
sys.exit(0 if k == n else 1)
