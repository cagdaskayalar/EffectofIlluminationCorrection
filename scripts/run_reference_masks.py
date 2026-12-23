"""
Generate the reference masks used only for parameter selection.

For the ROI of each aligned balanced-light image, a 2-D quadratic surface is
fitted to the brightest 75 % of pixels (paper), the ROI is divided by it, Otsu
thresholding is applied, and specks of 4 px or fewer are removed.

Outputs (under data/, or under --out DIR):
  masks/*.png (0 = ink, 255 = paper), masks/qc/, mask_stats.csv

Usage: py scripts/run_reference_masks.py [--out DIR]
"""

import argparse
import os
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=ROOT / "data")
OUT_DIR = parser.parse_args().out

ALIGNED_DIR = str(ROOT / "data" / "aligned")
MASK_DIR = str(OUT_DIR / "masks")
QC_DIR = os.path.join(MASK_DIR, "qc")
os.makedirs(QC_DIR, exist_ok=True)

rois = pd.read_csv(ROOT / "data" / "roi_boxes.csv")


def fit_poly2_bg(roi_gray):
    """Fit a smooth 2D quadratic surface to bright paper pixels (independent of Gaussian/local mean)."""
    h, w = roi_gray.shape
    # Downsample grid for fast, exact least-squares fit
    step = 4
    ys, xs = np.mgrid[0:h:step, 0:w:step]
    vals = roi_gray[0:h:step, 0:w:step].astype(np.float64)
    # Keep top 75% brightest pixels (paper pixels, excluding dark ink)
    thresh = np.percentile(vals, 25)
    m = vals >= thresh
    x = (xs[m] / float(w)) * 2.0 - 1.0
    y = (ys[m] / float(h)) * 2.0 - 1.0
    z = vals[m]
    A = np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])
    coef, _, _, _ = np.linalg.lstsq(A, z, rcond=None)

    # Evaluate full-res smooth surface
    yy, xx = np.mgrid[0:h, 0:w]
    xn = (xx / float(w)) * 2.0 - 1.0
    yn = (yy / float(h)) * 2.0 - 1.0
    bg = (
        coef[0]
        + coef[1] * xn
        + coef[2] * yn
        + coef[3] * xn * xn
        + coef[4] * xn * yn
        + coef[5] * yn * yn
    )
    return np.clip(bg, 1.0, 255.0)


def make_clean_mask(roi_gray):
    """Produce pure binary mask (0=ink/text, 255=white paper) with tiny dust specks removed."""
    bg = fit_poly2_bg(roi_gray)
    # Ratio image: paper ~ 1.0, ink ~ 0.3..0.6
    ratio = np.clip((roi_gray.astype(np.float64) / bg) * 220.0, 0, 255).astype(np.uint8)
    # Otsu on clean quadratic-flattened balanced ROI
    t_val, fg = cv2.threshold(ratio, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Remove only isolated 1-4 px paper/sensor dust (real 9pt periods are >= 20 px)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    clean_fg = np.zeros_like(fg)
    removed_specks = 0
    min_kept = 999999
    for lbl in range(1, num_labels):
        area = int(stats[lbl, cv2.CC_STAT_AREA])
        if area > 4:
            clean_fg[labels == lbl] = 255
            if area < min_kept:
                min_kept = area
        else:
            removed_specks += 1

    # Standard visual format: 0 = black text, 255 = white paper
    mask_bw = 255 - clean_fg
    return mask_bw, float(t_val), removed_specks, min_kept


stats_rows = []
sheet_tiles = []

for _, r in rois.iterrows():
    pid = r["page_id"]
    p_low = pid.lower()
    x1, y1, x2, y2 = int(r["x1"]), int(r["y1"]), int(r["x2"]), int(r["y2"])

    im_d = cv2.imread(os.path.join(ALIGNED_DIR, f"{p_low}_dengeli.jpg"), cv2.IMREAD_GRAYSCALE)
    roi_d = im_d[y1:y2, x1:x2]

    mask_bw, t_val, n_rem, min_area = make_clean_mask(roi_d)
    mask_path = os.path.join(MASK_DIR, f"{p_low}_mask.png")
    cv2.imwrite(mask_path, mask_bw)

    fg_ratio = float((mask_bw == 0).mean())
    fg_pixels = int((mask_bw == 0).sum())
    total_pixels = int(mask_bw.size)
    stats_rows.append({
        "page_id": pid,
        "roi_width": x2 - x1,
        "roi_height": y2 - y1,
        "total_pixels": total_pixels,
        "text_pixels": fg_pixels,
        "text_ratio_pct": round(fg_ratio * 100.0, 2),
        "poly_otsu_t": round(t_val, 1),
        "removed_dust_specks": n_rem,
        "min_kept_comp_px": min_area,
    })
    print(f"{pid}: ROI={x2-x1}x{y2-y1} | text={fg_ratio*100:5.2f}% ({fg_pixels:6d} px) | T={t_val:5.1f} | dust_rm={n_rem:3d} | min_comp={min_area}px")

    # Build individual 3-panel QC image (Original ROI | Binary Mask | Red-tinted Mask Overlay)
    orig_bgr = cv2.cvtColor(roi_d, cv2.COLOR_GRAY2BGR)
    mask_bgr = cv2.cvtColor(mask_bw, cv2.COLOR_GRAY2BGR)
    overlay = orig_bgr.copy()
    # Highlight detected text pixels in crisp translucent red so user can spot any missed/extra pixels
    ink = mask_bw == 0
    overlay[ink, 2] = 235
    overlay[ink, 1] = (overlay[ink, 1].astype(np.float32) * 0.35).astype(np.uint8)
    overlay[ink, 0] = (overlay[ink, 0].astype(np.float32) * 0.35).astype(np.uint8)

    sep = np.full((6, roi_d.shape[1], 3), (40, 120, 220), dtype=np.uint8)
    qc_full = np.vstack([orig_bgr, sep, mask_bgr, sep, overlay])
    cv2.imwrite(os.path.join(QC_DIR, f"{p_low}_qc.png"), qc_full)

    # Zoomed 650x220 center crop of overlay for 10-page contact sheet inspection
    cy, cx = overlay.shape[0] // 2, overlay.shape[1] // 2
    z_ov = overlay[max(0, cy - 110):min(overlay.shape[0], cy + 110), max(0, cx - 325):min(overlay.shape[1], cx + 325)]
    z_mk = mask_bgr[max(0, cy - 110):min(mask_bgr.shape[0], cy + 110), max(0, cx - 325):min(mask_bgr.shape[1], cx + 325)]
    z_pair = np.hstack([cv2.resize(z_mk, (520, 180)), cv2.resize(z_ov, (520, 180))])
    cv2.putText(z_pair, f"{pid} Mask ({fg_ratio*100:.1f}%) | Overlay", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (20, 20, 200), 2)
    sheet_tiles.append(z_pair)

pd.DataFrame(stats_rows).to_csv(OUT_DIR / "mask_stats.csv", index=False)

# Save two 5-row zoomed QC contact sheets (S01-S05 and S06-S10)
cv2.imwrite(os.path.join(QC_DIR, "_qc_sheet_S01_S05.jpg"), np.vstack(sheet_tiles[:5]), [cv2.IMWRITE_JPEG_QUALITY, 92])
cv2.imwrite(os.path.join(QC_DIR, "_qc_sheet_S06_S10.jpg"), np.vstack(sheet_tiles[5:]), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("DONE! Saved 10 masks, mask_stats.csv, and QC inspection sheets.")
