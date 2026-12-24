# Effect of Illumination Correction on OCR Character Error Rate

Reproducible manuscript, data, figures, and analysis scripts for:

**Effect of Illumination Correction on OCR Character Error Rate in Shadowed Smartphone Photographs: An Exploratory Experiment**  
*(Turkish edition: Gölgeli Telefon Fotoğraflarında Aydınlatma Düzeltmesinin OCR Karakter Hata Oranına Etkisi: Keşfedici Bir Deney)*

The primary reproducible Turkish manuscript source is `makale_kisa.qmd` (rendered to `makale_kisa.pdf`). The English journal-submission Word manuscript is `Kayalarliogullari_Akbas_Illumination_Correction_OCR.docx`.

## Contents

- `makale_kisa.qmd`: reproducible Quarto manuscript source (reads extended CSV outputs dynamically)
- `references_kisa.bib`, `apa.csl`, `typst-apostrophe.lua`: citations and Turkish/Typst formatting
- `data/`: raw single-image inputs, aligned images, masks, reference text, and CSV outputs
- `figures_kisa/`: Turkish manuscript figures (`fig2_cer_sayfalar_tr.png` is generated dynamically during Quarto rendering)
- `figures_kisa_en/`: English Word-manuscript figures
- `scripts/`: alignment, reference-mask, parameter-grid, extended OCR, statistics, figure, and Word generation scripts
- `test_sayfalari/`: Typst source and PDFs of the printed test pages
- `makale_kisa.pdf`: rendered Turkish PDF manuscript
- `Kayalarliogullari_Akbas_Illumination_Correction_OCR.docx`: English journal-format Word manuscript (*Scientific Research Communications* template)

## Requirements

- Python 3.12
- Quarto
- Tesseract OCR 5.4.0 with English language data

Install the Python dependencies (use the Python 3.12 interpreter explicitly if several versions are installed):

```powershell
py -3.12 -m pip install -r requirements.txt
```

## Reproduce

Run commands from the repository root.

```powershell
py -3.12 scripts/run_dataset_manifest.py
py -3.12 scripts/run_alignment.py
py -3.12 scripts/run_reference_masks.py
py -3.12 scripts/run_dev_parameter_grid.py
py -3.12 scripts/run_ocr_eval.py
py -3.12 scripts/run_extended_experiments.py
quarto render makale_kisa.qmd --to typst
```

- `run_ocr_eval.py` writes the source texts (`data/ocr_gt.csv`) and the secondary aligned-image sensitivity check (`data/ocr_results.csv`).
- `run_extended_experiments.py` runs the primary unified pre-binarization deskewing single-image pipeline across all eight OCR inputs (including Tesseract 5.4.0 built-in adaptive Otsu `thresholding_method=1` and Sauvola `thresholding_method=2`, external local mean, and external Sauvola across all three lighting conditions), measures per-image preprocessing and OCR runtimes, and computes all 14 paired exact Wilcoxon / Hodges–Lehmann / 10,000-resample bootstrap statistical comparisons.

The OCR commands require Tesseract OCR 5.4.0 on `PATH`. On Windows, the scripts also check the standard `C:\Program Files\Tesseract-OCR\tesseract.exe` location.

## Data files

Every CSV in `data/` is produced by a script in `scripts/`:

| File | Script | Role in Manuscript |
|:-----|:-------|:-------------------|
| `dataset_manifest.csv` | `run_dataset_manifest.py` | Table 1 EXIF and central-region luminance statistics |
| `roi_boxes.csv`, `aligned/` | `run_alignment.py` | SIFT + RANSAC + ECC alignment for parameter selection & sensitivity check |
| `mask_stats.csv`, `masks/` | `run_reference_masks.py` | Development reference masks |
| `dev_parameter_grid.csv` | `run_dev_parameter_grid.py` | Development-set (S01–S02) ROI pixel F1 parameter grid ($\sigma$, $r$) |
| `ocr_gt.csv`, `ocr_results.csv` | `run_ocr_eval.py` | Ground-truth text and aligned-image sensitivity check |
| `ocr_single_image_extended.csv` | `run_extended_experiments.py` | Primary unified-order single-image CER results (Table 2, Figure 2) |
| `extended_statistical_tests.csv` | `run_extended_experiments.py` | All 14 paired statistical comparisons (Table 3) |
| `runtime_summary.csv` | `run_extended_experiments.py` | Per-page preprocessing and OCR runtime benchmarks ($n = 24$ test images) |
| `ocr_single_image.csv`, `ocr_single_image_balanced.csv`, `short_statistical_tests.csv` | `run_single_image_ocr.py`, `run_short_stats.py` | Legacy pre-unified-deskew outputs retained for archive/traceability |

## License

See `LICENSE` for source and manuscript licensing and `LICENSE-DATA` for the dataset terms.
