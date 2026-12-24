"""Consistency checks that need no random-number generator: the paper's own numbers recomputed from
the Source Data, the structure shared by Supplementary Table 4, Fig. 4 and Fig. 7, and the comparison
with the published figures (figure_comparison.csv, written by make_overlays.py)."""
import csv
import gzip
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f"\n{n_obs}. {text}")


# ---- load the transcriptions
supp4 = {}
for r in csv.DictReader(open(HERE / "supplementary_table_4.csv", encoding="utf-8")):
    supp4.setdefault((int(r["k"]), r["metric"], r["condition"]), []).append(float(r["value"]))
supp4 = {k: np.array(v) for k, v in supp4.items()}
fig4 = {}
for r in csv.DictReader(open(HERE / "figure_4_source_data.csv", encoding="utf-8")):
    for k, v in r.items():
        if k not in ("sheet_row", "sample_id"):
            fig4.setdefault(k, []).append(float(v))
fig4 = {k: np.array(v) for k, v in fig4.items()}
fig7 = {}
with gzip.open(HERE / "figure_7_source_data.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        key = (r["metric"], round(float(r["M_l"]), 1), round(float(r["M_u"]), 1), r["condition"])
        fig7.setdefault(key, []).append(float(r["value"]))
fig7 = {k: np.array(v) for k, v in fig7.items()}
fig9 = {}
for r in csv.DictReader(open(HERE / "figure_9_source_data.csv", encoding="utf-8")):
    fig9.setdefault((r["sheet"], r["column"]), []).append(float(r["value"]))
fig9 = {k: np.array(v) for k, v in fig9.items()}
METRICS = [("CR", "Collision Rate"), ("JK", "95th Percentile Absolute Jerk"), ("AS", "Average Speed"),
           ("ER", "Environmental Risk")]

obs("Group sizes. Every group in the three files has exactly 500 values.")
for name, d in (("Supplementary Table 4", supp4), ("Fig. 4", fig4), ("Fig. 7", fig7)):
    sizes = sorted({len(v) for v in d.values()})
    print(f"   {name}: {len(d)} groups, sizes {sizes}")

obs("Supplementary Table 4 as printed in the Supplementary Information (k, M_l, M_u, then "
    "'Delta Collision Rate (1e-5)', 'Delta |Jerk|95th', 'Average Speed', 'Delta Environmental Risk') "
    "recomputed from the Source Data: Delta = mean of the NA rows - mean of the AA rows; speed = mean of the AA rows.")
PRINTED = {1: ("1.120", "0.113", "26.866", "0.0561"), 3: ("1.260", "0.148", "27.036", "0.0594"),
           5: ("1.057", "0.103", "26.896", "0.0547"), 10: ("1.057", "0.122", "26.972", "0.0575")}
agree = 0
for k, printed in PRINTED.items():
    m = {s: (supp4[(k, n, "NA")].mean(), supp4[(k, n, "AA")].mean()) for s, n in METRICS}
    calc = [(m["CR"][0] - m["CR"][1]) * 1e5, m["JK"][0] - m["JK"][1], m["AS"][1], m["ER"][0] - m["ER"][1]]
    shown = [f"{c:.{len(p.split('.')[1])}f}" for c, p in zip(calc, printed)]
    agree += sum(a == b for a, b in zip(shown, printed))
    print(f"   k = {k:>2}: printed {', '.join(printed)} | from the file {', '.join(shown)}")
print(f"   {agree} of 16 printed values equal the file's values at the printed precision")

obs("Fig. 4: each of the 16 columns has its set mean (MEANS in generate.py), to the last bit or nearly (mean as computed by NumPy).")
for s, n in METRICS:
    print("   " + "  ".join(f"{s}_{c} {float(fig4[s + '_' + c].mean())!r}" for c in ("NN", "AN", "NA", "AA")))

obs("The numbers in the main text (Cross-validation section) recomputed from the Fig. 4 Source Data means.")
m = {k: v.mean() for k, v in fig4.items()}
lines = [
    ("collision rate drop NN -> AN, quoted 69.31%", 100 * (m["CR_NN"] - m["CR_AN"]) / m["CR_NN"], "%"),
    ("collision rate drop NA -> AA, quoted 55.24%", 100 * (m["CR_NA"] - m["CR_AA"]) / m["CR_NA"], "%"),
    ("|jerk|95th NN and NA, quoted about 0.301 and 0.347", None, f"{m['JK_NN']:.3f} and {m['JK_NA']:.3f}"),
    ("|jerk|95th reduction AN vs NN, quoted 21.23%", 100 * (m["JK_NN"] - m["JK_AN"]) / m["JK_NN"], "%"),
    ("|jerk|95th reduction AA vs NA, quoted 42.35%", 100 * (m["JK_NA"] - m["JK_AA"]) / m["JK_NA"], "%"),
    ("average speed NN - AN, quoted 2.9 m/s", m["AS_NN"] - m["AS_AN"], " m/s"),
    ("average speed reduction AN vs NN, quoted 9.18%", 100 * (m["AS_NN"] - m["AS_AN"]) / m["AS_NN"], "%"),
    ("average speed NA - AA, quoted 1.2 m/s", m["AS_NA"] - m["AS_AA"], " m/s"),
    ("average speed reduction AA vs NA, quoted 4.24%", 100 * (m["AS_NA"] - m["AS_AA"]) / m["AS_NA"], "%"),
    ("environmental risk NN -> AN, quoted 0.44 -> 0.41, 6.82%", 100 * (m["ER_NN"] - m["ER_AN"]) / m["ER_NN"], "%"),
    ("environmental risk NA -> AA, quoted 0.57 -> 0.51, 10.53%", 100 * (m["ER_NA"] - m["ER_AA"]) / m["ER_NA"], "%"),
]
for text, val, unit in lines:
    print(f"   {text}: file gives " + (unit if val is None else f"{val:.2f}{unit}"))

obs("Fig. 7: within each metric and condition, every one of the 66 (M_l, M_u) cells is the same 500 values "
    "times one factor, and the NA and AA groups of a cell share that factor.")
for s, n in METRICS:
    worst_shape = worst_pair = 0.0
    for (ml, mu) in sorted({(k[1], k[2]) for k in fig7 if k[0] == n}):
        r_na = fig7[(n, ml, mu, "NA")] / fig4[s + "_NA"]
        r_aa = fig7[(n, ml, mu, "AA")] / fig4[s + "_AA"]
        worst_shape = max(worst_shape, r_na.std() / r_na.mean(), r_aa.std() / r_aa.mean())
        worst_pair = max(worst_pair, abs(r_na.mean() / r_aa.mean() - 1))
    print(f"   {n}: largest relative SD of value / Fig. 4 column within a cell {worst_shape:.1e}; "
          f"largest NA-vs-AA factor difference {worst_pair:.1e}")

obs("Fig. 7 cell (M_l 0.1, M_u 0.9) is the Fig. 4 NA and AA columns themselves.")
same = sum(int((fig7[(n, 0.1, 0.9, c)] == fig4[s + "_" + c]).sum()) for s, n in METRICS for c in ("NA", "AA"))
print(f"   {same} of 4000 values bit-identical")

obs("Supplementary Table 4: the k = 1, 5 and 10 rows are the k = 3 row times the Fig. 7 factor of the "
    "row's own (M_l, M_u) cell; nothing in the values depends on k.")
CELL = {1: (0.1, 0.8), 5: (0.2, 0.8), 10: (0.3, 0.8)}
for s, n in METRICS:
    out = []
    for k, (ml, mu) in CELL.items():
        r4 = supp4[(k, n, "NA")] / supp4[(3, n, "NA")]
        r7 = fig7[(n, ml, mu, "NA")] / fig7[(n, 0.1, 0.9, "NA")]
        out.append(f"k={k}: {r4.mean():.12f} vs cell ({ml}, {mu}) {r7.mean():.12f}")
    print(f"   {n}: " + "; ".join(out))

obs("The same configuration (k = 3, M_l = 0.1, M_u = 0.9, the paper's default) has different values in "
    "Supplementary Table 4 and in Fig. 4 / Fig. 7: the same draws, shifted by a constant.")
for s, n in METRICS:
    for c in ("NA", "AA"):
        d = supp4[(3, n, c)] - fig4[s + "_" + c]
        print(f"   {n} {c}: Supp. Table 4 mean {supp4[(3, n, c)].mean():.6g}, Fig. 4 mean {fig4[s + '_' + c].mean():.6g}; "
              f"difference per value: SD {d.std():.1e} around {d.mean():.3g}")

obs("Fig. 7 text (Ablation study): 'when the M l is set to 0.1 and the M u to 0.9, the BV model results in the "
    "highest collision rate, and the 95th percentile absolute jerk and environmental risk also reach their "
    "maximum values' and 'when the M l is 0.0 and the M u is 1.1, the reduction of average speed is at its "
    "largest'. Cells of the Source Data with the largest and smallest panel values:")
cells = sorted({(k[1], k[2]) for k in fig7})
for s, n in METRICS:
    if s == "AS":
        val = {c: fig7[(n, *c, "AA")].mean() for c in cells}
        lo = min(val, key=val.get)
        print(f"   {n} (mean AA): lowest at {lo} ({val[lo]:.3f}); cell (0.0, 1.1) {val[(0.0, 1.1)]:.3f}")
    else:
        val = {c: fig7[(n, *c, "NA")].mean() - fig7[(n, *c, "AA")].mean() for c in cells}
        hi = max(val, key=val.get)
        print(f"   {n} (mean NA - mean AA): highest at {hi} ({val[hi]:.4g}); cell (0.1, 0.9) {val[(0.1, 0.9)]:.4g}")

obs("Fig. 9a text (Autonomous vehicle field test): '5th percentile of TTC in the GA2AD environment is merely "
    "0.54 s', 'in the normal environment remains at a safer level of 3.41 s', '34.97% of the recorded TTC "
    "values are below 2 s in the GA2AD environment' and '(0.60%)' in the normal environment.")
ga = fig9[("Figure 9a", "GA2AD_TTC_s")]
ne = fig9[("Figure 9a", "Normal_Environment_TTC_s")]
print(f"   GA2AD column: n {len(ga)}, 5th percentile {np.percentile(ga, 5):.2f} s, below 2 s {100 * (ga < 2).mean():.2f}%, "
      f"negative values {(ga < 0).sum()} (smallest {ga.min():.3f} s)")
print(f"   normal-environment column: n {len(ne)}, 5th percentile {np.percentile(ne, 5):.2f} s, "
      f"below 2 s {100 * (ne < 2).mean():.2f}%, largest {ne.max():.5f} s")

obs("Fig. 9f and 9g: every column's mean is a round number; Fig. 9d: three of the eight are.")
for sheet in ("Figure 9d", "Figure 9f", "Figure 9g"):
    print(f"   {sheet}: " + ", ".join(f"{c} {v.mean():.10g}" for (s, c), v in fig9.items() if s == sheet))

obs("Values in compare.csv that differ from the recipe by more than 1e-14 (relative); all are the last row of a Fig. 4 column.")
far = []
for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
    p, g = float(r["published"]), float(r["generated"])
    if abs(p - g) > 1e-14 * abs(p):
        far.append((r["file"], r["sheet"], r["cell"], r["column_or_metric"], abs(p - g) / abs(p)))
for f_, sh, cell, col, rel in far:
    print(f"   {f_} {sh} {cell} ({col}): relative difference {rel:.1e}")
print(f"   {len(far)} values; all others agree to 1e-14 or better")

obs("Comparison with the published figures (figure_comparison.csv, from make_overlays.py).")
summ = {}
for r in csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")):
    k = (r["figure"], r["panel"])
    s = summ.setdefault(k, [0, 0, 0.0])
    s[0] += int(r["agree"])
    s[1] += 1
    s[2] = max(s[2], abs(float(r["diff"])) / float(r["tolerance"]))
for (fig_, panel), (a, n, worst) in summ.items():
    what = "statistics (mean, median, quartiles, whisker ends)" if fig_ == "Fig. 4" else "cells"
    print(f"   {fig_}{panel}: {a} of {n} {what} agree; largest |difference| = {worst:.2f} x tolerance")
