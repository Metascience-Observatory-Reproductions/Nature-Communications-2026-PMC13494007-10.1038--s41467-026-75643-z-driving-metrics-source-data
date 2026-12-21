"""Compare the Source Data with the published Fig. 4 (vector violin plots) and Fig. 7 (raster heat maps).

Reads sources/10.1038--s41467-026-75643-z.pdf (the article PDF from the PMC Open Access bucket),
figure_4_source_data.csv, figure_7_source_data.csv.gz and compare.csv / compare_figure_7.csv.gz.

Fig. 4: the mean bar, median, box (quartiles) and whisker ends of every violin are read from the PDF's
vector drawing; the y axis is calibrated from the panel's own tick marks and tick labels.
Fig. 7: the colour of every heat-map cell is read from the embedded image and converted to a value
with the panel's own colour bar, whose tick marks and labels are vector text in the PDF.

Writes figure_comparison.csv and, because the article is CC BY-NC-ND (no adapted material may be
shared), committed replots that contain no published pixels:
  overlays/figure_4_replot.png, overlays/figure_7_replot.png
and, for local checking only, overlays of the file's values on the published figures:
  sources/overlays_local/figure_4_overlay.png, sources/overlays_local/figure_7_overlay.png
"""
import csv
import gzip
import io
import re
from pathlib import Path

import fitz
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-75643-z.pdf"
OUT = HERE / "overlays"
LOCAL = HERE / "sources" / "overlays_local"
OUT.mkdir(exist_ok=True)
LOCAL.mkdir(parents=True, exist_ok=True)
doc = fitz.open(PDF)
rows_out = []

# --------------------------------------------------------------------------------------------- Fig. 4
FIG4_PAGE = 5                      # 0-based page index of Fig. 4
PANELS4 = [("a", "CR", "Collision rate"), ("b", "JK", "|Jerk|95th (m/s3)"),
           ("c", "AS", "Average speed (m/s)"), ("d", "ER", "Environmental risk")]
GROUPS = ["NN", "AN", "NA", "AA"]
TOL_PT = 0.5                       # agreement tolerance: half a point on the page, in axis units

data4 = {}
for r in csv.DictReader(open(HERE / "figure_4_source_data.csv", encoding="utf-8")):
    for k, v in r.items():
        if k not in ("sheet_row", "sample_id"):
            data4.setdefault(k, []).append(float(v))
data4 = {k: np.array(v) for k, v in data4.items()}
reproduced = set()
for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")):
    if r["file"] == "Figure 4.xlsx" and r["diff"] != "" and abs(float(r["diff"])) <= 1e-12 * abs(float(r["published"])):
        reproduced.add((r["column_or_metric"], r["cell"]))


def stats(v):
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    iqr = q3 - q1
    lo = v[v >= q1 - 1.5 * iqr].min()       # seaborn violin "box" whiskers: 1.5 x IQR, within the data
    hi = v[v <= q3 + 1.5 * iqr].max()
    return {"mean": v.mean(), "median": med, "q1": q1, "q3": q3, "whisker_low": lo, "whisker_high": hi}


page = doc[FIG4_PAGE]
draws = page.get_drawings()
spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
frames = sorted([g["rect"] for g in draws if g["type"] == "f" and g.get("fill") == (1.0, 1.0, 1.0)
                 and g["rect"].width > 150 and g["rect"].y1 < 415], key=lambda r: (round(r.y0), r.x0))


def line(g):
    it = g["items"][0]
    return it[1], it[2]


