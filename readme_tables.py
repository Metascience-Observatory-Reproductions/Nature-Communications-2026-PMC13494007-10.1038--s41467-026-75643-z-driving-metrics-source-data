# Prints the tables in README.md from compare.csv, compare_figure_7.csv.gz and figure_comparison.csv
# (run replay.py and make_overlays.py first).
import csv
import gzip
from collections import defaultdict

rows = list(csv.DictReader(open("compare.csv", encoding="utf-8")))
rows7 = list(csv.DictReader(gzip.open("compare_figure_7.csv.gz", "rt", encoding="utf-8")))


def rel(r):
    p, g = float(r["published"]), float(r["generated"])
    return abs(p - g) / abs(p) if p else abs(g)


# 1. Published vs generated: the first three rows of a few blocks, as an HTML table
print("<table>")
print("<tr><th>File, sheet, cell</th><th>Column or metric</th><th>Published</th><th>Generated</th><th>Relative difference</th></tr>")
picks = [("Figure 4.xlsx", "CR_NN"), ("Figure 4.xlsx", "AS_AA"), ("supplementary table4.xlsx", "Average Speed"),
         ("Figure 9.xlsx", "GA2AD_TTC_s"), ("Figure 9.xlsx", "Normal_Environment_TTC_s")]
for f, col in picks:
    for r in [r for r in rows if r["file"] == f and r["column_or_metric"] == col][:2]:
        print(f"<tr><td>{f}, {r['sheet']}, {r['cell']}</td><td>{col}</td><td>{r['published']}</td>"
              f"<td>{float(r['generated'])!r}</td><td>{rel(r):.1e}</td></tr>")
for r in [r for r in rows7 if float(r["M_l"]) == 0.0 and float(r["M_u"]) == 1.0][:2]:
    print(f"<tr><td>Figure 7.xlsx, {r['sheet']}, {r['cell']}</td><td>{r['column_or_metric']} (0.0, 1.0) {r['condition']}</td>"
          f"<td>{r['published']}</td><td>{float(r['generated'])!r}</td><td>{rel(r):.1e}</td></tr>")
print("</table>\n")

# 2. Blocks by seed
SEED = {"Figure 9a": "0", "Figure 9d": "409", "Figure 9e": "109", "Figure 9f": "110", "Figure 9g": "111"}
blocks = defaultdict(lambda: [set(), 0, 0.0])
for r in rows + rows7:
    seed = SEED.get(r["sheet"], "42")
    key = (seed, r["file"], r["sheet"])
    blocks[key][0].add((r["column_or_metric"], r["k"], r["M_l"], r["M_u"], r["condition"]))
    blocks[key][1] += 1
    blocks[key][2] = max(blocks[key][2], rel(r))
# draws each seed's program makes, in order (generate.py); every draw is used by some block
DRAWS = {"42": "16 × (1 uniform, 500 normal): calls 0-8,015, all used",
         "0": "1,001 normal, then 1,001 exponential: all used",
         "409": "8 × 500 normal: all used",
         "109": "5 × 500 log-normal: all used",
         "110": "5 × 500 normal: all used",
         "111": "5 × 500 normal: all used"}
WHERE = {("Figure 4.xlsx", "Figure 4"): "columns B:Q, rows 2-501",
         ("supplementary table4.xlsx", "supptab4"): "column F, rows 2-16001",
         ("Figure 9.xlsx", "Figure 9a"): "columns B:C, rows 2-1002"}
print("| Seed | Generator | File, sheet | Blocks | Cells | Draws used | Where | Largest relative difference |")
print("|---|---|---|---|---|---|---|---|")
order = {"42": 0, "0": 1, "409": 2, "109": 3, "110": 4, "111": 5}
tb = tn = 0
for (seed, f, sheet), (b, n, mx) in sorted(blocks.items(), key=lambda kv: (order[kv[0][0]], kv[0][1], kv[0][2])):
    where = WHERE.get((f, sheet), "column F, rows 2-66001" if sheet.startswith("Figure 7") else "columns A:H, rows 2-501"
                      if sheet == "Figure 9d" else "columns A:E, rows 2-501")
    print(f"| {seed} | NumPy RandomState | {f}, {sheet} | {len(b)} | {n:,} | {DRAWS[seed]} | {where} | {mx:.1e} |")
    tb += len(b)
    tn += n
print(f"| **Total** | | | {tb} | {tn:,} | | | |")
print()

# 3. Figure comparison summary
fc = list(csv.DictReader(open("figure_comparison.csv", encoding="utf-8")))
print("| Figure panel | Compared | Agree | Largest difference / tolerance |")
print("|---|---|---|---|")
for key in sorted({(r["figure"], r["panel"]) for r in fc}):
    sel = [r for r in fc if (r["figure"], r["panel"]) == key]
    worst = max(abs(float(r["diff"])) / float(r["tolerance"]) for r in sel)
    what = "statistics" if key[0] == "Fig. 4" else "cells"
    print(f"| {key[0]}{key[1]} | {len(sel)} {what} | {sum(r['agree'] == '1' for r in sel)} | {worst:.2f} |")
