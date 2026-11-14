"""Consistency checks on sheet "Fig. S9" (fig_s9.csv) that need no random-number generator,
plus the distribution of the two matched blocks. Needs numpy and scipy.

Layout of the sheet (no header row; letters are the Excel columns):
  A-C, D-F, G-I, J-L : four consecutive recordings of about 50 s each: time (s), a value, a 0 / -2.5 flag
  N-P, Q-T, U-X, Y-AB: a second copy: time (s), [time since segment start], the value in amperes, the value x 1e12
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig_s9.csv", encoding="utf-8")))


def col(c):
    """Column c as an array, rows 1..n (empty cells at the end dropped)."""
    v = [float(r[c]) for r in rows if r[c] != ""]
    return np.array(v)


E, K, T, AB, S, AA = col("E"), col("K"), col("T"), col("AB"), col("S"), col("AA")
print(f"sheet rows {len(rows)}; column E has {len(E)} values, K {len(K)}, T {len(T)}, AB {len(AB)}\n")

# 1. matched blocks: printed value = round(generated, 3)
u = np.random.RandomState(42).random_sample(93)
gK = 3.605 + 2 * u
gE = 1.836 + u[:92]
nK = int(sum(round(g, 3) == p for g, p in zip(gK, K[:93])))
nE = int(sum(round(g, 3) == p for g, p in zip(gE, E[1:93])))
print(f"1. printed = round(generated, 3): K1:K93 {nK} of 93, E2:E93 {nE} of 92")

# 2. the two matched blocks, as distributions
for name, x, lo, hi in (("K1:K93", K[:93], 3.605, 5.605), ("E2:E93", E[1:93], 1.836, 2.836)):
    ks = stats.kstest(x, "uniform", args=(lo, hi - lo))
    print(f"2. {name}: min {x.min()}, max {x.max()}, mean {x.mean():.3f}, sd {x.std(ddof=1):.3f} "
          f"(uniform on [{lo}, {hi}): sd {(hi - lo) / 12 ** 0.5:.3f}); KS vs that uniform p = {ks.pvalue:.2f}")

# 3. both blocks use the same draws, one row apart
d = (K[:92] - 3.605) / 2 - (E[1:93] - 1.836)
print(f"3. (K_r - 3.605)/2 and E_(r+1) - 1.836 (rows r = 1..92) differ by at most {np.abs(d).max():.5f} "
      "(rounding of E is 0.0005, of K/2 is 0.00025)")

# 4. the second copy of the sheet (columns N-AB) against the first
same = {}
for a, b in (("A", "N"), ("B", "P"), ("D", "R"), ("G", "V"), ("H", "X"), ("J", "Z")):
    same[f"{a}={b}"] = bool(np.array_equal(col(a), col(b)))
print("4. columns identical to their copy:", same)
print(f"   T x 1e-12 = S for every row: {bool(np.allclose(T * 1e-12, S, rtol=1e-9, atol=0))};"
      f" AB x 1e-12 = AA: {bool(np.allclose(AB * 1e-12, AA, rtol=1e-9, atol=0))}")

# 5. E against its copy T, and K against its copy AB
dE = T - E
nz = np.nonzero(np.abs(dE) > 1e-9)[0]
print(f"5. E vs T: {len(nz)} rows differ, rows {nz.min() + 1}-{nz.max() + 1}; "
      f"rows 94-{len(E)} identical: {bool(np.all(np.abs(dE[93:]) < 1e-9))}")
dK = AB - K
off = np.unique(np.round(dK[93:], 6))
print(f"   K vs AB: rows 94-{len(K)} differ by the constant {off.tolist()} (AB - K); "
      f"rows 1-93 differ by {dK[:93].min():.3f} to {dK[:93].max():.3f} (not constant)")
print(f"   E1:E93 range {E[:93].min()}-{E[:93].max()}; T1:T93 range {T[:93].min()}-{T[:93].max()}; "
      f"K1:K93 range {K[:93].min()}-{K[:93].max()}; AB1:AB93 range {AB[:93].min()}-{AB[:93].max()}, "
      f"means E {E[:93].mean():.2f}, T {T[:93].mean():.2f}, K {K[:93].mean():.2f}, AB {AB[:93].mean():.2f}; AB1:AB93 minus {off[0]}: "
      f"{(AB[:93] - off[0]).min():.3f}-{(AB[:93] - off[0]).max():.3f}")

# 6. continuity of the trace where the matched block ends (row 93 -> 94)
def step(x):
    return x[93] - x[92]

typ = lambda x: np.abs(np.diff(x[93:193]))
print(f"6. step from row 93 to 94: E {step(E):+.3f}, T {step(T):+.3f}; K {step(K):+.3f}, AB {step(AB):+.3f}")
print(f"   median |row-to-row step| in rows 94-194: E {np.median(typ(E)):.3f}, T {np.median(typ(T)):.3f}, "
      f"K {np.median(typ(K)):.3f}, AB {np.median(typ(AB)):.3f}")
print(f"   mean of rows 94-96: E {E[93:96].mean():.2f} (E1:E93 mean {E[:93].mean():.2f}); "
      f"T {T[93:96].mean():.2f} (T1:T93 mean {T[:93].mean():.2f})")

# 7. the other two recordings (columns B and H) have no such block
for c, cc in (("B", "P"), ("H", "X")):
    x = col(c)[:93]
    print(f"7. {c}1:{c}93: min {x.min()}, max {x.max()}, mean {x.mean():.2f} (copy in {cc} identical)")
print("   The paper reports no mean, test statistic, p-value or n derived from these columns, so there is no summary to recompute.")
