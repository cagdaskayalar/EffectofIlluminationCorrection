"""
Recompute the brightness columns of data/dataset_manifest.csv (Table 1).

The statistics use the central part of each raw photograph (rows 14-84 %,
columns 10-90 %), downscaled to 1/4; the background is a Gaussian (sigma = 31)
estimate of that downscaled region. The other columns come from the HEIC
metadata and are kept as they are.

Usage: py scripts/run_dataset_manifest.py [--check]
"""

import sys
from pathlib import Path

import cv2
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "data" / "dataset_manifest.csv"
COLUMNS = ["mean_gray", "bg_min", "bg_max", "bg_range"]


def brightness(path: Path) -> list:
    im = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if im is None:
        raise FileNotFoundError(path)
    h, w = im.shape
    roi = im[int(h * 0.14):int(h * 0.84), int(w * 0.10):int(w * 0.90)]
    small = cv2.resize(roi, (0, 0), fx=0.25, fy=0.25)
    bg = cv2.GaussianBlur(small, (0, 0), 31)
    return [round(float(small.mean()), 1), int(bg.min()), int(bg.max()), int(bg.max() - bg.min())]


def main() -> None:
    df = pd.read_csv(MANIFEST)
    new = pd.DataFrame(
        [brightness(ROOT / "data" / "images" / name) for name in df["filename"]],
        columns=COLUMNS,
    )
    if "--check" in sys.argv:
        differing = int((new != df[COLUMNS]).any(axis=1).sum())
        print(f"{differing} of {len(df)} rows differ from {MANIFEST.name}")
        return
    df[COLUMNS] = new
    df.to_csv(MANIFEST, index=False)
    print(f"Updated {MANIFEST}")


if __name__ == "__main__":
    main()
