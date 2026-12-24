"""
Extended, unified-order reference-free single-image OCR evaluation and runtime benchmark.

Addresses all major methodological review points on the existing 30-image dataset:
  1. Eliminates operation-order confound: deskew rotation is applied ONCE on the
     cropped grayscale image BEFORE all binarization methods (and before Tesseract).
  2. Adds Tesseract 5.4.0 built-in adaptive binarization modes:
       - tess_leptonica_otsu (-c thresholding_method=1)
       - tess_sauvola        (-c thresholding_method=2)
  3. Evaluates ALL 8 inputs across ALL 3 lighting conditions (dengeli, hafif, belirgin)
     on the 8 test pages (S03-S10), including Local Mean and Sauvola under Balanced Light.
  4. Measures per-image preprocessing runtime (ms) and OCR runtime (ms).
  5. Computes exact two-sided Wilcoxon signed-rank tests (exact 2^8 = 256 sign-flip
     enumeration, zero scipy dependency), Hodges-Lehmann estimates (36 Walsh averages),
     IQR (Q3 - Q1), and 10,000-resample (seed=42) 95% percentile bootstrap CIs.

Run from repository root:
    python scripts/run_extended_experiments.py

Outputs:
  - data/ocr_single_image_extended.csv  (192 rows: 8 pages x 3 conditions x 8 methods)
  - data/extended_statistical_tests.csv (paired Wilcoxon + HL + bootstrap CIs)
  - data/runtime_summary.csv            (mean +/- SD, median, IQR of prep_ms & ocr_ms)
"""

import itertools
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import pytesseract

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_ocr_eval as roe

RAW_DIR = ROOT / "data" / "images"
OUT_EXT = ROOT / "data" / "ocr_single_image_extended.csv"
OUT_STATS = ROOT / "data" / "extended_statistical_tests.csv"
OUT_TIME = ROOT / "data" / "runtime_summary.csv"

# Fixed generic crop removing top ID strip and outer margin (2820 x 2935 px)
Y1, Y2, X1, X2 = 280, 3215, 102, 2922

# Base Tesseract configuration (dictionary disabled, LSTM only, single uniform block)
BASE_TESS_CFG = roe.TESS_CONFIG
TESS_METHODS = {
    "grayscale": f"{BASE_TESS_CFG} -c thresholding_method=0",
    "tess_leptonica_otsu": f"{BASE_TESS_CFG} -c thresholding_method=1",
    "tess_sauvola": f"{BASE_TESS_CFG} -c thresholding_method=2",
}

METHOD_ORDER = (
    "grayscale",
    "tess_leptonica_otsu",
    "tess_sauvola",
    "otsu",
    "yerel",
    "sauvola",
    "gauss_otsu",
    "morph_otsu",
)


