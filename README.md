# Reproducing data in "Accelerating spiking neural networks with photonic reconfigurable devices" with a random number generator

**Summary**

- 185 numbers in sheet "Fig. S9" of the paper's Source Data file equal the output of NumPy's legacy random generator (`RandomState`, seed 42, equivalent to MATLAB's `rng(42); rand`): rows 1-93 of column K and rows 2-93 of column E, each to the three decimals stored in the sheet.
- Column K is `3.605 + 2*u` and column E is `1.836 + u`, where `u` is the first 92-93 draws of the stream. Both columns use the same draws, one row apart.
- The paper presents Supplementary Fig. 9 as a measured demonstration: "consecutive switching from electrical neuron mode to optical synapse mode was demonstrated". It does not say that any part of the data was generated.
- The sheet holds a second copy of the same recordings. For columns E and K the copy is identical to the first from row 94 on (K up to a constant offset), but differs in exactly the 93 rows that the generator reproduces.
- Columns B and H and the copies of E and K (T and AB) are not reproduced by any generator in the index (`screen/`).

## Paper

Lu C., Xu K., Liu J., Ding Y., Yu J., Song J., Meng J., Wang T., Guo S., Jin X., Zhu H., Sun Q., Zhang D. W., Xu N., Fan Y., Chen L. "Accelerating spiking neural networks with photonic reconfigurable devices." *Nature Communications* 2026; 17: 5367. [doi:10.1038/s41467-026-72119-y](https://doi.org/10.1038/s41467-026-72119-y) · [Europe PMC](https://europepmc.org/article/PMC/PMC13276174). Fudan University, Shandong University and others.

## Dataset

The Source Data workbook (`41467_2026_72119_MOESM3_ESM.xlsx`) has one sheet per figure panel. Sheet `Fig. S9` (862 rows, 28 columns, no header row) belongs to Supplementary Fig. 9, whose legend in the Supplementary Information PDF (`41467_2026_72119_MOESM1_ESM.pdf`, page 10) reads "Consecutive operation between electro-neuron and opto-synapse within PRDs." The figure plots Current (pA) against Time (s), 0-200 s. The Results section ("The PRD array to drive PSNA") says: "To illustrate the advance of the reconfigurable device with hybrid stimuli, consecutive switching from electrical neuron mode to optical synapse mode was demonstrated, as shown in Fig. 3f and Supplementary Fig. 9." The Data availability statement says: "The data that support the findings of this study are available from the corresponding author upon request. Source data are provided with this paper."

The sheet has no column names. Columns A-L are four recordings of about 50 s (time, value, a 0/-2.5 flag): A-C (0-50 s), D-F (50-100 s), G-I (100-150 s), J-L (150-200 s). Columns N-AB repeat them with the value also in amperes. The value columns B, E, H, K look like the plotted current in pA (in the copy, T is the ampere column S × 10¹²), but the sheet does not label them. `fig_s9.csv` transcribes the sheet with Excel column letters as names and `sheet_row` as the Excel row (`transcribe.py` made it).

## Finding

```python
import numpy as np
np.random.seed(42)                     # MATLAB: rng(42)
u = np.random.random_sample(93)        # MATLAB: u = rand(93,1)
K = 3.605 + 2 * u                      # K1:K93   (uniform on 3.605-5.605)
np.random.seed(42)
u = np.random.random_sample(93)
E = 1.836 + 1 * u[:92]                 # E2:E93   (uniform on 1.836-2.836)
```

- Both blocks are uniform draws with round parameters. K's 93 values lie in 3.616-5.579, E's 92 in 1.842-2.823.
- They use stream positions 0-92 (K) and 0-91 (E) of the same seed-42 stream: E2 is K1's draw, E3 is K2's, and so on.
- Every reproduced cell equals the generated value rounded to three decimals, the precision the sheet stores.
- Row 1 of column E (2.531) is not reproduced (see "Not explained").
- The paper does not say that any of these values were simulated or generated.
- The screen's chance estimate for each match is about 10⁻²⁰⁰ (K) and 10⁻¹⁵⁹ (E) (`screen/`).

`python replay.py` (NumPy only) regenerates the cells, writes `compare.csv` and exits non-zero on any mismatch. Its last line is:

    185 of 185 claimed cells reproduced (K1:K93 and E2:E93 of sheet 'Fig. S9').

`octave --no-gui --quiet replay.m` (or MATLAB) ends with `185 of 185 claimed cells reproduced in MATLAB/Octave.`

## Published vs generated values

Generated values are rounded to three decimals as stored. Columns T and AB are the sheet's second copy of E and K, shown for comparison (published values only). `compare.csv` has all 93 rows with the generator's exact output.

<table>
<tr><th rowspan="2">sheet row</th><th colspan="2">K</th><th rowspan="2">AB (copy of K)</th><th colspan="2">E</th><th rowspan="2">T (copy of E)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1</td><td>4.354</td><td>4.354</td><td>8.744</td><td>2.531</td><td>&ndash;</td><td>13.348</td></tr>
<tr><td>2</td><td>5.506</td><td>5.506</td><td>7.387</td><td>2.211</td><td>2.211</td><td>11.982</td></tr>
<tr><td>3</td><td>5.069</td><td>5.069</td><td>6.834</td><td>2.787</td><td>2.787</td><td>10.729</td></tr>
<tr><td>92</td><td>5.031</td><td>5.031</td><td>3.398</td><td>1.956</td><td>1.956</td><td>7.66</td></tr>
<tr><td>93</td><td>5.127</td><td>5.127</td><td>6.376</td><td>2.549</td><td>2.549</td><td>10.087</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Rounding.** `round(generated, 3)` equals the published value in 93 of 93 cells of K1:K93 and 92 of 92 of E2:E93.
2. **Uniform distribution.** K1:K93 has mean 4.554 and sd 0.602 (uniform on 3.605-5.605: sd 0.577); a Kolmogorov-Smirnov test against that uniform gives p = 0.44. E2:E93 has mean 2.307 and sd 0.301 (uniform sd 0.289), p = 0.38.
3. **Shared draws.** (K_r − 3.605)/2 and E_(r+1) − 1.836 differ by at most 0.0005 (rounding) for rows 1-92.
4. **A second copy of the sheet disagrees in exactly these rows.** Columns N-AB repeat A-L. Columns A, B, D, G, H, J equal their copies N, P, R, V, X, Z; in the copy, T equals the ampere column S times 10¹² and AB equals AA times 10¹² in every row. E equals its copy T from row 94 to 862 (769 rows) but differs in rows 1-93 (93 rows): E1:E93 lies in 1.842-2.823, T1:T93 in 6.999-13.348. K equals its copy AB minus a constant 4.139 in rows 94-861 (768 rows), but AB − K is not constant in rows 1-93 (−1.633 to 4.390).
5. **Discontinuity in E.** At the end of the block E steps by +8.788 from row 93 to 94 (2.549 to 11.337); the same step in T is +1.250 (10.087 to 11.337). The median row-to-row step in rows 94-194 is 1.288. In K the step is −1.619 (K's median step is 1.305), so K's boundary is not unusual.
6. **Where the block sits.** The mean of E rows 94-96 is 13.00, against 2.31 for E1:E93.
7. **Other recordings.** B1:B93 (0.985-14.041) and H1:H93 (4.427-22.099) equal their copies, and the screen found no generated block in B or H (`screen/`).
8. **No paper statistic to recheck.** The paper reports no mean, test statistic, p-value or n derived from these columns.

## Not explained

- **E1 = 2.531.** It lies inside E's range, but E2:E93 already use draws 0-91, so E1 would need a draw before the first. Whether E1 is a measurement or was produced some other way is open.
- **The constant 4.139** between K and AB from row 94 on, and why K's first 93 rows do not equal AB's first 93 rows minus it.
- **Which version was plotted.** Supplementary Fig. 9 is a 636 × 446 pixel raster in the Supplementary Information; it cannot show whether the first 5 s of the 50-100 s and 150-200 s recordings follow E and K (about 2.3 and 4.6 pA) or T and AB (about 9.8 and 6.4 pA).
- **Other sheets.** The original screen of the whole workbook (113,989 sequences) reported only column K. A screen of every window of every sheet did not finish (`screen/README.txt`), so other generated blocks in other sheets are not excluded.
- **Why the values entered the file.** A placeholder or baseline that was meant to be replaced, or a smoothing or filler step, would fit; so would other explanations. The files do not say.

## Open checks

- The original instrument files for the 50-100 s and 150-200 s recordings (available "from the corresponding author upon request"), to see which version of rows 1-93 is the measurement.
- A higher-resolution figure to see which version is plotted.
- An earlier version of the work: a title search on arXiv found none; bioRxiv, theses and conference papers were not searched.

## Technical notes

- Generator `numpy_legacy:uniform`: `RandomState(42).random_sample(n)`, 53-bit doubles built from two 32-bit outputs each. MATLAB's `rng(42); rand` is the same stream. Octave reproduces it only after loading `mt19937_seed42_state.txt` (624 words of `RandomState(42).get_state()`, then 1); `replay.m` does this.
- E is `1.836 + 1*u` with the unit scale, so E2:E93 − 1.836 are the draws themselves.
- The sheet stores numbers with three decimals and drops trailing zeros (for example 5.27); `replay.py` uses one tolerance of 0.0005 for every cell.
- Screen inputs and outputs are in `screen/`; the screen was run on the CPU with `--jobs 1`.
- The "Generator details" section is the screen's own kit. It covers only column K (93 cells) and labels it `'4.354'`, because the sheet has no header row and the first value was read as the name. E2:E93 was found afterwards in this review.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_72119_MOESM3_ESM.xlsx [Fig. S9], column '4.354' | `np.random.seed(42)`, then `3.605 + 2 * np.random.random_sample(93)` | `rng(42)`, then `3.605 + 2 * rand(93, 1)` | 0–92 | 93 of 93 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `fig_s9.csv` | sheet "Fig. S9" of the Source Data, transcribed (all 862 rows, columns A-AB) |
| `transcribe.py` | makes `fig_s9.csv` from the workbook in `sources/` (needs openpyxl) |
| `replay.py` | regenerates the 185 cells with NumPy and compares them; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed42_state.txt` | the same recipe in MATLAB/Octave |
| `checks.py` | consistency checks that need no generator (needs scipy) |
| `compare.csv` | published, generated (the generator's exact output) and diff (published − generated) for K1:K93 and E1:E93 |
| `screen/` | inputs and outputs of the `rngdetect` screens of this sheet's columns |
| `requirements.txt`, `.gitignore` | dependencies; `sources/` is not committed |
| `sources/` | the Source Data workbook, the Supplementary Information PDF and the article XML, from the PMC Open Access bucket; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by the NSFC (92573202, 62574061, 12474071), Science and Technology Commission of Shanghai Municipality (25LN3201100), and the “Shuguang Program” supported by the Shanghai Education Development Foundation, Natural Science Foundation of Shandong Province (ZR2025QB50, ZR2025ZD23, ZR2024YQ051), the Taishan Scholar Foundation of Shandong Province (tsqn202507058, tsqn202408006), and the Qilu Young Scholar Program of Shandong University, and the Shanghai Municipal Education Commission. Fudan University Nano Information Science Innovation Support Center Project, Ministry of Education of China."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
