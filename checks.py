"""Consistency checks on the Fig. 6f SERS-map source data that need no knowledge of the seed,
plus the bounds of the recipe constants. Reads sers_map_source_data.csv and figure_comparison.csv."""

import csv
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'sers_map_source_data.csv', encoding='utf-8')))
col = lambda name: np.array([float(r[name]) for r in rows])
BN, BO = col('PTFE Intensity - Rh₁Se₃'), col('PTFE Intensity - Rh₁Se₃ (duplicate)')
BS, BT = col('PTFE Intensity 1 - AuNPs'), col('PTFE Intensity 2 - AuNPs')
X, Y = col('X Position (µm) [BQ]'), col('Y Position (µm) [BR]')
n = 0


def obs(text):
    global n
    n += 1
    print(f'{n}. {text}')


# 1. grid
obs(f"Grid: X {sorted(set(X.astype(int).tolist()))} um, Y {sorted(set(Y.astype(int).tolist()))} um"
    f', {len(X)} positions per column; '
    f'the same X/Y columns sit beside the a-Rh-Se-L columns (BL:BM equal BQ:BR: '
    f'{all(float(r["X Position (µm) [BL]"]) == float(r["X Position (µm) [BQ]"]) and float(r["Y Position (µm) [BM]"]) == float(r["Y Position (µm) [BR]"]) for r in rows)}).')

# 2. the 0.008 lattice
def on_lattice(v, step):
    return int(sum(Fraction(repr(float(x))) / Fraction(step) == round(Fraction(repr(float(x))) / Fraction(step)) for x in v))


obs(f'Multiples of 0.008: BS {on_lattice(BS, "0.008")} of 30, BT {on_lattice(BT, "0.008")} of 30 '
    f'(so value / 0.8 has at most 2 decimals). For comparison BN {on_lattice(BN, "0.008")} of 30, '
    f'BO {on_lattice(BO, "0.008")} of 30; BN values with at most 2 decimals: '
    f'{on_lattice(BN, "0.01")} of 30.')

# 3. constants: free affine fit of value/0.8 on the draws, with every value inside its rounding interval
z = np.random.RandomState(42).standard_normal(90)


def bounds(t, zz, h):
    A = np.r_[np.c_[np.ones(len(t)), zz], -np.c_[np.ones(len(t)), zz]]
    b = np.r_[t + h, -(t - h)]
    out = []
    for obj in ([1, 0], [-1, 0], [0, 1], [0, -1]):
        r = linprog(obj, A_ub=A, b_ub=b, bounds=[(None, None)] * 2)
        out.append(r.x if r.status == 0 else None)
    return out


for name, v, off in (('BS', BS, 0), ('BT', BT, 60)):
    direct = bounds(v, z[off:off + 30], 0.0005)
    via = bounds(v / 0.8, z[off:off + 30], 0.005)
    m_lo, m_hi = via[0][0], via[1][0]
    s_lo, s_hi = sorted((via[3][1], via[2][1]))
    obs(f'{name} (draws {off}-{off + 29}): value = mean + sd*z rounded to 3 decimals has no solution '
        f'({"none" if direct[0] is None else "found"}); value/0.8 = mean + sd*z rounded to 2 decimals holds for '
        f'mean {m_lo:.4f} to {m_hi:.4f}, sd {s_lo:.4f} to {s_hi:.4f}, '
        f'sd/mean {s_lo / m_hi:.6f} to {s_hi / m_lo:.6f}.')

# 4. one mean for both columns
ok = []
for m in np.round(np.arange(862.2700, 862.2781, 0.0001), 4):
    good = all(np.all(np.round(0.8 * np.round(m + f * m * z[o:o + 30], 2), 3) == v)
               for f, o, v in ((0.25, 0, BS), (0.13, 60, BT)))
    if good:
        ok.append(m)
obs(f'With sd = 0.25 x mean (BS) and 0.13 x mean (BT), the means on a 0.0001 grid that reproduce all 60 cells '
    f'run from {min(ok):.4f} to {max(ok):.4f} ({len(ok)} values); 862.274 is the only 3-decimal one '
    f'among them: {[float(m) for m in ok if round(m, 3) == m]}.')

# 5. the stream gap
r_bn = [np.corrcoef(BN, z[30:60])[0, 1], np.corrcoef(BO, z[30:60])[0, 1]]
obs(f'Draws 30-59 against the a-Rh-Se-L columns: Pearson r = {r_bn[0]:.3f} (BN) and {r_bn[1]:.3f} (BO); '
    'no linear relation. These draws are not found in the sheet (see screen/).')

# 6. RSD
def rsd(v, ddof):
    return 100 * v.std(ddof=ddof) / v.mean()


lines = []
for label, v in (('AuNPs BS', BS), ('AuNPs BT', BT), ('AuNPs BS+BT (60)', np.r_[BS, BT]),
                 ('a-Rh-Se-L BN', BN), ('a-Rh-Se-L BO', BO), ('a-Rh-Se-L BN+BO (60)', np.r_[BN, BO])):
    lines.append(f'{label}: mean {v.mean():.2f}, RSD {rsd(v, 1):.2f}% (n-1), {rsd(v, 0):.2f}% (n)')
obs('RSD (paper: 18.7% AuNPs, 8.7% a-Rh-Se-L; Methods SD formula divides by N): ' + '; '.join(lines) + '.')

# 7. duplicate column
d = np.nonzero(BN != BO)[0]
obs(f'BO "(duplicate)" equals BN in {30 - len(d)} of 30 rows. It differs in rows '
    + ', '.join(f'{rows[i]["sheet_row"]} (BN {BN[i]:g}, BO {BO[i]:g})' for i in d)
    + f'; BN holds an integer in {int(sum(float(x).is_integer() for x in BN[d]))} of these {len(d)} rows and in '
    f'{int(sum(float(x).is_integer() for x in BN))} of 30 overall.')

# 8. figure comparison
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
obs('Fig. 6f insets read at the 30 positions (make_overlays.py): ' + '; '.join(
    f'{c["map"].split(", ")[1]} map vs {c["source_data_column"].split(" (")[-1].rstrip(")")}: '
    f'{c["within_tolerance"]} of 30 within ±{float(c["tolerance"]):.0f}, mean |diff| {c["mean_abs_difference"]}, '
    f'r {c["pearson_r"]}' for c in fc) + '.')

# 9. AuNP means against the recipe mean
obs(f'Column means: BS {BS.mean():.2f}, BT {BT.mean():.2f}; recipe mean 0.8 x 862.274 = {0.8 * 862.274:.4f}.')
