"""
Align the shadowed photographs to the balanced-light frame of the same page and
pick the inspection ROI used for parameter selection.

Pipeline: SIFT + RANSAC homography -> ECC refinement -> single cubic warp, then a
translation refinement if the residual ROI shift exceeds 0.45 px.

Outputs (under data/, or under --out DIR):
  aligned/*.jpg, roi_boxes.csv

Usage: py scripts/run_alignment.py [--out DIR]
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

IMG_DIR = str(ROOT / "data" / "images")
ALIGNED_DIR = str(OUT_DIR / "aligned")
os.makedirs(ALIGNED_DIR, exist_ok=True)

# Clean body crop (strictly below S01..S10 header, strictly above bottom margin)
BODY_Y1, BODY_Y2 = 285, 3220
BODY_X1, BODY_X2 = 120, 2940
BODY_H = BODY_Y2 - BODY_Y1
BODY_W = BODY_X2 - BODY_X1

# Fixed horizontal ROI span inside body coords (centered near shadow_x ~ 1575 -> body x ~ 1455)
ROI_X1, ROI_X2 = 480, 2360  # width = 1880 px (~975 left sunlit, ~905 right shadowed)

# Vertical ROI limits corrected by hand (y1, y2, n_lines) where automatic line
# detection clipped text lines. They are applied only to roi_boxes.csv; the
# alignment refinement uses the automatic ROI.
MANUAL_ROI = {
    "S01": (998, 1429, 4),
    "S04": (1093, 1400, 4),
    "S07": (1263, 1458, 3),
    "S08": (933, 1335, 4),
    "S09": (1335, 1675, 4),
    "S10": (1417, 2036, 4),
}

sift = cv2.SIFT_create(6000)
bf = cv2.BFMatcher(cv2.NORM_L2)


def illum_norm(gray, sigma=41):
    bg = cv2.GaussianBlur(gray, (0, 0), sigma).astype(np.float32) + 1.0
    out = np.clip((gray.astype(np.float32) / bg) * 200.0, 0, 255).astype(np.uint8)
    return out


def align_image(ref_gray_full, mov_bgr_full):
    """Align mov_bgr_full to ref_gray_full via SIFT+RANSAC -> ECC Homography (single warp)."""
    h_full, w_full = ref_gray_full.shape
    scale = 0.5  # 1512 x 2016 working resolution
    w_s, h_s = int(w_full * scale), int(h_full * scale)

    mov_gray_full = cv2.cvtColor(mov_bgr_full, cv2.COLOR_BGR2GRAY)
    ref_s = cv2.resize(ref_gray_full, (w_s, h_s), interpolation=cv2.INTER_AREA)
    mov_s = cv2.resize(mov_gray_full, (w_s, h_s), interpolation=cv2.INTER_AREA)

    # SIFT on illumination-normalized half-res body region
    ref_n = illum_norm(ref_s, sigma=31)
    mov_n = illum_norm(mov_s, sigma=31)

    kp1, des1 = sift.detectAndCompute(ref_n, None)
    kp2, des2 = sift.detectAndCompute(mov_n, None)
    raw = bf.knnMatch(des1, des2, k=2)
    good = [m for m, n in raw if m.distance < 0.72 * n.distance]
    pts1 = np.float32([kp1[m.queryIdx].pt for m in good])
    pts2 = np.float32([kp2[m.trainIdx].pt for m in good])
    H_s, mask = cv2.findHomography(pts2, pts1, cv2.RANSAC, 2.0)
    inliers = int(mask.sum()) if mask is not None else 0

    # Measure initial shift & rotation before alignment (at page center, full-res px)
    c = np.array([[[w_s / 2.0, h_s / 2.0]]], dtype=np.float32)
    c_w = cv2.perspectiveTransform(c, H_s)[0, 0]
    init_dx = float((c_w[0] - w_s / 2.0) / scale)
    init_dy = float((c_w[1] - h_s / 2.0) / scale)
    init_shift = float(np.hypot(init_dx, init_dy))
    init_rot = float(np.degrees(np.arctan2(H_s[1, 0], H_s[0, 0])))

    # Warp mov_s with H_s, then refine with ECC on adaptive-thresholded blurred text map
    mov_w_s = cv2.warpPerspective(mov_s, H_s, (w_s, h_s), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # Focus ECC on body area (y: 180..1250, x: 100..1410 in half-res)
    ey1, ey2, ex1, ex2 = 180, 1380, 100, 1410
    b_ref = cv2.adaptiveThreshold(ref_s[ey1:ey2, ex1:ex2], 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 10)
    b_mov = cv2.adaptiveThreshold(mov_w_s[ey1:ey2, ex1:ex2], 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 10)
    g_ref = cv2.GaussianBlur(b_ref.astype(np.float32), (5, 5), 1.5)
    g_mov = cv2.GaussianBlur(b_mov.astype(np.float32), (5, 5), 1.5)

    warp_ecc = np.eye(3, dtype=np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 150, 1e-5)
    try:
        ecc_cc, warp_ecc = cv2.findTransformECC(g_ref, g_mov, warp_ecc, cv2.MOTION_HOMOGRAPHY, criteria)
        H_crop_to_ref = np.linalg.inv(warp_ecc.astype(np.float64))
        T_shift = np.array([[1, 0, ex1], [0, 1, ey1], [0, 0, 1]], dtype=np.float64)
        T_unshift = np.array([[1, 0, -ex1], [0, 1, -ey1], [0, 0, 1]], dtype=np.float64)
        H_delta_s = T_shift @ H_crop_to_ref @ T_unshift
        H_total_s = H_delta_s @ H_s
    except cv2.error:
        ecc_cc = -1.0
        H_total_s = H_s

    # Scale H_total_s to full resolution
    S = np.array([[1.0 / scale, 0, 0], [0, 1.0 / scale, 0], [0, 0, 1.0]], dtype=np.float64)
    S_inv = np.array([[scale, 0, 0], [0, scale, 0], [0, 0, 1.0]], dtype=np.float64)
    H_full = S @ H_total_s @ S_inv

    aligned_bgr = cv2.warpPerspective(
        mov_bgr_full, H_full, (w_full, h_full),
        flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
    )
    return aligned_bgr, H_full, {
        "sift_inliers": inliers,
        "init_dx_px": round(init_dx, 2),
        "init_dy_px": round(init_dy, 2),
        "init_shift_px": round(init_shift, 2),
        "init_rot_deg": round(init_rot, 3),
        "ecc_corr": round(float(ecc_cc), 4),
    }


def detect_clean_roi(body_gray, page_num):
    """Detect clean 3-4 consecutive text lines near middle of page, snapping strictly to inter-line white gaps."""
    sub = body_gray[:, ROI_X1:ROI_X2]
    bw = cv2.adaptiveThreshold(sub, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 12)
    # Remove isolated single-pixel noise
    bw = cv2.morphologyEx(bw, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    rp = (bw > 0).mean(axis=1)

    # Identify individual text lines using higher threshold for tight-spaced S04/S07
    thr = 0.035 if page_num in (4, 7) else 0.015
    in_line = rp > thr
    lines = []
    start = None
    for y, v in enumerate(in_line):
        if v and start is None:
            start = y
        elif not v and start is not None:
            if y - start >= 16:
                lines.append((start, y))
            start = None
    if start is not None and len(in_line) - start >= 16:
        lines.append((start, len(in_line)))

    # Pick target number of lines (3 for large/wide S03, S05; 4 for all others)
    n_lines = 3 if page_num in (3, 5) else 4
    # Choose lines starting near vertical center (~35% down the detected lines list)
    # For S10 (mixed font: 9pt top, 11pt mid, 14pt bot), pick 4 lines in the 11pt/14pt middle region
    if page_num == 10:
        # Pick 4 lines around index 7..11 (middle Arial 11pt block)
        idx0 = min(max(0, len(lines) // 2 - 2), len(lines) - n_lines)
    else:
        idx0 = min(max(2, len(lines) // 3), len(lines) - n_lines)

    sel = lines[idx0:idx0 + n_lines]
    # Snap y1 to midpoint of white gap above sel[0], y2 to midpoint of white gap below sel[-1]
    prev_end = lines[idx0 - 1][1] if idx0 > 0 else max(0, sel[0][0] - 40)
    next_start = lines[idx0 + n_lines][0] if (idx0 + n_lines) < len(lines) else min(body_gray.shape[0] - 1, sel[-1][1] + 40)

    y1 = int((prev_end + sel[0][0]) // 2)
    y2 = int((sel[-1][1] + next_start) // 2)
    # Cap extra margin to max 35 px if jumping across a paragraph break
    y1 = max(y1, sel[0][0] - 35)
    y2 = min(y2, sel[-1][1] + 35)
    return y1, y2, n_lines, len(lines)


def measure_roi_alignment(ref_roi, mov_roi):
    """Measure residual sub-pixel shift and binary text overlap F1 inside the ROI."""
    b1 = cv2.adaptiveThreshold(ref_roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 12)
    b2 = cv2.adaptiveThreshold(mov_roi, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 51, 12)
    g1 = cv2.GaussianBlur(b1.astype(np.float32), (5, 5), 1.5)
    g2 = cv2.GaussianBlur(b2.astype(np.float32), (5, 5), 1.5)
    (dx, dy), resp = cv2.phaseCorrelate(g2, g1)
    # Apply tiny ROI-level subpixel check metric (residual shift)
    inter = ((b1 > 0) & (b2 > 0)).sum()
    f1 = 2.0 * inter / ((b1 > 0).sum() + (b2 > 0).sum() + 1e-6)
    return round(float(dx), 2), round(float(dy), 2), round(float(np.hypot(dx, dy)), 2), round(float(f1), 4), b1, b2


roi_rows = []

for i in range(1, 11):
    pid = f"S{i:02d}"
    p_low = pid.lower()

    ref_bgr = cv2.imread(os.path.join(IMG_DIR, f"{p_low}_dengeli.jpg"))
    ref_gray = cv2.cvtColor(ref_bgr, cv2.COLOR_BGR2GRAY)

    # Save cropped dengeli body directly (reference frame)
    ref_body_bgr = ref_bgr[BODY_Y1:BODY_Y2, BODY_X1:BODY_X2]
    ref_body_gray = ref_gray[BODY_Y1:BODY_Y2, BODY_X1:BODY_X2]
    cv2.imwrite(os.path.join(ALIGNED_DIR, f"{p_low}_dengeli.jpg"), ref_body_bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])

    # Detect clean ROI on reference body
    ry1, ry2, n_lines, total_lines = detect_clean_roi(ref_body_gray, i)
    roi_rows.append({
        "page_id": pid,
        "x1": ROI_X1,
        "y1": ry1,
        "x2": ROI_X2,
        "y2": ry2,
        "width": ROI_X2 - ROI_X1,
        "height": ry2 - ry1,
        "n_lines": n_lines,
        "total_lines_detected": total_lines,
    })
    ref_roi = ref_body_gray[ry1:ry2, ROI_X1:ROI_X2]

    for cond in ("hafif", "belirgin"):
        mov_bgr = cv2.imread(os.path.join(IMG_DIR, f"{p_low}_{cond}.jpg"))
        aligned_full, H_full, stats = align_image(ref_gray, mov_bgr)
        aligned_body = aligned_full[BODY_Y1:BODY_Y2, BODY_X1:BODY_X2]
        mov_roi = cv2.cvtColor(aligned_body, cv2.COLOR_BGR2GRAY)[ry1:ry2, ROI_X1:ROI_X2]
        rdx, rdy, rshift, rf1, b1, b2 = measure_roi_alignment(ref_roi, mov_roi)

        # If residual shift inside ROI exceeds 0.45 px, compose sub-pixel ROI translation refinement
        # into H_full and re-warp ONCE from original mov_bgr (zero double interpolation!)
        if rshift > 0.45:
            T_ref = np.array([[1.0, 0.0, rdx], [0.0, 1.0, rdy], [0.0, 0.0, 1.0]], dtype=np.float64)
            H_refined = T_ref @ H_full
            aligned_full = cv2.warpPerspective(
                mov_bgr, H_refined, (ref_gray.shape[1], ref_gray.shape[0]),
                flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE
            )
            aligned_body = aligned_full[BODY_Y1:BODY_Y2, BODY_X1:BODY_X2]
            mov_roi = cv2.cvtColor(aligned_body, cv2.COLOR_BGR2GRAY)[ry1:ry2, ROI_X1:ROI_X2]
            rdx, rdy, rshift, rf1, b1, b2 = measure_roi_alignment(ref_roi, mov_roi)

        cv2.imwrite(os.path.join(ALIGNED_DIR, f"{p_low}_{cond}.jpg"), aligned_body, [cv2.IMWRITE_JPEG_QUALITY, 95])
        print(f"{pid} {cond:<8}: init=({stats['init_dx_px']:+5.1f},{stats['init_dy_px']:+5.1f})px rot={stats['init_rot_deg']:+5.2f}deg | ECC={stats['ecc_corr']:.4f} | ROI res=({rdx:+.2f},{rdy:+.2f})px F1={rf1:.4f}")

# Save CSVs
for row in roi_rows:
    if row["page_id"] in MANUAL_ROI:
        y1, y2, n_lines = MANUAL_ROI[row["page_id"]]
        row.update(y1=y1, y2=y2, height=y2 - y1, n_lines=n_lines)
pd.DataFrame(roi_rows).to_csv(OUT_DIR / "roi_boxes.csv", index=False)
print("DONE! Saved aligned images and roi_boxes.csv.")
