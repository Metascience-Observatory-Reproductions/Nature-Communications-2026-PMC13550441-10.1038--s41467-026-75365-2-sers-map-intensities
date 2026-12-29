"""Compare the Fig. 6f SERS-map insets of the article PDF with the source-data columns.

The two insets of Fig. 6f (a-Rh-Se-L, top; AuNPs, bottom) are vector contour maps with a
colour bar from 0 to 1250. For each of the 30 measurement positions in the source data
(X 0-50 um in steps of 10, Y 0-20 um in steps of 5) this script reads the fill colour of the
published map at that position and converts it to an intensity with the panel's own colour bar.
Axis and colour-bar calibration come only from the tick marks drawn in the PDF.

Reads  sources/10.1038--s41467-026-75365-2.pdf, sers_map_source_data.csv, compare.csv
Writes figure_points.csv      (intensity read from the published map at each position)
       figure_comparison.csv  (per map and source-data column: positions within tolerance)
       overlays/figure_6f_replot.png  (source-data values only; no published pixels)
       sources/overlays_local/figure_6f_overlay.png  (published insets beside the replot; kept
                                local because the article is CC BY-NC-ND)
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-75365-2.pdf"
PAGE = 8                     # 0-based: printed page 9, Fig. 6
TOL = 65.0                   # intensity units: one colour-bar pixel (~60) plus rounding
SC = 8                       # render scale for colour sampling

# Each inset: a search window on the page for its tick marks; the tick values are those
# printed beside them (x: "15 30 45"; y: "5", "15" with unlabelled ticks at 10 and 20;
# colour bar: "0" and "1250" with unlabelled ticks every 250).
INSETS = {
    "a-Rh-Se-L": dict(window=(425, 228, 515, 290), columns=("PTFE Intensity - Rh₁Se₃",
                                                          "PTFE Intensity - Rh₁Se₃ (duplicate)")),
    "AuNPs": dict(window=(425, 296, 515, 350), columns=("PTFE Intensity 1 - AuNPs",
                                                       "PTFE Intensity 2 - AuNPs")),
}


def strokes(page, window):
    x0, y0, x1, y1 = window
    out = []
    for d in page.get_drawings():
        r = d["rect"]
        if d["type"] == "s" and r.x0 >= x0 and r.x1 <= x1 and r.y0 >= y0 and r.y1 <= y1:
            out.append(r)
    return out


def calibrate(page, window):
    s = strokes(page, window)
    xt = sorted(r.x0 for r in s if r.width < 0.01 and 0.5 < r.height < 1.0)            # x ticks
    frame = [r for r in s if r.height < 0.01 and r.width > 30]                         # map top/bottom
    yt = sorted({round(r.y0, 2) for r in s if r.height < 0.01 and 0.5 < r.width < 1.0
                 and r.x0 > 450})                                                       # map y ticks
    bt = sorted({round(r.y0, 2) for r in s if r.height < 0.01 and 0.5 < r.width < 1.0
                 and r.x0 < 450})                                                       # colour-bar ticks
    bar_x = [r.x0 for r in s if r.width < 0.01 and r.height > 15 and r.x0 < 450][0]
    assert len(xt) == 3 and len(yt) == 4 and len(bt) == 6, (xt, yt, bt)
    ax = np.polyfit([15, 30, 45], xt, 1)                    # x (um) -> page x
    ay = np.polyfit([20, 15, 10, 5], yt, 1)                 # y (um) -> page y (ticks top to bottom)
    ab = np.polyfit([1250, 1000, 750, 500, 250, 0], bt, 1)  # intensity -> page y on the colour bar
    box = (min(r.x0 for r in frame), min(r.y0 for r in frame),
           max(r.x1 for r in frame), max(r.y0 for r in frame))
    return ax, ay, ab, bar_x, box


def main():
    doc = fitz.open(PDF)
    page = doc[PAGE]
    cal = {k: calibrate(page, v["window"]) for k, v in INSETS.items()}
    # crop for the local overlay, before the text is removed
    crop = fitz.Rect(405, 225, 520, 356)
    pub_img = page.get_pixmap(matrix=fitz.Matrix(6, 6), clip=crop)
    pub = np.frombuffer(pub_img.samples, np.uint8).reshape(pub_img.h, pub_img.w, pub_img.n)[:, :, :3]

    # remove the text printed over the maps ("RSD 8.7%"), keep the filled contours
    for k, (ax, ay, ab, bar_x, box) in cal.items():
        for b in page.get_text("dict", clip=fitz.Rect(*box))["blocks"]:
            for ln in b.get("lines", []):
                for sp in ln["spans"]:
                    page.add_redact_annot(fitz.Rect(sp["bbox"]), fill=False)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)

    rows = list(csv.DictReader(open(HERE / "sers_map_source_data.csv", encoding="utf-8")))
    X = np.array([float(r["X Position (µm) [BQ]"]) for r in rows])
    Y = np.array([float(r["Y Position (µm) [BR]"]) for r in rows])
    assert all(float(r["X Position (µm) [BL]"]) == x for r, x in zip(rows, X))
    assert all(float(r["Y Position (µm) [BM]"]) == y for r, y in zip(rows, Y))
    reproduced = {(c["cell"]) for c in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))
                  if float(c["generated_as_stored"]) == float(c["published"])}

    points, comp, est_all, bars = [], [], {}, {}
    for name, (ax, ay, ab, bar_x, box) in cal.items():
        # colour bar: sample its centre line from 1250 down to 0
        y_hi, y_lo = np.polyval(ab, 1250), np.polyval(ab, 0)
        bx = bar_x + 2.6
        pm = page.get_pixmap(matrix=fitz.Matrix(SC, SC), clip=fitz.Rect(bx - 0.2, y_hi, bx + 0.2, y_lo))
        bar = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[:, pm.w // 2, :3].astype(float)
        bar_vals = np.linspace(1250, 0, pm.h)
        bars[name] = (bar[::-1] / 255.0)
        x0, y0, x1, y1 = box
        pm = page.get_pixmap(matrix=fitz.Matrix(SC, SC), clip=fitz.Rect(x0, y0, x1, y1))
        img = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, pm.n)[:, :, :3].astype(float)
        est = []
        for x, y in zip(X, Y):
            px = min(max(np.polyval(ax, x), x0 + 0.4), x1 - 0.4)
            py = min(max(np.polyval(ay, y), y0 + 0.4), y1 - 0.4)
            c = img[int((py - y0) * SC), int((px - x0) * SC)]
            est.append(bar_vals[np.argmin(((bar - c) ** 2).sum(1))])
        est = np.array(est)
        est_all[name] = est
        for i, r in enumerate(rows):
            points.append({"map": name, "sheet_row": r["sheet_row"], "X Position (µm)": int(X[i]),
                           "Y Position (µm)": int(Y[i]), "intensity_read_from_map": round(float(est[i]), 1)})
        for col in INSETS[name]["columns"]:
            v = np.array([float(r[col]) for r in rows])
            diff = est - v
            letter = {"PTFE Intensity - Rh₁Se₃": "BN", "PTFE Intensity - Rh₁Se₃ (duplicate)": "BO",
                      "PTFE Intensity 1 - AuNPs": "BS", "PTFE Intensity 2 - AuNPs": "BT"}[col]
            n_rep = sum(f"{letter}{r['sheet_row']}" in reproduced for r in rows)
            comp.append({"map": f"Fig. 6f inset, {name}", "source_data_column": f"{col} ({letter})",
                         "positions": 30, "cells_reproduced_by_generator": n_rep,
                         "within_tolerance": int(np.sum(np.abs(diff) <= TOL)),
                         "tolerance": TOL, "mean_abs_difference": round(float(np.mean(np.abs(diff))), 1),
                         "largest_abs_difference": round(float(np.max(np.abs(diff))), 1),
                         "pearson_r": round(float(np.corrcoef(est, v)[0, 1]), 3)})

    with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(points[0]))
        w.writeheader()
        w.writerows(points)
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(comp[0]))
        w.writeheader()
        w.writerows(comp)
    for c in comp:
        print(f'{c["map"]:26s} vs {c["source_data_column"]:42s}: {c["within_tolerance"]:2d} of 30 within '
              f'+/-{TOL:.0f}; mean |diff| {c["mean_abs_difference"]:6.1f}; r = {c["pearson_r"]}')

    # ---- replot (committed): file values on the 50 x 20 um grid, the panel's colour scale ----
    def grid(v):
        g = np.full((5, 6), np.nan)
        for x, y, val in zip(X, Y, v):
            g[int(y // 5), int(x // 10)] = val
        return g

    cmaps = {k: LinearSegmentedColormap.from_list(k, bars[k]) for k in bars}
    col = {r_: np.array([float(r[r_]) for r in rows]) for r_ in
           ("PTFE Intensity - Rh₁Se₃", "PTFE Intensity 1 - AuNPs", "PTFE Intensity 2 - AuNPs")}
    panels = [("a-Rh-Se-L", "PTFE Intensity - Rh₁Se₃", "BN"),
              ("AuNPs", "PTFE Intensity 1 - AuNPs", "BS"),
              ("AuNPs", "PTFE Intensity 2 - AuNPs", "BT")]
    fig = plt.figure(figsize=(13, 8.6))
    for k, (mp, cname, letter) in enumerate(panels):
        axh = fig.add_subplot(2, 3, k + 1)
        im = axh.imshow(grid(col[cname]), origin="lower", extent=(-5, 55, -2.5, 22.5),
                        cmap=cmaps[mp], vmin=0, vmax=1250, interpolation="bicubic", aspect="auto")
        axh.set_xticks([15, 30, 45])
        axh.set_yticks([5, 15])
        axh.set_xlabel("X (µm)")
        axh.set_ylabel("Y (µm)")
        v = col[cname]
        tag = "\ngenerator draws 0-29" if letter == "BS" else "\ngenerator draws 60-89" if letter == "BT" else ""
        axh.set_title(f"{mp} map, column {letter}{tag}\n"
                      f"RSD {100 * v.std(ddof=1) / v.mean():.1f}% (n-1), {100 * v.std() / v.mean():.1f}% (n)",
                      fontsize=9)
        axh.set_xlim(0, 50)
        axh.set_ylim(0, 20)
        fig.colorbar(im, ax=axh, fraction=0.03)
    mp_for = {"BN": "a-Rh-Se-L", "BS": "AuNPs", "BT": "AuNPs"}
    for k, (mp, cname, letter) in enumerate(panels):
        axs = fig.add_subplot(2, 3, k + 4)
        v = col[cname]
        e = est_all[mp_for[letter]]
        good = np.abs(e - v) <= TOL
        colour = "red" if letter in ("BS", "BT") else "tab:blue"
        axs.plot([0, 1300], [0, 1300], color="0.6", lw=0.8)
        axs.fill_between([0, 1300], [-TOL, 1300 - TOL], [TOL, 1300 + TOL], color="0.9")
        axs.scatter(v, e, s=18, color=colour, edgecolor="k", lw=0.3)
        axs.set_xlim(250, 1300)
        axs.set_ylim(250, 1300)
        axs.set_xlabel(f"source data, column {letter}")
        axs.set_ylabel(f"read from published {mp} map")
        axs.set_title(f"{int(good.sum())} of 30 positions within ±{TOL:.0f}", fontsize=9)
    fig.suptitle("Fig. 6f insets: source-data columns replotted (top) and compared with the intensity read "
                 "from the published maps at the same 30 positions (bottom)\nred: cells reproduced by "
                 "np.random.seed(42) normal draws; blue: other source-data values; grey band: ±65 tolerance",
                 fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_6f_replot.png", dpi=110)
    plt.close(fig)

    # ---- local overlay (not committed): published insets beside the replot of BN and BS ----
    fig, axs = plt.subplots(1, 3, figsize=(13, 5), gridspec_kw={"width_ratios": [1.1, 1, 1]})
    axs[0].imshow(pub)
    axs[0].axis("off")
    axs[0].set_title("Fig. 6f insets as published (article PDF p. 9)", fontsize=9)
    for a, (mp, cname, letter) in zip(axs[1:], panels[:2]):
        im = a.imshow(grid(col[cname]), origin="lower", extent=(-5, 55, -2.5, 22.5), cmap=cmaps[mp],
                      vmin=0, vmax=1250, interpolation="bicubic", aspect="auto")
        a.set_xlim(0, 50)
        a.set_ylim(0, 20)
        a.set_box_aspect(1)
        a.set_title(f"replotted from column {letter}", fontsize=9)
        a.set_xticks([15, 30, 45])
        a.set_yticks([5, 15])
    local = HERE / "sources" / "overlays_local"
    local.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(local / "figure_6f_overlay.png", dpi=110)
    plt.close(fig)


if __name__ == "__main__":
    main()