fig4_meas = {}
for (panel, metric, label), fr in zip(PANELS4, frames):
    # y ticks: short black horizontal lines left of the axis, paired with their labels
    ticks = []
    for g in draws:
        if g["type"] == "fs" and g.get("color") == (0.0, 0.0, 0.0) and len(g["items"]) == 1 and g["items"][0][0] == "l":
            p0, p1 = line(g)
            if abs(p0.y - p1.y) < 0.01 and abs(max(p0.x, p1.x) - fr.x0) < 0.1 and abs(p0.x - p1.x) > 3 and fr.y0 - 1 <= p0.y <= fr.y1 + 1:
                ticks.append(p0.y)
    cal = []
    for ty in ticks:
        near = [s for s in spans if fr.x0 - 14 < s["bbox"][2] < fr.x0 - 2 and s["bbox"][0] > fr.x0 - 30
                and re.fullmatch(r"[−\-\d.]+", s["text"].strip())
                and abs((s["bbox"][1] + s["bbox"][3]) / 2 - ty) < 4]
        txt = "".join(s["text"] for s in sorted(near, key=lambda s: s["bbox"][0])).replace("−", "-")
        if not txt:
            continue
        if panel == "a":                      # log axis, labels "10" with a superscript exponent
            m = re.fullmatch(r"10(-?\d+)", txt)
            if m:
                cal.append((ty, int(m.group(1))))
        else:
            cal.append((ty, float(txt)))
    cal = np.array(sorted(cal))
    slope, icept = np.polyfit(cal[:, 0], cal[:, 1], 1)
    resid = np.abs(np.polyval([slope, icept], cal[:, 0]) - cal[:, 1]).max()
    log = panel == "a"
    to_val = (lambda y: 10 ** (slope * y + icept)) if log else (lambda y: slope * y + icept)
    xs = sorted({round(line(g)[0].x, 2) for g in draws if g["type"] == "fs" and len(g["items"]) == 1
                 and g["items"][0][0] == "l" and abs(line(g)[0].x - line(g)[1].x) < 0.01
                 and abs(min(line(g)[0].y, line(g)[1].y) - fr.y1) < 0.1 and fr.x0 < line(g)[0].x < fr.x1})
    for grp, gx in zip(GROUPS, xs):
        m = {}
        for g in draws:
            if len(g["items"]) != 1 or g["items"][0][0] != "l":
                continue
            p0, p1 = line(g)
            if not (fr.y0 - 5 <= min(p0.y, p1.y) and max(p0.y, p1.y) <= fr.y1 + 5):
                continue                      # an element of the panel above or below
            col, w = g.get("color"), round(g.get("width") or 0, 2)
            if g["type"] == "s" and col and abs(col[0] - 0.28) < 0.01 and abs(p0.x - gx) < 0.1:
                key = "box" if w > 3 else "whisker"
                m[key] = (max(p0.y, p1.y), min(p0.y, p1.y))
            elif g["type"] == "fs" and g.get("fill") == (1.0, 1.0, 1.0) and abs((p0.x + p1.x) / 2 - gx) < 0.1:
                m["median"] = p0.y
            elif g["type"] == "s" and col == (0.0, 0.0, 0.0) and w == 1.52 and abs((p0.x + p1.x) / 2 - gx) < 0.1:
                m["mean"] = p0.y
        meas = {"mean": to_val(m["mean"]), "median": to_val(m["median"]), "q1": to_val(m["box"][0]),
                "q3": to_val(m["box"][1]), "whisker_low": to_val(m["whisker"][0]), "whisker_high": to_val(m["whisker"][1])}
        ys = {"mean": m["mean"], "median": m["median"], "q1": m["box"][0], "q3": m["box"][1],
              "whisker_low": m["whisker"][0], "whisker_high": m["whisker"][1]}
        st = stats(data4[metric + "_" + grp])
        fig4_meas[(panel, grp)] = (gx, ys, meas, st)
        for k in st:
            if log:
                tol = abs(meas[k]) * (10 ** (abs(slope) * TOL_PT) - 1)
            else:
                tol = abs(slope) * TOL_PT
            rows_out.append(["Fig. 4", panel, f"{metric}_{grp}", k, f"{st[k]:.6g}", f"{meas[k]:.6g}",
                             f"{st[k] - meas[k]:.2e}", f"{tol:.2e}", int(abs(st[k] - meas[k]) <= tol)])
    fig4_meas[(panel, "cal")] = (slope, icept, resid, log, fr, cal)