def binarize_single_method(rot_gray: np.ndarray, method: str) -> np.ndarray:
    """Run one external preprocessing/binarization method on a pre-deskewed grayscale image."""
    if method == "otsu":
        _, bw = cv2.threshold(rot_gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        return np.where(bw > 0, 0, 255).astype(np.uint8)
    if method == "yerel":
        bw = cv2.adaptiveThreshold(
            rot_gray,
            255,
            cv2.ADAPTIVE_THRESH_MEAN_C,
            cv2.THRESH_BINARY_INV,
            roe.LOCAL_W,
            roe.LOCAL_C,
        )
        return np.where(bw > 0, 0, 255).astype(np.uint8)
    if method == "sauvola":
        bw = roe.sauvola_text_mask(rot_gray)
        return np.where(bw, 0, 255).astype(np.uint8)
    if method == "gauss_otsu":
        bg = cv2.GaussianBlur(rot_gray, (0, 0), roe.GAUSS_SIGMA).astype(np.float32) + 1.0
        nm = cv2.normalize(
            rot_gray.astype(np.float32) / bg, None, 0, 255, cv2.NORM_MINMAX
        ).astype(np.uint8)
        _, bw = cv2.threshold(nm, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        return np.where(bw > 0, 0, 255).astype(np.uint8)
    if method == "morph_otsu":
        bg = cv2.morphologyEx(rot_gray, cv2.MORPH_CLOSE, roe.MORPH_SE).astype(np.float32) + 1.0
        nm = cv2.normalize(
            rot_gray.astype(np.float32) / bg, None, 0, 255, cv2.NORM_MINMAX
        ).astype(np.uint8)
        _, bw = cv2.threshold(nm, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        return np.where(bw > 0, 0, 255).astype(np.uint8)
    raise ValueError(f"Unknown external method: {method}")


def exact_wilcoxon_signed_rank(diffs: np.ndarray) -> float:
    """Two-sided exact Wilcoxon signed-rank p-value via complete sign-flip enumeration."""
    nz = diffs[np.abs(diffs) > 1e-12]
    n = len(nz)
    if n == 0:
        return 1.0
    abs_nz = np.abs(nz)
    # Average ranks for ties
    order = np.argsort(abs_nz)
    ranks = np.empty(n, dtype=np.float64)
    i = 0
    while i < n:
        j = i
        while j + 1 < n and abs(abs_nz[order[j + 1]] - abs_nz[order[i]]) <= 1e-12:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        ranks[order[i : j + 1]] = avg_rank
        i = j + 1

    w_pos = float(np.sum(ranks[nz > 0]))
    w_neg = float(np.sum(ranks[nz < 0]))
    t_obs = min(w_pos, w_neg)
    total_r = float(np.sum(ranks))

    extreme = 0
    total = 1 << n
    for signs in itertools.product((0, 1), repeat=n):
        s_pos = sum(r for r, bit in zip(ranks, signs) if bit)
        t_cur = min(s_pos, total_r - s_pos)
        if t_cur <= t_obs + 1e-12:
            extreme += 1
    return extreme / total


def hodges_lehmann(diffs: np.ndarray) -> float:
    """Hodges-Lehmann median of all n(n+1)/2 Walsh pairwise averages."""
    n = len(diffs)
    walsh = [0.5 * (diffs[i] + diffs[j]) for i in range(n) for j in range(i, n)]
    return float(np.median(walsh))


def bootstrap_mean_ci(diffs: np.ndarray, n_resamples: int = 10000, seed: int = 42):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(diffs), size=(n_resamples, len(diffs)))
    means = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def compute_paired_stats(df: pd.DataFrame) -> pd.DataFrame:
    comparisons = [
        ("birincil", "hafif", "gauss_otsu", "grayscale", "Yumuşak: Gauss AD + Otsu − Gri Düzey"),
        ("birincil", "belirgin", "gauss_otsu", "grayscale", "Belirgin: Gauss AD + Otsu − Gri Düzey"),
        ("ikincil", "hafif", "gauss_otsu", "otsu", "Yumuşak: Gauss AD + Otsu − Otsu"),
        ("ikincil", "belirgin", "gauss_otsu", "otsu", "Belirgin: Gauss AD + Otsu − Otsu"),
        ("ikincil", "hafif", "gauss_otsu", "tess_leptonica_otsu", "Yumuşak: Gauss AD + Otsu − Tesseract Uyarlamalı Otsu"),
        ("ikincil", "belirgin", "gauss_otsu", "tess_leptonica_otsu", "Belirgin: Gauss AD + Otsu − Tesseract Uyarlamalı Otsu"),
        ("ikincil", "hafif", "gauss_otsu", "tess_sauvola", "Yumuşak: Gauss AD + Otsu − Tesseract Sauvola"),
        ("ikincil", "belirgin", "gauss_otsu", "tess_sauvola", "Belirgin: Gauss AD + Otsu − Tesseract Sauvola"),
        ("ikincil", "hafif", "morph_otsu", "grayscale", "Yumuşak: Morfolojik AD + Otsu − Gri Düzey"),
        ("ikincil", "belirgin", "morph_otsu", "grayscale", "Belirgin: Morfolojik AD + Otsu − Gri Düzey"),
        ("ikincil", "hafif", "morph_otsu", "otsu", "Yumuşak: Morfolojik AD + Otsu − Otsu"),
        ("ikincil", "belirgin", "morph_otsu", "otsu", "Belirgin: Morfolojik AD + Otsu − Otsu"),
        ("ikincil", "dengeli", "gauss_otsu", "grayscale", "Dengeli: Gauss AD + Otsu − Gri Düzey"),
        ("ikincil", "dengeli", "gauss_otsu", "otsu", "Dengeli: Gauss AD + Otsu − Otsu"),
    ]
    out_rows = []
    for role, cond, m_a, m_b, label in comparisons:
        sub = df[df["condition"] == cond]
        a = sub[sub["method"] == m_a].sort_values("page_id")["cer_pct"].to_numpy()
        b = sub[sub["method"] == m_b].sort_values("page_id")["cer_pct"].to_numpy()
        diffs = a - b
        lo, hi = bootstrap_mean_ci(diffs, n_resamples=10000, seed=42)
        out_rows.append({
            "role": role,
            "condition": cond,
            "method_a": m_a,
            "method_b": m_b,
            "comparison": label,
            "n_pages": len(diffs),
            "n_improved": int(np.sum(diffs < 0)),
            "mean_diff": round(float(np.mean(diffs)), 4),
            "median_diff": round(float(np.median(diffs)), 4),
            "hl_estimate": round(hodges_lehmann(diffs), 4),
            "boot_ci_low": round(lo, 4),
            "boot_ci_high": round(hi, 4),
            "exact_wilcoxon_p": round(exact_wilcoxon_signed_rank(diffs), 6),
        })
    return pd.DataFrame(out_rows)


def main():
    t_start = time.time()
    gt_df = pd.read_csv(ROOT / "data" / "ocr_gt.csv").set_index("page_id")
    rows = []

    print(f"Tesseract version: {pytesseract.get_tesseract_version()}")
    print("Running unified pre-binarization deskew pipeline (S03-S10 x 3 conditions x 8 methods)...")

    for i in range(3, 11):
        pid = f"S{i:02d}"
        gt_str = str(gt_df.loc[pid, "gt_text"])
        gt_words = gt_str.split(" ")

        for cond in ("dengeli", "hafif", "belirgin"):
            img_path = RAW_DIR / f"{pid.lower()}_{cond}.jpg"
            raw = cv2.imread(str(img_path), cv2.IMREAD_GRAYSCALE)
            if raw is None:
                raise FileNotFoundError(f"Image not found: {img_path}")
            crop = raw[Y1:Y2, X1:X2]

            # Unified step: estimate skew and rotate grayscale ONCE before all methods
            t_deskew0 = time.perf_counter()
            self_deg = roe.estimate_deskew_angle(crop)
            rot_gray = roe.rotate_gray(crop, self_deg)
            deskew_ms = (time.perf_counter() - t_deskew0) * 1000.0

            for method in METHOD_ORDER:
                if method in TESS_METHODS:
                    img_in = rot_gray
                    prep_ms = 0.0
                    cfg = TESS_METHODS[method]
                else:
                    # Time external preprocessing/binarization on pre-deskewed grayscale
                    t_p0 = time.perf_counter()
                    img_in = binarize_single_method(rot_gray, method)
                    prep_ms = (time.perf_counter() - t_p0) * 1000.0
                    cfg = BASE_TESS_CFG

                t_o0 = time.perf_counter()
                ocr_raw = pytesseract.image_to_string(img_in, lang="eng", config=cfg)
                ocr_ms = (time.perf_counter() - t_o0) * 1000.0

                ocr_str = roe.norm_text(ocr_raw)
                ocr_words = ocr_str.split(" ") if ocr_str else []

                c_ed = roe.levenshtein(ocr_str, gt_str)
                w_ed = roe.levenshtein(ocr_words, gt_words)
                rows.append({
                    "page_id": pid,
                    "condition": cond,
                    "method": method,
                    "self_deskew_deg": self_deg,
                    "deskew_ms": round(deskew_ms, 2),
                    "prep_ms": round(prep_ms, 2),
                    "ocr_ms": round(ocr_ms, 2),
                    "gt_chars": len(gt_str),
                    "gt_words": len(gt_words),
                    "ocr_chars": len(ocr_str),
                    "char_edits": c_ed,
                    "word_edits": w_ed,
                    "cer_pct": round(c_ed / len(gt_str) * 100.0, 4),
                    "wer_pct": round(w_ed / len(gt_words) * 100.0, 4),
                })

        print(f"Done {pid} (elapsed={time.time() - t_start:.1f}s)")

    ext_df = pd.DataFrame(rows)
    ext_df.to_csv(OUT_EXT, index=False, encoding="utf-8")

    stats_df = compute_paired_stats(ext_df)
    stats_df.to_csv(OUT_STATS, index=False, encoding="utf-8")

    # Runtime summary across all 24 test images (S03-S10 x 3 conditions)
    time_rows = []
    for m in METHOD_ORDER:
        sub = ext_df[ext_df["method"] == m]
        pq1, pq3 = np.percentile(sub["prep_ms"], [25, 75])
        oq1, oq3 = np.percentile(sub["ocr_ms"], [25, 75])
        time_rows.append({
            "method": m,
            "n_images": len(sub),
            "prep_mean_ms": round(float(sub["prep_ms"].mean()), 2),
            "prep_sd_ms": round(float(sub["prep_ms"].std(ddof=1)), 2),
            "prep_median_ms": round(float(sub["prep_ms"].median()), 2),
            "prep_iqr_ms": round(float(pq3 - pq1), 2),
            "ocr_mean_ms": round(float(sub["ocr_ms"].mean()), 2),
            "ocr_sd_ms": round(float(sub["ocr_ms"].std(ddof=1)), 2),
            "ocr_median_ms": round(float(sub["ocr_ms"].median()), 2),
            "ocr_iqr_ms": round(float(oq3 - oq1), 2),
        })
    time_df = pd.DataFrame(time_rows)
    time_df.to_csv(OUT_TIME, index=False, encoding="utf-8")

    print(f"\nSaved:\n  - {OUT_EXT} ({len(ext_df)} rows)\n  - {OUT_STATS} ({len(stats_df)} rows)\n  - {OUT_TIME} ({len(time_df)} rows)")
    print("\n=== SUMMARY FOR ABSTRACT / OZET SYNC ===")
    for cond in ("hafif", "belirgin", "dengeli"):
        print(f"\n[{cond.upper()}]")
        for m in METHOD_ORDER:
            s = ext_df[(ext_df["condition"] == cond) & (ext_df["method"] == m)]["cer_pct"]
            q1, q3 = np.percentile(s, [25, 75])
            print(
                f"  {m:20s} | Mean={s.mean():5.2f} ± {s.std(ddof=1):5.2f}% "
                f"| Med={s.median():5.2f}% (IQR={q3 - q1:5.2f}%)"
            )
    print("\n=== PRIMARY & KEY PAIRED TESTS ===")
    print(stats_df[["role", "comparison", "n_improved", "mean_diff", "boot_ci_low", "boot_ci_high", "exact_wilcoxon_p"]].to_string(index=False))
    print("\n=== PREPROCESSING RUNTIME (ms / page, n=24) ===")
    print(time_df[["method", "prep_mean_ms", "prep_sd_ms", "prep_median_ms", "prep_iqr_ms"]].to_string(index=False))


if __name__ == "__main__":
    main()