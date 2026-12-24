"""Regenerate the two AuNP SERS-map columns of the Fig. 6 source data and compare every cell.

Source: 41467_2026_75365_MOESM6_ESM.xlsx (Source Data), sheet "Figure 6",
columns BS "PTFE Intensity 1 - AuNPs" and BT "PTFE Intensity 2 - AuNPs", rows 3-32.
The transcription is sers_map_source_data.csv.

Recipe (NumPy legacy RandomState, seed 42, one stream):
    draws  0-29 -> column BS: 0.8 * round(normal(862.274, 0.25 * 862.274), 2)
    draws 30-59 -> not found in the source data
    draws 60-89 -> column BT: 0.8 * round(normal(862.274, 0.13 * 862.274), 2)

Writes compare.csv (published, generated = 0.8 * the unrounded normal value, diff) and exits
non-zero unless every one of the 60 cells equals the recipe at the 3 decimals the sheet holds.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MEAN = 862.274
SCALE = 0.8

np.random.seed(42)
col_bs = np.random.normal(MEAN, 0.25 * MEAN, 30)   # draws 0-29
gap = np.random.normal(0, 1, 30)                    # draws 30-59 (not in the sheet)
col_bt = np.random.normal(MEAN, 0.13 * MEAN, 30)   # draws 60-89
GEN = {'PTFE Intensity 1 - AuNPs': ('BS', 0, col_bs), 'PTFE Intensity 2 - AuNPs': ('BT', 60, col_bt)}

rows = list(csv.DictReader(open(HERE / 'sers_map_source_data.csv', encoding='utf-8')))
out = []
tally = {}
for name, (letter, first_draw, y) in GEN.items():
    ok = 0
    for i, r in enumerate(rows):
        pub = float(r[name])
        exact = SCALE * float(y[i])                       # before rounding
        recipe = round(SCALE * round(float(y[i]), 2), 3)  # 2-decimal value times 0.8, as stored
        good = recipe == pub
        ok += good
        d = pub - exact
        out.append({'sheet_row': r['sheet_row'], 'X Position (µm)': r['X Position (µm) [BQ]'],
                    'Y Position (µm)': r['Y Position (µm) [BR]'], 'column': name,
                    'cell': f'{letter}{r["sheet_row"]}', 'draw': first_draw + i,
                    'published': r[name], 'generated': repr(exact),
                    'diff': '0' if d == 0 else f'{d:.2e}',
                    'generated_as_stored': repr(recipe)})
    tally[name] = ok

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Fig. 6f source data, sheet "Figure 6" (AuNP SERS map, 30 positions on a 10 x 5 um grid)')
print('np.random.seed(42); value = 0.8 * round(np.random.normal(862.274, sd), 2)')
for name, (letter, first_draw, y) in GEN.items():
    sd = '0.25' if letter == 'BS' else '0.13'
    print(f'  {name:26s} column {letter}, draws {first_draw}-{first_draw + 29}, sd = {sd} x 862.274: '
          f'{tally[name]} of 30 equal')
print('  largest |published - generated| before rounding: '
      f'{max(abs(float(o["published"]) - float(o["generated"])) for o in out):.4f}')
n_ok = sum(tally.values())
print(f'\n{n_ok} of 60 cells reproduced (columns BS and BT, rows 3-32).')
sys.exit(0 if n_ok == 60 else 1)
