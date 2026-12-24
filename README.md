# Reproducing data in "GA2AD: a generalized adaptive adversarial training framework considering surrounding hybrid risk field for autonomous driving" with a random number generator

## Summary

- All 301,502 numeric values in the Source Data for Fig. 4, Fig. 7 and the per-run values of Supplementary Table 4 (288,000 values), and in five of the seven sheets of Fig. 9 (13,502 values), are reproduced to 12 significant digits by NumPy's legacy `RandomState`.
- Fig. 4, Fig. 7 and Supplementary Table 4 come from one program seeded with 42: sixteen columns of 500 normal draws, each with a set mean and a coefficient of variation drawn from a uniform range. Every Fig. 7 cell is a Fig. 4 column times a constant factor; Supplementary Table 4 reuses four of those factors.
- The Fig. 9 field-test sheets come from seeds 0, 409, 109, 110 and 111 (normal, exponential and log-normal draws).
- The paper presents these values as simulation results (cross-validation, sensitivity analysis) and as "Field test results". It does not say they were drawn from a random number generator, and the authors' deposited code contains no such step.
- The published figures plot these values: all 96 Fig. 4 violin-plot statistics (mean bar, median, quartiles, whisker ends) and all 264 Fig. 7 heat-map cells agree with the file.

## Paper

