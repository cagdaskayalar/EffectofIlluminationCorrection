# Effect of Illumination Correction on OCR Character Error Rate

Reproducible short manuscript, data, figures, and analysis scripts for:

**Gölgeli Telefon Fotoğraflarında Aydınlatma Düzeltmesinin OCR Karakter Hata Oranına Etkisi: Keşfedici Bir Deney**

The primary manuscript is `makale_kisa.qmd`. The rendered PDF is
`makale_kisa.pdf`; `kısaversiondergiword.docx` is the generated journal-format
Word deliverable.

## Contents

- `makale_kisa.qmd`: manuscript source
- `references_kisa.bib`, `apa.csl`, `typst-apostrophe.lua`: citations and
  Turkish/Typst formatting
- `data/`: raw single-image inputs, aligned images, masks, reference text,
  and CSV outputs
- `figures_kisa/`: Turkish manuscript figures
- `figures_kisa_en/`: English Word-manuscript figures
- `scripts/`: alignment, reference-mask, parameter-grid, OCR, statistics, figure and
  Word generation scripts
- `test_sayfalari/`: Typst source and PDFs of the printed test pages
- `makale_kisa.pdf`: rendered manuscript
- `kısaversiondergiword.docx`: journal-format Word output

## Requirements

- Python 3.12
- Quarto
- Tesseract OCR 5.4.0 with English language data

Install the Python dependencies (use the Python 3.12 interpreter explicitly if
several versions are installed):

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
py -3.12 scripts/run_single_image_ocr.py
py -3.12 scripts/run_short_stats.py
py -3.12 scripts/generate_short_figures.py
quarto render makale_kisa.qmd --to typst
```

`run_ocr_eval.py` writes the source texts (`data/ocr_gt.csv`) used by the
single-image OCR scripts and the aligned-image OCR results
(`data/ocr_results.csv`) cited in the Limitations section.

The OCR commands require Tesseract OCR 5.4.0 on `PATH`. On Windows, the OCR
script also checks the standard
`C:\Program Files\Tesseract-OCR\tesseract.exe` location.

`scripts/build_kisaversion_dergiword.py` rebuilds the Word manuscript in the
Scientific Research Communications (SRC) template. It needs the journal's Word
template (`SRC Manuscript_Template_2025-OTH.docx`) and a helper module, which
are not distributed here; set `WORD_HELPERS_DIR` to the folder that contains
`build_dergiword.py` and `SRC_TEMPLATE_DOCX` to the template path. ORCID iDs
are set at the top of the script. The manuscript body is stored in the script,
so apply edits there as well as in `makale_kisa.qmd`; the English abstract and
keywords are read from the `.qmd`.

## Data files

Every CSV in `data/` is produced by a script in `scripts/`:

| File | Script |
|:-----|:-------|
| `dataset_manifest.csv` | `run_dataset_manifest.py` |
| `roi_boxes.csv`, `aligned/` | `run_alignment.py` |
| `mask_stats.csv`, `masks/` | `run_reference_masks.py` |
| `dev_parameter_grid.csv` | `run_dev_parameter_grid.py` |
| `ocr_gt.csv`, `ocr_results.csv` | `run_ocr_eval.py` |
| `ocr_single_image.csv` | `run_single_image_ocr.py` |
| `ocr_single_image_balanced.csv`, `short_statistical_tests.csv` | `run_short_stats.py` |

## License

See `LICENSE` for source and manuscript licensing and `LICENSE-DATA` for the
dataset terms.

