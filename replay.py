"""Replay the seed-42 program in generate.py and compare every generated value with the published
Source Data (Supplementary Table 4, Fig. 4, Fig. 7 and Fig. 9 of Xu et al. 2026).

A published value counts as reproduced when it agrees with the generated value to 12 significant
digits (|published - generated| <= 1e-12 x |published|); the workbooks store 17 digits.
Writes compare.csv (Supplementary Table 4, Fig. 4 and Fig. 9) and compare_figure_7.csv.gz (Fig. 7), and
exits non-zero if any value is not reproduced.
"""
import csv
import gzip
import io
import os
import runpy
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REL_TOL = 1e-12

# run generate.py in a scratch folder (it writes its own CSVs there) and keep its arrays
cwd = os.getcwd()
with tempfile.TemporaryDirectory() as tmp:
    os.chdir(tmp)
    ns = runpy.run_path(str(HERE / "generate.py"))
    os.chdir(cwd)
fig4, fig7, supp4, fig9 = ns["fig4"], ns["fig7"], ns["supp4"], ns["fig9"]

COLS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
stats = {}   # table -> [reproduced, total, identical, max relative difference]


def compare(table, published, generated):
    d = published - generated
    rel = abs(d) / abs(published)
    s = stats.setdefault(table, [0, 0, 0, 0.0])
    s[0] += rel <= REL_TOL
    s[1] += 1
    s[2] += d == 0
    s[3] = max(s[3], rel)
    return repr(generated), ("0" if d == 0 else f"{d:.2e}")


out = []
# Supplementary Table 4 (sheet supptab4, value column F)
count = {}
for r in csv.DictReader(open(HERE / "supplementary_table_4.csv", encoding="utf-8")):
    key = (int(r["k"]), r["metric"], r["condition"])
    i = count.get(key, 0)
    count[key] = i + 1
    g, d = compare("Supplementary Table 4", float(r["value"]), float(supp4[key][i]))
    out.append(["supplementary table4.xlsx", "supptab4", "F" + r["sheet_row"], r["metric"], r["k"], r["M_l"],
                r["M_u"], r["condition"], r["value"], g, d])
# Fig. 4 (sheet Figure 4, columns B to Q)
rows = list(csv.DictReader(open(HERE / "figure_4_source_data.csv", encoding="utf-8")))
header = list(rows[0].keys())[1:]   # columns of the sheet, sample_id first
for r in rows:
    i = int(r["sample_id"]) - 1
    for j, col in enumerate(header[1:], start=1):
        g, d = compare("Fig. 4", float(r[col]), float(fig4[col][i]))
        out.append(["Figure 4.xlsx", "Figure 4", COLS[j] + r["sheet_row"], col, "", "", "", "", r[col], g, d])
# Fig. 9 (sheets 9a, 9d, 9e, 9f, 9g; every transcribed column)
for r in csv.DictReader(open(HERE / "figure_9_source_data.csv", encoding="utf-8")):
    key = (r["sheet"], r["column"])
    i = int(r["cell"][1:]) - 2
    g, d = compare("Fig. 9", float(r["value"]), float(fig9[key][i]))
    out.append(["Figure 9.xlsx", r["sheet"], r["cell"], r["column"], "", "", "", "", r["value"], g, d])
HEAD = ["file", "sheet", "cell", "column_or_metric", "k", "M_l", "M_u", "condition", "published", "generated", "diff"]
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(HEAD)
    w.writerows(out)

# Fig. 7 (sheets Figure 7a to 7d, value column F)
out = []
count = {}
with gzip.open(HERE / "figure_7_source_data.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        key = (r["metric"], round(float(r["M_l"]), 1), round(float(r["M_u"]), 1), r["condition"])
        i = count.get(key, 0)
        count[key] = i + 1
        g, d = compare("Fig. 7", float(r["value"]), float(fig7[key][i]))
        out.append(["Figure 7.xlsx", r["sheet"], "F" + r["sheet_row"], r["metric"], "", r["M_l"], r["M_u"],
                    r["condition"], r["value"], g, d])
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(HEAD)
w.writerows(out)
with open(HERE / "compare_figure_7.csv.gz", "wb") as raw:
    with gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as gz:   # byte-identical on every run
        gz.write(buf.getvalue().encode("utf-8"))

ok = n = 0
for table, (k_ok, k_n, k_same, k_max) in stats.items():
    print(f"{table}: {k_ok} of {k_n} values reproduced to 12 significant digits "
          f"({k_same} bit-identical; largest relative difference {k_max:.1e})")
    ok += k_ok
    n += k_n
print(f"\n{ok} of {n} published values reproduced by NumPy RandomState (seeds 42, 0, 409, 109, 110, 111; to 12 significant digits).")
sys.exit(0 if ok == n else 1)