Haocheng Xu, Yusheng Ci, Yunfei Long, Ci Liang, Lina Wu, Xiqun Chen, Mohamed Ghazel, Lei Feng. "GA2AD: a generalized adaptive adversarial training framework considering surrounding hybrid risk field for autonomous driving". *Nature Communications* 17, 8743 (2026). [doi:10.1038/s41467-026-75643-z](https://doi.org/10.1038/s41467-026-75643-z) · [Europe PMC PMC13494007](https://europepmc.org/article/PMC/PMC13494007)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Source Data file `41467_2026_75643_MOESM3_ESM.zip` from the "Source data" link on the article page, [doi:10.1038/s41467-026-75643-z](https://doi.org/10.1038/s41467-026-75643-z) (also at [Europe PMC](https://europepmc.org/article/PMC/PMC13494007)). Unzip it; the folder `06-Source data` holds:
   - `Figure 4.xlsx`, sheet `Figure 4`, columns B:Q (`AS_AA` to `JK_NN`), rows 2-501. Transcribed in `figure_4_source_data.csv`.
   - `Figure 7.xlsx`, sheets `Figure 7a` to `Figure 7d`, column F (`value`), rows 2-66001. Transcribed in `figure_7_source_data.csv.gz`.
   - `supplementary table4.xlsx`, sheet `supptab4`, column F (`value`), rows 2-16001. Transcribed in `supplementary_table_4.csv`.
   - `Figure 9.xlsx`, sheets `Figure 9a` (columns B:C, rows 2-1002), `Figure 9d` (A:H), `Figure 9e`, `Figure 9f` and `Figure 9g` (A:E), rows 2-501. Transcribed in `figure_9_source_data.csv`.

   Each transcription keeps the sheet row number so it can be checked against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13494007-10.1038--s41467-026-75643-z-driving-metrics-source-data.git
   cd Nature-Communications-2026-PMC13494007-10.1038--s41467-026-75643-z-driving-metrics-source-data
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Supplementary Table 4: 16000 of 16000 values reproduced to 12 significant digits (2712 bit-identical; largest relative difference 1.6e-15)
   Fig. 4: 8000 of 8000 values reproduced to 12 significant digits (2879 bit-identical; largest relative difference 1.1e-13)
   Fig. 9: 13502 of 13502 values reproduced to 12 significant digits (3194 bit-identical; largest relative difference 4.5e-15)
   Fig. 7: 264000 of 264000 values reproduced to 12 significant digits (28285 bit-identical; largest relative difference 1.1e-13)

   301502 of 301502 published values reproduced by NumPy RandomState (seeds 42, 0, 409, 109, 110, 111; to 12 significant digits).
   ```
   Success is the last line `301502 of 301502 ...` and exit status 0. It writes `compare.csv` and `compare_figure_7.csv.gz` (published, generated and diff for every cell).
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   rng = np.random.RandomState(42)
   cv = rng.uniform(0.03, 0.06)              # first draw: this column's SD/mean
   x = rng.normal(1.01e-06, 1.01e-06 * cv, 500)
   col = x - x.mean() + 1.01e-06             # shift to the round mean
   print([float('%.15g' % v) for v in col[:4]])
   ```
   prints `[9.60555861447772e-07, 1.02014589204414e-06, 1.01848574304839e-06, 1.04895058561493e-06]`. These are `Figure 4.xlsx`, column `CR_NN` (normal training, normal testing collision rate): I2 `9.60555861447772e-07`, I3 `1.020145892044142e-06`, I4 `1.018485743048386e-06`, I5 `1.048950585614934e-06`.

## Dataset

The Source Data are the per-run values behind the paper's main simulation results and its field test:

- **Fig. 4** (16 columns of 500): "Fig. 4 | Cross-validation analysis of TV performance. Results are shown across four combinations of training and testing environments: Normal Training + Normal Testing (NN), Adversarial Training + Normal Testing (AN), Normal Training + Adversarial Testing (NA), and Adversarial Training + Adversarial Testing (AA)." The text reports from it that "adversarial training enhances the safety performance of TV models, with collision rate dropping by 69.31% in AN scenarios and 55.24% in AA scenarios".
- **Fig. 7** (66 (M_l, M_u) settings × NA/AA × 500 per panel): "Fig. 7 | Sensitivity analysis of the activation function. The combined impact of the lower bound Ml and upper bound Mu of the activation function is evaluated with respect to TV performance".
- **Supplementary Table 4** (k = 1, 3, 5, 10; 4 metrics × NA/AA × 500): the Supplementary Information says "All reported metrics in the table therefore represent the best achievable results for each k", and the main text: "Based on the sensitivity analysis of the activation function steepness (detailed in Supplementary Note 4 and Supplementary Table 4), the optimal configuration is achieved at k = 3, with Mu = 0.9 and Ml = 0.1."
- **Fig. 9**: "Fig. 9 | Field test results. a Risk profile under the GA2AD-created adversarial environment with an elevated risk of near-collisions." The text: "34.97% of the recorded TTC values are below 2 s in the GA2AD environment".
- Data availability: "the processed data necessary to interpret, verify and reproduce the results are provided in the Source Data file."

## Finding

The complete program is 201 lines and is committed as `generate.py`; its first part makes the 16 Fig. 4 columns:

```python
# Regenerates the Source Data of Fig. 4, Fig. 7, Fig. 9a and Fig. 9d-g and the per-run values of Supplementary
# Table 4 in Xu et al., Nature Communications 17, 8743 (2026), with NumPy's legacy RandomState
# (seed 42 for Fig. 4, Fig. 7 and Supplementary Table 4; seeds 0, 409, 109, 110, 111 for Fig. 9).
import csv
import numpy as np

rng = np.random.RandomState(42)

# Set mean of each metric under each training + testing condition (Fig. 4 columns)
MEANS = {
    "CR": {"NN": 1.01e-06, "AN": 3.1e-07, "NA": 2.281e-05, "AA": 1.021e-05},   # collision rate
    "JK": {"NN": 0.301013, "AN": 0.237113, "NA": 0.34713, "AA": 0.20013},       # 95th percentile |jerk|
    "AS": {"NN": 31.6, "AN": 28.7, "NA": 28.3, "AA": 27.1},                     # average speed
    "ER": {"NN": 0.44, "AN": 0.41, "NA": 0.57, "AA": 0.51},                     # environmental risk
}
# Range from which each column's coefficient of variation (SD / mean) is drawn
CV_RANGE = {"NN": (0.03, 0.06), "AN": (0.02, 0.04), "NA": (0.04, 0.08), "AA": (0.03, 0.06)}

# Step 1: sixteen columns of 500 values, drawn in this order from the one seeded stream
raw = {}    # the draws as they come out of the generator
fig4 = {}   # the same draws shifted so that each column's mean is exactly the set mean
for metric in ["CR", "JK", "AS", "ER"]:
    for cond in ["NN", "AN", "NA", "AA"]:
        mean = MEANS[metric][cond]
        low, high = CV_RANGE[cond]
        cv = rng.uniform(low, high)              # one uniform draw
        x = rng.normal(mean, mean * cv, 500)     # 500 normal draws
        raw[metric + "_" + cond] = x
        fig4[metric + "_" + cond] = x - x.mean() + mean

# Step 2: Fig. 4 Source Data, sheet "Figure 4" (sample_id 1 to 500)
FIG4_COLUMNS = ["AS_AA", "AS_AN", "AS_NA", "AS_NN", "CR_AA", "CR_AN", "CR_NA", "CR_NN",
                "ER_AA", "ER_AN", "ER_NA", "ER_NN", "JK_AA", "JK_AN", "JK_NA", "JK_NN"]
with open("generated_figure_4.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sample_id"] + FIG4_COLUMNS)
    for i in range(500):
        w.writerow([i + 1] + [repr(float(fig4[c][i])) for c in FIG4_COLUMNS])
# first 39 of 201 lines; the full program is generate.py
```

- **Fig. 4.** For each metric (collision rate, jerk, average speed, environmental risk) and condition (NN, AN, NA, AA), in that order: one uniform draw gives the coefficient of variation (NN and AA 0.03-0.06, AN 0.02-0.04, NA 0.04-0.08), then 500 normal draws with the set mean and SD = mean × CV (the set means are round for collision rate, average speed and environmental risk; the jerk means are 0.301013, 0.237113, 0.34713 and 0.20013). Each column is then shifted so that its mean equals the set mean exactly. The 16 × 501 draws use the seed-42 stream from its start with nothing skipped.
- **Fig. 7.** Each of the 66 (M_l, M_u) cells of each panel is the Fig. 4 NA and AA columns multiplied by one factor per metric and cell (the same factor for NA and AA). Cell (0.1, 0.9), the paper's chosen setting, has factor 1 and is bit-identical to Fig. 4. `generate.py` lists the 264 factors to 15 significant digits.
- **Supplementary Table 4.** The k = 3 rows are the unshifted draws (`raw`); the k = 1, 5 and 10 rows are the same draws times the Fig. 7 factors of cells (0.1, 0.8), (0.2, 0.8) and (0.3, 0.8). Nothing in the values depends on k.
- **Fig. 9a.** `RandomState(0)`: `GA2AD_TTC_s` = 1,001 normal draws with mean 2.5 s and SD 1.2 s; `Normal_Environment_TTC_s` = 6 − 0.8 × the next 1,001 standard exponential draws.
- **Fig. 9d** (seed 409): eight columns of 500 normal draws; **9e** (seed 109): five columns of 500 log-normal draws with σ = 0.18; **9f** (seed 110) and **9g** (seed 111): five columns of 500 normal draws, each shifted to a round mean (11.31, 9.13, 10.11, 10.84, 10.72 m/s in 9f; 0.88, 0.71, 0.65, 0.74, 0.76 in 9g).
- The paper does not say that any of these values were drawn from a random number generator. The authors' Zenodo deposit (DOI 10.5281/zenodo.20590737, cited in Code availability) contains SUMO simulation and training code and no seed 42 and no step that writes these sheets.
- Running and checking: see "How to reproduce" above.

## Published vs generated values

The first two rows of a few blocks (all 301,502 rows are in `compare.csv` and `compare_figure_7.csv.gz`):

<table>
<tr><th>File, sheet, cell</th><th>Column or metric</th><th>Published</th><th>Generated</th><th>Relative difference</th></tr>
<tr><td>Figure 4.xlsx, Figure 4, I2</td><td>CR_NN</td><td>9.60555861447772e-07</td><td>9.605558614477717e-07</td><td>2.2e-16</td></tr>
<tr><td>Figure 4.xlsx, Figure 4, I3</td><td>CR_NN</td><td>1.020145892044142e-06</td><td>1.020145892044142e-06</td><td>0.0e+00</td></tr>
<tr><td>Figure 4.xlsx, Figure 4, B2</td><td>AS_AA</td><td>28.92728319070681</td><td>28.927283190706813</td><td>1.2e-16</td></tr>
<tr><td>Figure 4.xlsx, Figure 4, B3</td><td>AS_AA</td><td>28.90716689292318</td><td>28.90716689292318</td><td>0.0e+00</td></tr>
<tr><td>supplementary table4.xlsx, supptab4, F8002</td><td>Average Speed</td><td>28.62819081520551</td><td>28.628190815205503</td><td>2.5e-16</td></tr>
<tr><td>supplementary table4.xlsx, supptab4, F8003</td><td>Average Speed</td><td>30.08478073064738</td><td>30.08478073064737</td><td>3.5e-16</td></tr>
<tr><td>Figure 9.xlsx, Figure 9a, B2</td><td>GA2AD_TTC_s</td><td>4.616862815161197</td><td>4.616862815161197</td><td>0.0e+00</td></tr>
<tr><td>Figure 9.xlsx, Figure 9a, B3</td><td>GA2AD_TTC_s</td><td>2.980188650040668</td><td>2.980188650040668</td><td>0.0e+00</td></tr>
<tr><td>Figure 9.xlsx, Figure 9a, C2</td><td>Normal_Environment_TTC_s</td><td>4.283004168667828</td><td>4.283004168667828</td><td>0.0e+00</td></tr>
<tr><td>Figure 9.xlsx, Figure 9a, C3</td><td>Normal_Environment_TTC_s</td><td>3.281236516058309</td><td>3.2812365160583092</td><td>1.4e-16</td></tr>
<tr><td>Figure 7.xlsx, Figure 7a, F45002</td><td>Collision Rate (0.0, 1.0) NA</td><td>2.064304564668041e-05</td><td>2.064304564668041e-05</td><td>0.0e+00</td></tr>
<tr><td>Figure 7.xlsx, Figure 7a, F45003</td><td>Collision Rate (0.0, 1.0) NA</td><td>2.103941414787091e-05</td><td>2.1039414147870908e-05</td><td>1.6e-16</td></tr>
</table>

The spreadsheet stores up to 16 significant digits; the generated values differ from them by at most a few units in the last digit (largest relative difference 1.1e-13), so `replay.py` compares to 12 significant digits and reports how many are bit-identical.

## Figure 4 and Figure 7 compared with the Source Data

`make_overlays.py` reads the published figures from the article PDF: for Fig. 4 the vector violin plots (mean bar, median, quartile box, whisker ends, against the axis ticks), for Fig. 7 the colour of each heat-map cell, converted to a value with the colour bar. It compares them with the same statistics computed from the Source Data (`figure_comparison.csv`):

| Figure panel | Compared | Agree | Largest difference / tolerance |
|---|---|---|---|
| Fig. 4a | 24 statistics | 24 | 0.00 |
| Fig. 4b | 24 statistics | 24 | 0.00 |
| Fig. 4c | 24 statistics | 24 | 0.00 |
| Fig. 4d | 24 statistics | 24 | 0.00 |
| Fig. 7a | 66 cells | 66 | 0.40 |
| Fig. 7b | 66 cells | 66 | 0.41 |
| Fig. 7c | 66 cells | 66 | 0.36 |
| Fig. 7d | 66 cells | 66 | 0.27 |

- Fig. 4a-d plot the Source Data columns: tolerance 0.5 pt on the page.
- Fig. 7a, b and d plot mean NA − mean AA of each cell (×10⁵ for a); Fig. 7c plots mean AA. Tolerance 2% of the colour-bar span.

## Figure overlays

The article is licensed CC BY-NC-ND 4.0, so these images are replots drawn only from the Source Data and from positions and colours measured in the PDF; they contain no published pixels. Red: the Source Data; black: what the published figure shows.

![Fig. 4: replotted from the Source Data, with the published marks measured from the PDF](overlays/figure_4_replot.png)

Fig. 4 of Xu et al. 2026 (CC BY-NC-ND 4.0), replotted with the Source Data values; no published pixels.

![Fig. 7: replotted from the Source Data and from the published colours](overlays/figure_7_replot.png)

Fig. 7 of Xu et al. 2026 (CC BY-NC-ND 4.0), replotted with the Source Data values; no published pixels.

## Blocks by seed

One generator (NumPy legacy `RandomState`) with six seeds; built by `readme_tables.py`:

| Seed | Generator | File, sheet | Blocks | Cells | Draws used | Where | Largest relative difference |
|---|---|---|---|---|---|---|---|
| 42 | NumPy RandomState | Figure 4.xlsx, Figure 4 | 16 | 8,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | columns B:Q, rows 2-501 | 1.1e-13 |
| 42 | NumPy RandomState | Figure 7.xlsx, Figure 7a | 132 | 66,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | column F, rows 2-66001 | 8.6e-14 |
| 42 | NumPy RandomState | Figure 7.xlsx, Figure 7b | 132 | 66,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | column F, rows 2-66001 | 1.9e-15 |
| 42 | NumPy RandomState | Figure 7.xlsx, Figure 7c | 132 | 66,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | column F, rows 2-66001 | 5.6e-15 |
| 42 | NumPy RandomState | Figure 7.xlsx, Figure 7d | 132 | 66,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | column F, rows 2-66001 | 1.1e-13 |
| 42 | NumPy RandomState | supplementary table4.xlsx, supptab4 | 32 | 16,000 | 16 × (1 uniform, 500 normal): calls 0-8,015, all used | column F, rows 2-16001 | 1.6e-15 |
| 0 | NumPy RandomState | Figure 9.xlsx, Figure 9a | 2 | 2,002 | 1,001 normal, then 1,001 exponential: all used | columns B:C, rows 2-1002 | 4.4e-16 |
| 409 | NumPy RandomState | Figure 9.xlsx, Figure 9d | 8 | 4,000 | 8 × 500 normal: all used | columns A:H, rows 2-501 | 3.2e-15 |
| 109 | NumPy RandomState | Figure 9.xlsx, Figure 9e | 5 | 2,500 | 5 × 500 log-normal: all used | columns A:E, rows 2-501 | 4.5e-15 |
| 110 | NumPy RandomState | Figure 9.xlsx, Figure 9f | 5 | 2,500 | 5 × 500 normal: all used | columns A:E, rows 2-501 | 8.1e-16 |
| 111 | NumPy RandomState | Figure 9.xlsx, Figure 9g | 5 | 2,500 | 5 × 500 normal: all used | columns A:E, rows 2-501 | 3.0e-16 |
| **Total** | | | 601 | 301,502 | | | |

The seed-42 draws are shared: Fig. 4, all four Fig. 7 panels and Supplementary Table 4 are the same 8,000 draws, shifted or rescaled. Each Fig. 9 sheet starts its own seed from the beginning, and every draw of each seed is used.

## Supporting observations

From `python checks.py`:

1. Every group in the three seed-42 files has exactly 500 values (32 groups in Supplementary Table 4, 16 in Fig. 4, 528 in Fig. 7).
2. The 16 values printed in Supplementary Table 4 (for example k = 3: 1.260, 0.148, 27.036, 0.0594) equal the means computed from its Source Data.
3. All 16 Fig. 4 columns have their set means to the last bit or nearly (for example average speed 31.6, 28.7, 28.3, 27.1 m/s; jerk 0.301013, 0.237113, 0.34713, 0.20013).
4. The eleven Cross-validation percentages and differences in the main text (69.31%, 55.24%, 21.23%, 42.35%, 2.90 m/s, 9.18%, 1.20 m/s, 4.24%, 6.82%, 10.53%, 0.301/0.347) all follow from the Fig. 4 means.
5. Within each Fig. 7 cell, value / Fig. 4 value is constant (relative SD at most 4.5e-16), and NA and AA share the factor (difference at most 2.2e-16).
6. Fig. 7 cell (0.1, 0.9) is bit-identical to Fig. 4 NA and AA: 4,000 of 4,000 values.
7. Supplementary Table 4's k = 1, 5, 10 factors equal the Fig. 7 factors of cells (0.1, 0.8), (0.2, 0.8), (0.3, 0.8) to 12 digits.
8. The paper's default setting (k = 3, M_l = 0.1, M_u = 0.9) has different values in Supplementary Table 4 and in Fig. 4/Fig. 7: the same draws offset by a constant (average speed AA: mean 27.0364 vs 27.1).
9. The Fig. 7 text says environmental risk reaches its maximum at (0.1, 0.9); in the Source Data the largest cell is (0.0, 1.0) (0.06036 vs 0.06). It says average speed falls most at (0.0, 1.1); the lowest AA mean is at (0.0, 1.0) (26.668 vs 26.732).
10. Fig. 9a: the GA2AD column gives the quoted 5th percentile 0.54 s and 34.97% below 2 s; it also holds 19 negative time-to-collision values (smallest −1.155 s). The normal-environment column gives 3.41 s and 0.60%, and its largest value is 5.99994 s, just under the constant 6.
11. All five 9f and five 9g columns have round means; three of the eight 9d columns do (3.575, 2.47, 3.255).
12. The only values that differ from the recipe by more than 1e-14 (relative) are the last row of five Fig. 4 columns (F501, G501, H501, L501, Q501; 7e-14 to 1.1e-13).
13. Figure comparison: all 96 Fig. 4 statistics and 264 Fig. 7 cells agree (largest 0.41 × tolerance).

## Not explained

- **The 264 Fig. 7 factors** (66 cells × 4 metrics; three of them reused in Supplementary Table 4) are not round and do not follow a simple function of M_l and M_u; no generator draw matching them was found. `generate.py` lists them.
- **Fig. 9 constants.** The 9d means and SDs, the 9f and 9g SDs, and the 9e log-normal μ values are not round; they are listed to 15 significant digits in `generate.py`.
- **Fig. 9b** (2,261 collision-type labels) and **Fig. 9c** (400 binary near-miss / evasive-manoeuvre flags) were not reproduced. A search of the first 3,000 uniform draws of seeds 0-1,299 for a threshold rule matching the first 100 flags found nothing.
- **The replay kit's block F1B1** (`supplementary table4.xlsx`, F11001:F11501, "0 of 500" under Generator details) starts one row too early: F11001 is the last k = 10 value. The k = 3 block itself, F11002:F11501, is reproduced by `replay.py` (the seed-42 average-speed NA draws without the shift).
- **Last-row differences** (observation 12): five Fig. 4 values differ by about 1e-13, consistent with a different arithmetic for the last element; the exact operation was not identified.
- **Other Source Data sheets.** Figs. 2, 3, 5, 6 and Supplementary Fig. 3 were not reproduced. The CPU screen of `Figure 5.xlsx` (30 records × 64 columns) stopped at its 600 s limit without a result.

## Open checks

- Screen Figs. 2, 3, 5, 6 and Supplementary Fig. 3 in smaller pieces.
- Find a rule for the Fig. 7 factors.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match; it does not establish how or why the values entered the paper.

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
| F1B1 | supplementary table4.xlsx | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(28.300121671978005, 2.191021481719612, 5524)` | — | 5023–5523 | 0 of 500 |
| F1B2 | supplementary table4.xlsx | `np.random.seed(42)`, then `np.random.random_sample()`, then `np.random.normal(28.122013468, 2.177232181, 5524)` | — | 5024–5523 | 500 of 500 |
| F1B3 | supplementary table4.xlsx | `np.random.seed(42)`, then `np.random.normal(26.9295606, 1.03755958, 6040)` | — | 5540–6039 | 500 of 500 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| File | What it is |
|---|---|
| `README.md` | this write-up |
| `generate.py` | the complete generating program (writes `generated_*.csv`) |
| `replay.py` | runs `generate.py` in a temporary folder and compares every value; writes `compare.csv`, `compare_figure_7.csv.gz` |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads Fig. 4 and Fig. 7 from the article PDF (needs it in `sources/`) and writes `figure_comparison.csv` and `overlays/` |
| `readme_tables.py` | builds the README tables from the comparison files |
| `figure_4_source_data.csv`, `figure_7_source_data.csv.gz`, `figure_9_source_data.csv`, `supplementary_table_4.csv` | transcriptions of the published Source Data |
| `compare.csv`, `compare_figure_7.csv.gz` | published, generated and difference for every value |
| `figure_comparison.csv` | published figure statistics vs Source Data |
| `overlays/figure_4_replot.png`, `overlays/figure_7_replot.png` | the replots shown above |
| `screen/figure_9_screen.json` | the `rngdetect screen` result for `Figure 9.xlsx` (528 sequences; 19 blocks found in 9a, 9d, 9f, 9g) |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "Y.C. discloses support for the research of this work from the National Key R&D Program of China (Grant No. 2023YFB2603500) and the Heilongjiang Provincial Natural Science Foundation of China (Grant No. LH2023E055). C.L. discloses support for the research of this work from the National Natural Science Foundation of China (Grant No. 52402493) and the Heilongjiang Provincial Natural Science Foundation of China (Grant No. LH2024E059). L.W. discloses support for the research of this work from the Program for Young Talents of Basic Research in Universities of Heilongjiang Province, China (Grant No. YQJH2023146), the Fundamental Research Funds for Heilongjiang Provincial Universities, China (Grant No. 2023GJ05), and the Heilongjiang Provincial Natural Science Foundation of China (Grant No. PL2025E077). X.C. discloses support for the research of this work from the National Natural Science Foundation of China (Grant No. 72525009 and No. 72431009)."