# --------------------------------------------------------------------------------------------- Fig. 7
FIG7_PAGE = 8
page7 = doc[FIG7_PAGE]
xref = page7.get_images()[0][0]
rect = page7.get_image_rects(xref)[0]
img = np.array(Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")).astype(float)
H, W = img.shape[:2]
sx, sy = W / rect.width, H / rect.height
to_px = lambda x, y: (int(round((x - rect.x0) * sx)), int(round((y - rect.y0) * sy)))
draws7 = page7.get_drawings()
spans7 = [s for b in page7.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"]]
ticks7 = []
for g in draws7:
    if len(g["items"]) == 1 and g["items"][0][0] == "l":
        p0, p1 = g["items"][0][1], g["items"][0][2]
        if abs(p0.x - p1.x) < 5 and abs(p0.y - p1.y) < 5 and (abs(p0.x - p1.x) > 3 or abs(p0.y - p1.y) > 3):
            ticks7.append((p0, p1))


def label_at(x0, x1, yc, dy=3.5):
    near = [s for s in spans7 if s["bbox"][0] >= x0 and s["bbox"][2] <= x1 and abs((s["bbox"][1] + s["bbox"][3]) / 2 - yc) < dy]
    t = "".join(s["text"] for s in sorted(near, key=lambda s: s["bbox"][0])).strip()
    return float(t) if re.fullmatch(r"-?\d+(\.\d+)?", t) else None


# colour bars: ticks just right of each bar (x 278.1 for the left column, 517.5 for the right)
PANELS7 = [("a", "Collision Rate", "top", 278.1, 1e5), ("b", "95th Percentile Absolute Jerk", "top", 517.52, 1.0),
           ("c", "Average Speed", "bottom", 278.1, 1.0), ("d", "Environmental Risk", "bottom", 517.52, 1.0)]
data7 = {}
with gzip.open(HERE / "figure_7_source_data.csv.gz", "rt", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        key = (r["metric"], round(float(r["M_l"]), 1), round(float(r["M_u"]), 1), r["condition"])
        data7.setdefault(key, []).append(float(r["value"]))
cells = sorted({(k[1], k[2]) for k in data7})
fig7 = {}
for panel, metric, row, cbx, unit in PANELS7:
    ymid = 160 if row == "top" else 400
    cb = [(p0.y, label_at(cbx + 4, cbx + 30, p0.y)) for p0, p1 in ticks7
          if abs(min(p0.x, p1.x) - cbx) < 0.2 and abs(p0.y - ymid) < 90]
    cb = np.array(sorted([c for c in cb if c[1] is not None]))
    cslope, cicept = np.polyfit(cb[:, 0], cb[:, 1], 1)
    cres = np.abs(np.polyval([cslope, cicept], cb[:, 0]) - cb[:, 1]).max()
    # the bar itself: the coloured strip in the image just left of the ticks
    px_tick, py_mid = to_px(cbx, ymid)
    rowpix = img[py_mid, px_tick - 60:px_tick]
    colored = np.where(np.abs(rowpix - 255).sum(1) > 30)[0]
    bx = px_tick - 60 + int(np.median(colored))
    colpix = img[:, bx]
    run = np.where(np.abs(colpix - 255).sum(1) > 30)[0]
    run = run[(run > py_mid - 400) & (run < py_mid + 400)]
    top, bot = run.min() + 2, run.max() - 2
    bar_rgb = colpix[top:bot + 1]
    bar_val = np.polyval([cslope, cicept], rect.y0 + (np.arange(top, bot + 1) + 0.5) / sy)
    # cell centres from the axis ticks of the panel
    xt = sorted({round(p0.x, 2) for p0, p1 in ticks7 if abs(p0.x - p1.x) < 0.01 and
                 ((row == "top" and 244 < p0.y < 248.5) or (row == "bottom" and 488 < p0.y < 495))
                 and ((cbx < 300 and p0.x < 270) or (cbx > 300 and p0.x > 330))})
    yt = sorted({round(p0.y, 2) for p0, p1 in ticks7 if abs(p0.y - p1.y) < 0.01 and
                 ((cbx < 300 and 88 < p0.x < 92) or (cbx > 300 and 327 < p0.x < 332))
                 and abs(p0.y - ymid) < 90})
    xlab = {x: label_at(x - 6, x + 6, (250 if row == "top" else 495) + 3.5, dy=6) for x in xt}
    x_of = {round(v, 1): x for x, v in xlab.items() if v is not None}
    ylab = {y: label_at(70, 90, y) if cbx < 300 else label_at(310, 330, y) for y in yt}
    y_of = {round(v, 1): y for y, v in ylab.items() if v is not None}
    if len(x_of) == 11 and 0.0 not in x_of:    # not expected; kept as a guard
        pass
    dx = np.median(np.diff(sorted(x_of.values())))
    dy = np.median(np.diff(sorted(y_of.values())))
    for (ml, mu) in cells:
        x = x_of[ml] if ml in x_of else min(x_of.values()) + (ml - min(x_of)) / 0.1 * dx
        y = y_of[mu] if mu in y_of else max(y_of.values()) + (min(y_of) - mu) / 0.1 * dy
        px, py = to_px(x, y)
        rgb = np.median(img[py - 4:py + 5, px - 4:px + 5].reshape(-1, 3), axis=0)
        j = np.argmin(((bar_rgb - rgb) ** 2).sum(1))
        read = bar_val[j]
        na = np.mean(data7[(metric, ml, mu, "NA")])
        aa = np.mean(data7[(metric, ml, mu, "AA")])
        filev = aa if panel == "c" else (na - aa) * unit
        tol = 0.02 * (cb[:, 1].max() - cb[:, 1].min())
        fig7[(panel, ml, mu)] = (filev, read, x, y)
        rows_out.append(["Fig. 7", panel, f"M_l={ml} M_u={mu}", "mean AA" if panel == "c" else "mean NA - mean AA",
                         f"{filev:.6g}", f"{read:.6g}", f"{filev - read:.2e}", f"{tol:.2e}", int(abs(filev - read) <= tol)])
    fig7[(panel, "cal")] = (cb, cres, bar_val.min(), bar_val.max(), dx, dy)

with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["figure", "panel", "group", "statistic", "file_value", "figure_value", "diff", "tolerance", "agree"])
    w.writerows(rows_out)

# summary per panel
summ = {}
for r in rows_out:
    k = (r[0], r[1])
    s = summ.setdefault(k, [0, 0])
    s[0] += r[8]
    s[1] += 1
for (fig, panel), (a, n) in summ.items():
    print(f"{fig}{panel}: {a} of {n} file statistics agree with the published panel")

# --------------------------------------------------------------------------------------------- replots
fig, axes = plt.subplots(2, 2, figsize=(11, 8.5))
for ax, (panel, metric, label) in zip(axes.flat, PANELS4):
    for i, grp in enumerate(GROUPS):
        gx, ys, meas, st = fig4_meas[(panel, grp)]
        v = data4[metric + "_" + grp]
        parts = ax.violinplot([v], positions=[i], widths=0.7, showextrema=False)
        for b in parts["bodies"]:
            b.set_facecolor("#f4b6b6")
            b.set_alpha(0.6)
        ax.plot([i, i], [st["whisker_low"], st["whisker_high"]], color="red", lw=1)
        ax.plot([i, i], [st["q1"], st["q3"]], color="red", lw=4)
        ax.plot([i - 0.18, i + 0.18], [st["mean"]] * 2, color="red", lw=2)
        ax.plot([i + 0.25] * 2, [meas["q1"], meas["q3"]], color="black", lw=1.2, marker="_", ms=10)
        ax.plot([i + 0.25], [meas["mean"]], marker="<", color="black", ms=6)
        ax.plot([i + 0.25], [meas["median"]], marker="o", mfc="white", mec="black", ms=4)
        ax.plot([i + 0.25] * 2, [meas["whisker_low"], meas["whisker_high"]], ls=":", color="black", lw=0.8)
    if panel == "a":
        ax.set_yscale("log")
    a = summ[("Fig. 4", panel)]
    ax.set_xticks(range(4), GROUPS)
    ax.set_ylabel(label)
    ax.set_title(f"Fig. 4{panel}: {a[0]} of {a[1]} file statistics agree (±{TOL_PT} pt)", fontsize=9)
axes[0, 0].plot([], [], color="red", lw=4, label="Source Data: violin, quartiles, whiskers, mean bar")
axes[0, 0].plot([], [], color="black", marker="<", ls="", label="published mean bar (measured from the PDF)")
axes[0, 0].plot([], [], color="black", marker="_", ms=10, label="published box ends (quartiles)")
axes[0, 0].legend(fontsize=7, loc="center right")
fig.suptitle("Fig. 4 replotted from the Source Data (red; all 8,000 values reproduced by RandomState(42)),\n"
             "with the positions of the published marks measured from the article PDF (black)", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "figure_4_replot.png", dpi=110)
plt.close(fig)

fig, axes = plt.subplots(4, 2, figsize=(9, 15))
for r, (panel, metric, row, cbx, unit) in enumerate(PANELS7):
    cb, cres, vmin, vmax, dx, dy = fig7[(panel, "cal")]
    for c, idx in enumerate((0, 1)):
        M = np.full((11, 11), np.nan)
        for (ml, mu) in cells:
            M[int(round(mu * 10)) - 1, int(round(ml * 10))] = fig7[(panel, ml, mu)][idx]
        ax = axes[r, c]
        im = ax.imshow(M, origin="lower", cmap="viridis", vmin=vmin, vmax=vmax, extent=(-0.05, 1.05, 0.05, 1.15))
        ax.set_xlabel("M_l")
        ax.set_ylabel("M_u")
        a = summ[("Fig. 7", panel)]
        what = "Source Data (cell means)" if c == 0 else "read from the published colours"
        ax.set_title(f"Fig. 7{panel} {what}" + (f"\n{a[0]} of {a[1]} cells agree (±2% of the colour-bar span)" if c == 1 else "\n"), fontsize=8)
        plt.colorbar(im, ax=ax, fraction=0.046)
fig.suptitle("Fig. 7 replotted from the Source Data (left) and from the colours of the published heat maps (right);\n"
             "colour scale limits = the published colour bars", fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "figure_7_replot.png", dpi=90)
plt.close(fig)

# --------------------------------------------------------------------------------------------- local overlays
ZOOM = 6
clip = fitz.Rect(55, 45, 560, 415)
pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
base = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
fig, axes = plt.subplots(1, 2, figsize=(22, 8.5))
for ax in axes:
    ax.imshow(base)
    ax.axis("off")
for (panel, metric, label) in PANELS4:
    slope, icept, resid, log, fr, cal = fig4_meas[(panel, "cal")]
    to_y = (lambda v: (np.log10(v) - icept) / slope) if log else (lambda v: (v - icept) / slope)
    for grp in GROUPS:
        gx, ys, meas, st = fig4_meas[(panel, grp)]
        X = (gx - clip.x0) * ZOOM
        Y = lambda v: (to_y(v) - clip.y0) * ZOOM
        axes[1].plot([X - 40, X + 40], [Y(st["mean"])] * 2, color="red", lw=1.5)
        axes[1].plot([X + 30] * 2, [Y(st["q1"]), Y(st["q3"])], color="red", lw=3)
        axes[1].plot([X + 30] * 2, [Y(st["whisker_low"]), Y(st["whisker_high"])], color="red", lw=0.8)
axes[0].set_title("Fig. 4 as published")
axes[1].set_title("with the Source Data mean (red bar), quartiles and whiskers (red, right of each violin)")
fig.tight_layout()
fig.savefig(LOCAL / "figure_4_overlay.png", dpi=70)
plt.close(fig)

clip7 = fitz.Rect(55, 45, 560, 500)
pix = page7.get_pixmap(matrix=fitz.Matrix(4, 4), clip=clip7)
base7 = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
fig, axes = plt.subplots(1, 2, figsize=(22, 10))
for ax in axes:
    ax.imshow(base7)
    ax.axis("off")
cmap = plt.get_cmap("viridis")
for panel, metric, row, cbx, unit in PANELS7:
    cb, cres, vmin, vmax, dx, dy = fig7[(panel, "cal")]
    for (ml, mu) in cells:
        filev, read, x, y = fig7[(panel, ml, mu)]
        X, Y = (x - clip7.x0) * 4, (y - clip7.y0) * 4
        axes[1].add_patch(plt.Rectangle((X - 12, Y - 12), 24, 24, color=cmap((filev - vmin) / (vmax - vmin)), ec="red", lw=0.8))
axes[0].set_title("Fig. 7 as published")
axes[1].set_title("with a square in each cell coloured by the Source Data cell value (same colour scale)")
fig.tight_layout()
fig.savefig(LOCAL / "figure_7_overlay.png", dpi=70)
plt.close(fig)
for (panel, *_ ) in PANELS4:
    slope, icept, resid, log, fr, cal = fig4_meas[(panel, "cal")]
    print(f"Fig. 4{panel}: y axis from {len(cal)} ticks, largest tick residual {resid:.1e}")
for (panel, *_ ) in PANELS7:
    cb, cres, vmin, vmax, dx, dy = fig7[(panel, "cal")]
    print(f"Fig. 7{panel}: colour bar from {len(cb)} ticks (residual {cres:.1e}), spans {vmin:.4g} to {vmax:.4g}")
