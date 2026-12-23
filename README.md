# Effect of Illumination Correction on OCR Accuracy

Reproducible short manuscript, data, figures, and analysis scripts for:

**Gölgeli Telefon Fotoğraflarında Aydınlatma Düzeltmesinin OCR Doğruluğuna Etkisi: Keşfedici Bir Deney**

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
- `scripts/`: parameter-grid, OCR, statistics, and figure generation scripts
- `makale_kisa.pdf`: rendered manuscript
- `kısaversiondergiword.docx`: journal-format Word output

## Requirements

- Python 3.12
- Quarto
- Tesseract OCR 5.4.0 with English language data

Install the Python dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Reproduce

Run commands from the repository root.

```powershell
py scripts/run_dev_parameter_grid.py
py scripts/run_single_image_ocr.py
py scripts/run_short_stats.py
py scripts/generate_short_figures.py
quarto render makale_kisa.qmd --to typst
```

The OCR commands require Tesseract OCR 5.4.0 on `PATH`. On Windows, the OCR
script also checks the standard
`C:\Program Files\Tesseract-OCR\tesseract.exe` location.

## License

See `LICENSE` for source and manuscript licensing and `LICENSE-DATA` for the
dataset terms.

