# Reproducing data in "Low curvature combined with high amorphization improves SERS sensitivity of semiconducting Rh–Se mesoporous nanospheres toward non-adsorbing resistant pollutants" with a random number generator

**Summary**

- The Source Data workbook gives the Fig. 6f SERS maps of PTFE intensity at 734 cm⁻¹ as columns on a 6 × 5 grid of positions (X 0–50 µm, Y 0–20 µm). Both AuNP columns, `PTFE Intensity 1 - AuNPs` and `PTFE Intensity 2 - AuNPs` (60 cells), are equal to NumPy normal draws after `np.random.seed(42)`.
- The recipe is `0.8 * round(np.random.normal(862.274, sd), 2)`, with sd 0.25 × 862.274 for column 1 (draws 0–29) and 0.13 × 862.274 for column 2 (draws 60–89). All 60 cells reproduce at the 3 decimals the sheet stores.
- The paper presents the maps as measurements: "Insets show SERS maps of intensity at 734 cm −1 across a 20 × 50 µm 2 area, with calculated relative standard deviation (RSD) values of 8.7% (a-Rh–Se-L) and 18.7% (AuNPs)" (Fig. 6 caption). It does not say that any values were simulated.
- The published AuNP map plots column 1: the colour read from the published map at the 30 positions agrees with column 1 at all 30 (±65 intensity units, r = 0.997). The RSD of column 1 alone is 23.61% (n−1); the RSD of the 60 generated values together is 18.77% (n−1) or 18.62% (n, as in the Methods' SD formula); the paper prints 18.7%.

## Paper

Yunqing Kang, Olga Guselnikova, Lei Fu, Norman C.-R. Chen, José Julio Gutiérrez Moreno, Joel Henzie, Yuqi Guo, Xiangyang Liu, Yingji Zhao, Wei-Hsiang Huang, Min-Hsin Yeh, Yagmur Tanis, Markus Valtiner, Stanislav Ježek, Jun Zhou, Yusuke Asakura, Kevin C.-W. Wu and Yusuke Yamauchi, "Low curvature combined with high amorphization improves SERS sensitivity of semiconducting Rh–Se mesoporous nanospheres toward non-adsorbing resistant pollutants", *Nature Communications* 17, article 9592 (2026). DOI: [10.1038/s41467-026-75365-2](https://doi.org/10.1038/s41467-026-75365-2). Europe PMC: [PMC13550441](https://europepmc.org/article/PMC/PMC13550441).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-75365-2 and download the "Source data" file under Supplementary information, `41467_2026_75365_MOESM6_ESM.xlsx` (the same file is in the PMC Open Access copy, PMC13550441). Open sheet `Figure 6`. Under the heading "Fig. 6f" (cell BH1), the values are in columns BS `PTFE Intensity 1 - AuNPs` and BT `PTFE Intensity 2 - AuNPs`, cells BS3:BT32, beside the positions in BQ `X Position (µm)` and BR `Y Position (µm)`. `sers_map_source_data.csv` in this repository transcribes columns BL:BT of rows 3–32 (the a-Rh–Se-L map columns too), with the sheet row of each, so you can check it against the workbook.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13550441-10.1038--s41467-026-75365-2-sers-map-intensities.git
   cd Nature-Communications-2026-PMC13550441-10.1038--s41467-026-75365-2-sers-map-intensities
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`). Its stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. 6f source data, sheet "Figure 6" (AuNP SERS map, 30 positions on a 10 x 5 um grid)
   np.random.seed(42); value = 0.8 * round(np.random.normal(862.274, sd), 2)
     PTFE Intensity 1 - AuNPs   column BS, draws 0-29, sd = 0.25 x 862.274: 30 of 30 equal
     PTFE Intensity 2 - AuNPs   column BT, draws 60-89, sd = 0.13 x 862.274: 30 of 30 equal
     largest |published - generated| before rounding: 0.0039

   60 of 60 cells reproduced (columns BS and BT, rows 3-32).
   ```
   Success means the last line reads `60 of 60 cells reproduced` and the exit status is 0. It also writes `compare.csv`, with the published value, the generated value before rounding, their difference and the generated value as stored, for every cell.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   np.random.seed(42)
   y = np.random.normal(862.274, 0.25 * 862.274, 30)   # column BS, draws 0-29
   for v in y[:4]:
       print(round(0.8 * round(v, 2), 3))
   np.random.normal(0, 1, 30)                          # draws 30-59
   y = np.random.normal(862.274, 0.13 * 862.274, 30)   # column BT, draws 60-89
   print(round(0.8 * round(y[0], 2), 3))
   ```
   It prints `775.48`, `665.976`, `801.52`, `952.472` and `646.848`. These are the values of sheet `Figure 6` cells BS3, BS4, BS5 and BS6 (X 0, 10, 20 and 30 µm at Y 0) and cell BT3 (X 0, Y 0).

## Dataset

Sheet `Figure 6` of the Source Data has one block per panel. The Fig. 6f block holds the two spectra (`Raman Shift (cm-1) - AuNPs`, `Intensity - AuNPs`, and the same for Rh1Se3), then two map tables of 30 rows each: `X Position (µm)`, `Y Position (µm)`, `PTFE Intensity - Rh₁Se₃`, `PTFE Intensity - Rh₁Se₃ (duplicate)` (BL:BO), and `X Position (µm)`, `Y Position (µm)`, `PTFE Intensity 1 - AuNPs`, `PTFE Intensity 2 - AuNPs` (BQ:BT).

- Fig. 6 caption: "f SERS spectra of PTFE MPs (0.5 × 10 9 particles mL −1 in WWT) on a-Rh–Se-L versus AuNPs substrates. Insets show SERS maps of intensity at 734 cm −1 across a 20 × 50 µm 2 area, with calculated relative standard deviation (RSD) values of 8.7% (a-Rh–Se-L) and 18.7% (AuNPs), indicating higher signal reproducibility on a-Rh–Se-L." and "Source data are provided as a Source data file."
- Results, "Persistent microplastic PTFE sensing": "Comparative measurements revealed that Rh 20 Se 80 exhibited higher and more uniform SERS signals, with a RSD of 8.7%, compared to 18.7% for AuNPs (Fig. 6f). This improved reproducibility may reflect a higher surface affinity of PTFE for a-Rh–Se-L, likely due to higher adsorption energy or stronger hydrophobic interactions."
- Methods, "Raman spectroscopy measurements": "In mapping mode, the objective was parked over the substrate and then scanned, with a collection time of 40 s per point."
- Data availability: "The raw data generated from the atomistic simulations in this study are publicly available via NOMAD85. Additional data are available from the corresponding authors upon reasonable request. Source data are provided with this paper."
- The paper's simulations are of atomistic models ("a 200-atom Rh20Se80 model with randomized atomic positions", hybrid-DFT Raman spectra). No sentence calls the SERS map values simulated, synthetic, random or illustrative.

## Finding

The complete program, in the order of the draws:

```python
import numpy as np

np.random.seed(42)

MEAN = 862.274
SCALE = 0.8

# column BS, 'PTFE Intensity 1 - AuNPs' (rows 3-32): draws 0-29, sd = 25% of the mean
intensity_1 = np.random.normal(MEAN, 0.25 * MEAN, 30)

# draws 30-59: not found in the source data
other = np.random.normal(0, 1, 30)

# column BT, 'PTFE Intensity 2 - AuNPs' (rows 3-32): draws 60-89, sd = 13% of the mean
intensity_2 = np.random.normal(MEAN, 0.13 * MEAN, 30)

# positions: X 0-50 um in steps of 10 within each row of the map, Y 0-20 um in steps of 5
row = 0
for y in [0, 5, 10, 15, 20]:
    for x in [0, 10, 20, 30, 40, 50]:
        value_1 = round(SCALE * round(intensity_1[row], 2), 3)   # 2 decimals, then times 0.8
        value_2 = round(SCALE * round(intensity_2[row], 2), 3)
        print(x, y, value_1, value_2)
        row = row + 1
```

- **Distributions.** Both columns are normal with the same mean, 862.274 before the factor 0.8 (689.82 after it), and standard deviations of exactly 25% and 13% of that mean. A free fit gives sd/mean 0.249998–0.250001 and 0.129999–0.130001 (observations 3–4).
- **Rounding and scale.** Each draw is rounded to 2 decimals and then multiplied by 0.8, so all 60 cells are multiples of 0.008 (observation 2). Rounding the scaled value directly to 3 decimals cannot reproduce them.
- **Stream positions.** Column 1 uses draws 0–29 and column 2 draws 60–89 of one seed-42 stream. The 30 draws between them were not found in the workbook.
- **Order.** Rows run X 0 → 50 within each Y, Y 0 → 20, in the order the sheet lists them.
- The paper does not say that these values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

First and last rows of both columns, from `compare.csv` (all 30 rows of each are there). "As stored" is the recipe value at the sheet's precision; "before rounding" is 0.8 times the normal draw.

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">X (µm)</th><th rowspan="2">Y (µm)</th><th colspan="3">PTFE Intensity 1 - AuNPs (BS), draws 0-29</th><th colspan="3">PTFE Intensity 2 - AuNPs (BT), draws 60-89</th></tr>
<tr><th>published</th><th>generated, as stored</th><th>generated, before rounding</th><th>published</th><th>generated, as stored</th><th>generated, before rounding</th></tr>
<tr><td>3</td><td>0</td><td>0</td><td>775.48</td><td>775.48</td><td>775.4799</td><td>646.848</td><td>646.848</td><td>646.8485</td></tr>
<tr><td>4</td><td>10</td><td>0</td><td>665.976</td><td>665.976</td><td>665.9749</td><td>673.168</td><td>673.168</td><td>673.1700</td></tr>
<tr><td>5</td><td>20</td><td>0</td><td>801.52</td><td>801.52</td><td>801.5162</td><td>590.608</td><td>590.608</td><td>590.6070</td></tr>
<tr><td>6</td><td>30</td><td>0</td><td>952.472</td><td>952.472</td><td>952.4730</td><td>582.544</td><td>582.544</td><td>582.5476</td></tr>
<tr><td>7</td><td>40</td><td>0</td><td>649.44</td><td>649.44</td><td>649.4383</td><td>762.68</td><td>762.68</td><td>762.6837</td></tr>
<tr><td colspan="9">rows 8-29: see <code>compare.csv</code></td></tr>
<tr><td>30</td><td>30</td><td>20</td><td>754.608</td><td>754.608</td><td>754.6101</td><td>719.304</td><td>719.304</td><td>719.3004</td></tr>
<tr><td>31</td><td>40</td><td>20</td><td>586.24</td><td>586.24</td><td>586.2362</td><td>642.312</td><td>642.312</td><td>642.3122</td></tr>
<tr><td>32</td><td>50</td><td>20</td><td>639.512</td><td>639.512</td><td>639.5152</td><td>735.848</td><td>735.848</td><td>735.8472</td></tr>
</table>

## Figure 6f compared with the source data

The two Fig. 6f insets are vector contour maps with a colour bar from 0 to 1250. `make_overlays.py` calibrates each map's X and Y axes and its colour bar on the tick marks drawn in the article PDF, reads the fill colour of the published map at each of the 30 source-data positions, and converts it to an intensity with the colour bar. The colour bar is a 21–22-pixel image (about 60 intensity units per pixel), so the tolerance is ±65 (`figure_comparison.csv`, `figure_points.csv`).

| map | source-data column | cells reproduced by the generator | positions within ±65 | mean abs. difference | Pearson r |
|---|---|---|---|---|---|
| a-Rh–Se-L | BN `PTFE Intensity - Rh₁Se₃` | 0 | 30 of 30 | 16.6 | 0.99 |
| a-Rh–Se-L | BO `PTFE Intensity - Rh₁Se₃ (duplicate)` | 0 | 28 of 30 | 24.7 | 0.936 |
| AuNPs | BS `PTFE Intensity 1 - AuNPs` | 30 | 30 of 30 | 11.7 | 0.997 |
| AuNPs | BT `PTFE Intensity 2 - AuNPs` | 30 | 8 of 30 | 146.5 | −0.003 |

- **AuNP map:** it plots column BS, the generator's draws 0–29, at every position. Column BT does not appear in the figure.
- **a-Rh–Se-L map:** it plots column BN. The "(duplicate)" column BO differs from BN in 5 rows (observation 8), and 2 of those miss the published map by more than 65.
- **RSD labels:** neither the plotted AuNP column alone (23.61% with n−1, 23.21% with n) nor column BT (12.87%, 12.66%) gives the printed 18.7%. Both AuNP columns pooled give 18.77% (n−1) and 18.62% (n). For a-Rh–Se-L, BN gives 8.76% and 8.62%, and BN and BO pooled 8.71% and 8.64%, against the printed 8.7% (observation 7). The Methods' SD formula divides by N.

The article's licence (CC BY-NC-ND 4.0) does not allow sharing adapted material, so the comparison images that include the published insets stay in the local `sources/` folder. The image below replots the source-data columns on the panel's colour scale (top) and plots, for each position, the intensity read from the published map against the file value (bottom). It contains no part of the published figure.

![Fig. 6f: source-data columns replotted, and compared with the intensities read from the published maps](overlays/figure_6f_replot.png)

## Supporting observations (`python checks.py`)

1. **Grid.** X 0, 10, …, 50 µm and Y 0, 5, …, 20 µm, 30 positions, the same in both map tables (50 × 20 µm, the caption's "20 × 50 µm 2").
2. **0.008 lattice.** All 30 BS and all 30 BT values are multiples of 0.008 (value/0.8 has at most 2 decimals). Of the a-Rh–Se-L values, 10 of 30 are (BN and BO each), and all 30 BN values have at most 2 decimals.
3. **Column BS bounds.** With every value inside its rounding interval, value/0.8 = mean + sd·z holds for mean 862.2738–862.2752 and sd 215.5675–215.5696 (sd/mean 0.249998–0.250001). Rounding mean + sd·z directly to 3 decimals has no solution.
4. **Column BT bounds.** Mean 862.2735–862.2742, sd 112.0951–112.0961 (sd/mean 0.129999–0.130001); again no 3-decimal solution.
5. **One mean.** With sd fixed at 25% and 13% of the mean, means from 862.2738 to 862.2741 reproduce all 60 cells; 862.274 is the only 3-decimal value among them.
6. **Draws 30–59** have Pearson r 0.035 and 0.087 with BN and BO.
7. **RSD.** BS 23.61% (n−1) / 23.21% (n); BT 12.87% / 12.66%; BS+BT 18.77% / 18.62%; BN 8.76% / 8.62%; BO 8.81% / 8.67%; BN+BO 8.71% / 8.64%. Paper: 18.7% (AuNPs) and 8.7% (a-Rh–Se-L).
8. **The "(duplicate)" column.** BO equals BN in 25 of 30 rows. It differs in rows 6 (BN 1101, BO 992.28), 12 (1103, 1092), 21 (991, 1091), 23 (992, 952.6) and 30 (1010, 1014). These are the only 5 integers in BN.
9. **Figure comparison:** the table above.
10. **Means.** BS 657.37 and BT 690.97, against the recipe's 0.8 × 862.274 = 689.8192.

**Peer review.** The Transparent Peer Review File (`41467_2026_75365_MOESM5_ESM.pdf`, linked from the [article page](https://www.nature.com/articles/s41467-026-75365-2)) shows the comparison was in the first submission. Reviewer #2, first round (Version 0): "I do appreciate that the reproducibility of the SERS measurements is better for Rh-Se than Au. This is indeed interesting. too bad that this is not confirmed for Au/HCB". The authors' reply added HCB measurements on AuNPs. No reviewer or editor asked for the raw map data or commented on the map values.

## Not explained

- **Draws 30–59.** The stream position of column BT implies 30 draws between the two columns. They were not found in the workbook: the a-Rh–Se-L columns show no relation to them (observation 6), and the screen of all 2,209 numeric sequences of the workbook matched only BS and BT. A further `rngdetect screen` of BN and BO, with BS as a positive control, found BS (seed 42, draws 0–29) and nothing in BN or BO (`screen/rh_se_map_columns.screen.json`).
- **The constants.** Why the mean is 862.274 and why each value is multiplied by 0.8 is not known. 0.8 × 862.274 = 689.82 is close to BT's mean (690.97) but not BS's (657.37).
- **The a-Rh–Se-L columns** (BN, BO) are not reproduced by any generator tested. The 5 rows where the "(duplicate)" column differs, and the 5 integer values in BN, are not explained.
- **The printed RSDs** (18.7%, 8.7%) are not equal to the RSD of the plotted columns alone; they are closest to the pooled columns (observation 7).

## Open checks

- Whether the authors have the instrument map files (Renishaw inVia) for the two Fig. 6f maps.
- Whether the Source Data supplied at first submission differs from the published workbook.
- The Supplementary Fig. 37 sheet holds another AuNP map (33 positions, HCB at 382 cm⁻¹); the workbook screen did not match it, and a seed-42 normal fit leaves residuals of several thousand.
- No earlier version (preprint or thesis) of this work was searched for beyond the article record.

## Technical notes

- Legacy `np.random.normal(loc, scale, n)` returns `loc + scale·z`, with z from the polar method on MT19937, made in pairs. Each block here starts on a pair boundary (kit label `numpy_legacy:normal:even`).
- The replay kit's per-block fits (`689.819 + 172.455 z`, `689.819 + 89.676 z`, in "Generator details" below) treat the stored values as 3-decimal numbers rounded once; that is why the kit counts only 9 of 30 and 9 of 29 cells as reproduced. Rounding each draw to 2 decimals before the factor 0.8, as `replay.py` does, reproduces all 60.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_75365_MOESM6_ESM.xlsx, sheet Figure 6, BS3:BS32 | `np.random.seed(42)`, then `np.random.normal(689.819445798158, 172.45500655044356, 30)` | — | 0–29 | 9 of 30 |
| F1B2 | 41467_2026_75365_MOESM6_ESM.xlsx, sheet Figure 6, BT3:BT32 | `np.random.seed(42)`, then `np.random.normal(689.8190643507644, 89.67639769667952, 90)` | — | 60–89 | 9 of 29 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `sers_map_source_data.csv` | `41467_2026_75365_MOESM6_ESM.xlsx`, sheet `Figure 6`, columns BL:BT, rows 3–32, transcribed |
| `replay.py` | regenerates columns BS and BT and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated, difference and generated-as-stored for each of the 60 cells |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads the Fig. 6f insets from the article PDF; writes `figure_points.csv`, `figure_comparison.csv` and `overlays/figure_6f_replot.png` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_points.csv` | intensity read from each published map at the 30 positions |
| `figure_comparison.csv` | per map and column: positions within tolerance |
| `overlays/figure_6f_replot.png` | the replot and comparison (no published pixels) |
| `screen/` | input and output of an `rngdetect screen` run (0.6.1, standard mode) on BN, BO and, as a positive control, BS |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The authors gratefully acknowledge the support of the JST-ERATO Yamauchi Materials Space-Tectonics Project (JPMJER2003). Y.Y. discloses support for the research of this work from the Australian Research Council (ARC) (FL230100095). Y.K. discloses support for publication of this work from ARC (DE260101548) and Japan Society for the Promotion of Science (26K17641). O.G. acknowledges the FFG FO999923096 project and Austrian Science Fund (FWF) (10.55776/COE5) (Cluster of Excellence MECS). J.G.M. acknowledges the AI4S fellowship within the “Generación D” initiative by Red.es, Ministerio para la Transformación Digital y de la Función Pública, for talent attraction (C005/24-ED CV1), funded by NextGenerationEU through the Recovery, Transformation and Resilience Plans (PRTR), the MLALH project from the EIG CONCERT-JAPAN program and the MaX Center of Excellence, supported by the European Union and the Spanish State Research Agency with project no. PCI2023-143426 (MCIN/AEI/10.13039/501100011033), and EU grant agreement 101093374 and PCI2022-135083-5602, respectively. The electron microscopy work was supported by the Advanced Research Infrastructure for Materials and Nanotechnology in Japan (ARIM) of the Ministry of Education, Culture, Sports, Science and Technology (MEXT) of Japan, proposal number JPMXP1226NM5072. This work used the Queensland node of the NCRIS-enabled Australian National Fabrication Facility (ANFF)."
