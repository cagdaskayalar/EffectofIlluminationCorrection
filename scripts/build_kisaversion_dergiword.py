"""
Builds kısaversiondergiword.docx from the official Scientific Research Communications (SRC)
Word template (SRC Manuscript_Template_2025-OTH.docx) with the English manuscript matching
makale_kisa.qmd. Set SRC_TEMPLATE_DOCX to the template path if it differs from the helper's.

Outputs:
  - kısaversiondergiword.docx (uses 300-DPI English figures from figures_kisa_en/)
Does NOT modify makale_kisa.qmd or any data/*.csv file.
"""

from __future__ import annotations

import copy
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import docx
import pandas as pd
from lxml import etree
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent.parent
# The journal template and its helper module (build_dergiword.py) are not
# distributed with this repository; point WORD_HELPERS_DIR at a local copy.
HELPERS_DIR = Path(
    os.environ.get("WORD_HELPERS_DIR", ROOT.parent / "goruntuislemefinal" / "scripts")
)
sys.path.insert(0, str(HELPERS_DIR))
import build_dergiword as bd

OUT_DOCX = ROOT / "kısaversiondergiword.docx"
FIG_DIR = ROOT / "figures_kisa_en"
DATA_DIR = ROOT / "data"
TEMPLATE_DOCX = Path(os.environ.get("SRC_TEMPLATE_DOCX", bd.TEMPLATE_DOCX))

# ORCID iDs (e.g. "0000-0002-1825-0097"); an empty value omits the ORCID icon.
ORCID_KAYALARLIOGULLARI = ""
ORCID_AKBAS = ""

# SRC template: captions Book Antiqua 11 (before 0, after 6); table text Book Antiqua 10.
CAPTION_PT = 11
TABLE_PT = 10

SHORT_TITLE = (
    "Effect of Illumination Correction on OCR Character Error Rate in Shadowed "
    "Smartphone Photographs: An Exploratory Experiment"
)

EQUATIONS_LATEX = [
    r"B_{\text{Otsu}}(x, y) = \begin{cases} 1, & I(x, y) \le T_{\text{Otsu}} \\ 0, & \text{otherwise} \end{cases}",
    r"R_G(x, y) = \frac{I(x, y)}{\hat{L}_G(x, y) + \varepsilon}, \qquad I_{\text{corr},G}(x, y) = 255 \cdot \frac{R_G(x, y) - \min(R_G)}{\max(R_G) - \min(R_G)}",
    r"R_M(x, y) = \frac{I(x, y)}{(I \bullet S_r)(x, y) + \varepsilon}, \qquad I_{\text{corr},M}(x, y) = 255 \cdot \frac{R_M(x, y) - \min(R_M)}{\max(R_M) - \min(R_M)}",
    r"\text{CER (\%)} = \frac{S_c + D_c + I_c}{N_c} \times 100",
]

REFERENCES_SHORT_APA7: list[tuple[list[tuple[str, str]], str | None]] = [
    ([("n", "Bako, S., Darabi, S., Shechtman, E., Wang, J., Sunkavalli, K., & Sen, P. (2017). Removing shadows from images of documents. In "), ("i", "Computer Vision – ACCV 2016"), ("n", " (Lecture Notes in Computer Science, Vol. 10113, pp. 173–183). Springer. ")], "https://doi.org/10.1007/978-3-319-54187-7_12"),
    ([("n", "Bloechle, J.-L., Hennebert, J., & Gisler, C. (2024). ZigZag: A robust adaptive approach to non-uniformly illuminated document image binarization. In "), ("i", "Proceedings of the ACM Symposium on Document Engineering 2024 (DocEng '24)"), ("n", " (pp. 1–10). ACM. ")], "https://doi.org/10.1145/3685650.3685661"),
    ([("n", "Burie, J.-C., Chazalon, J., Coustaty, M., Eskenazi, S., Luqman, M. M., Mehri, M., Nayef, N., Ogier, J.-M., Prum, S., & Rusiñol, M. (2015). ICDAR2015 competition on smartphone document capture and OCR (SmartDoc). In "), ("i", "2015 13th International Conference on Document Analysis and Recognition (ICDAR)"), ("n", " (pp. 1161–1165). IEEE. ")], "https://doi.org/10.1109/ICDAR.2015.7333943"),
    ([("n", "Calvo-Zaragoza, J., & Gallego, A.-J. (2019). A selectional auto-encoder approach for document image binarization. "), ("i", "Pattern Recognition, 86"), ("n", ", 37–47. ")], "https://doi.org/10.1016/j.patcog.2018.08.011"),
    ([("n", "Chaves, G. P., Vieira, T., de F. P e Silva, G., Lins, R. D., & Simske, S. J. (2025). Binarizing photographed document images 2025 quality, time and space assessment. In "), ("i", "Proceedings of the 2025 ACM Symposium on Document Engineering (DocEng '25)"), ("n", " (pp. 1–10). ACM. ")], "https://doi.org/10.1145/3704268.3758318"),
    ([("n", "Dunn, O. J. (1961). Multiple comparisons among means. "), ("i", "Journal of the American Statistical Association, 56"), ("n", "(293), 52–64. ")], "https://doi.org/10.1080/01621459.1961.10482090"),
    ([("n", "Efron, B. (1979). Bootstrap methods: Another look at the jackknife. "), ("i", "The Annals of Statistics, 7"), ("n", "(1), 1–26. ")], "https://doi.org/10.1214/aos/1176344552"),
    ([("n", "Evangelidis, G. D., & Psarakis, E. Z. (2008). Parametric image alignment using enhanced correlation coefficient maximization. "), ("i", "IEEE Transactions on Pattern Analysis and Machine Intelligence, 30"), ("n", "(10), 1858–1865. ")], "https://doi.org/10.1109/TPAMI.2008.113"),
    ([("n", "Fischler, M. A., & Bolles, R. C. (1981). Random sample consensus: A paradigm for model fitting with applications to image analysis and automated cartography. "), ("i", "Communications of the ACM, 24"), ("n", "(6), 381–395. ")], "https://doi.org/10.1145/358669.358692"),
    ([("n", "Gonzalez, R. C., & Woods, R. E. (2018). "), ("i", "Digital image processing"), ("n", " (4th ed.). Pearson.")], None),
    ([("n", "Harris, C. R., Millman, K. J., van der Walt, S. J., Gommers, R., Virtanen, P., Cournapeau, D., Wieser, E., Taylor, J., Berg, S., Smith, N. J., Kern, R., Picus, M., Hoyer, S., van Kerkwijk, M. H., Brett, M., Haldane, A., Fernández del Río, J., Wiebe, M., Peterson, P., . . . Oliphant, T. E. (2020). Array programming with NumPy. "), ("i", "Nature, 585"), ("n", "(7825), 357–362. ")], "https://doi.org/10.1038/s41586-020-2649-2"),
    ([("n", "Hesterberg, T. C. (2015). What teachers should know about the bootstrap: Resampling in the undergraduate statistics curriculum. "), ("i", "The American Statistician, 69"), ("n", "(4), 371–386. ")], "https://doi.org/10.1080/00031305.2015.1089789"),
    ([("n", "Hodges, J. L., & Lehmann, E. L. (1963). Estimates of location based on rank tests. "), ("i", "The Annals of Mathematical Statistics, 34"), ("n", "(2), 598–611. ")], "https://doi.org/10.1214/aoms/1177704172"),
    ([("n", "Hull, J. J. (1998). Document image skew detection: Survey and annotated bibliography. In "), ("i", "Document Analysis Systems II"), ("n", " (pp. 40–64). World Scientific. ")], "https://doi.org/10.1142/9789812797704_0003"),
    ([("n", "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. "), ("i", "Computing in Science & Engineering, 9"), ("n", "(3), 90–95. ")], "https://doi.org/10.1109/MCSE.2007.55"),
    ([("n", "Jung, S., Hasan, M. A., & Kim, C. (2019). Water-filling: An efficient algorithm for digitized document shadow removal. In "), ("i", "Computer Vision – ACCV 2018"), ("n", " (Lecture Notes in Computer Science, Vol. 11361, pp. 398–414). Springer. ")], "https://doi.org/10.1007/978-3-030-20887-5_25"),
    ([("n", "Kittler, J., & Illingworth, J. (1985). On threshold selection using clustering criteria. "), ("i", "IEEE Transactions on Systems, Man, and Cybernetics, SMC-15"), ("n", "(5), 652–655. ")], "https://doi.org/10.1109/TSMC.1985.6313443"),
    ([("n", "Lin, Y.-H., Chen, W.-C., & Chuang, Y.-Y. (2020). BEDSR-Net: A deep shadow removal network from a single document image. In "), ("i", "2020 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)"), ("n", " (pp. 12902–12911). IEEE. ")], "https://doi.org/10.1109/CVPR42600.2020.01292"),
    ([("n", "Lowe, D. G. (2004). Distinctive image features from scale-invariant keypoints. "), ("i", "International Journal of Computer Vision, 60"), ("n", "(2), 91–110. ")], "https://doi.org/10.1023/B:VISI.0000029664.99615.94"),
    ([("n", "Lu, S., Su, B., & Tan, C. L. (2010). Document image binarization using background estimation and stroke edges. "), ("i", "International Journal on Document Analysis and Recognition (IJDAR), 13"), ("n", "(4), 303–314. ")], "https://doi.org/10.1007/s10032-010-0130-8"),
    ([("n", "McKinney, W. (2010). Data structures for statistical computing in Python. In the peer-reviewed SciPy 2010 proceedings, "), ("i", "Proceedings of the 9th Python in Science Conference (SciPy 2010)"), ("n", " (pp. 56–61). ")], "https://doi.org/10.25080/Majora-92bf1922-00a"),
    ([("n", "Michalak, H., & Okarma, K. (2020). Robust combined binarization method of non-uniformly illuminated document images for alphanumerical character recognition. "), ("i", "Sensors, 20"), ("n", "(10), Article 2914. ")], "https://doi.org/10.3390/s20102914"),
    ([("n", "Navarro, G. (2001). A guided tour to approximate string matching. "), ("i", "ACM Computing Surveys, 33"), ("n", "(1), 31–88. ")], "https://doi.org/10.1145/375360.375365"),
    ([("n", "Neudecker, C., Baierer, K., Gerber, M., Clausner, C., Antonacopoulos, A., & Pletschacher, S. (2021). A survey of OCR evaluation tools and metrics. In "), ("i", "Proceedings of the 6th International Workshop on Historical Document Imaging and Processing (HIP '21)"), ("n", " (pp. 13–18). ACM. ")], "https://doi.org/10.1145/3476887.3476888"),
    ([("n", "Niblack, W. (1986). "), ("i", "An introduction to digital image processing"), ("n", ". Prentice-Hall.")], None),
    ([("n", "Otsu, N. (1979). A threshold selection method from gray-level histograms. "), ("i", "IEEE Transactions on Systems, Man, and Cybernetics, 9"), ("n", "(1), 62–66. ")], "https://doi.org/10.1109/TSMC.1979.4310076"),
    ([("n", "Sachunsky, R. (2020, August 24). "), ("i", "RFC: Allow flexible or better binarization"), ("n", " (Issue No. 3083) [GitHub issue]. tesseract-ocr/tesseract. Retrieved December 24, 2026, from ")], "https://github.com/tesseract-ocr/tesseract/issues/3083"),
    ([("n", "Sauvola, J., & Pietikäinen, M. (2000). Adaptive document image binarization. "), ("i", "Pattern Recognition, 33"), ("n", "(2), 225–236. ")], "https://doi.org/10.1016/S0031-3203(99)00055-2"),
    ([("n", "Sezgin, M., & Sankur, B. (2004). Survey over image thresholding techniques and quantitative performance evaluation. "), ("i", "Journal of Electronic Imaging, 13"), ("n", "(1), 146–165. ")], "https://doi.org/10.1117/1.1631315"),
    ([("n", "Smith, R. (2007). An overview of the Tesseract OCR engine. In "), ("i", "Ninth International Conference on Document Analysis and Recognition (ICDAR 2007)"), ("n", " (pp. 629–633). IEEE. ")], "https://doi.org/10.1109/ICDAR.2007.4376991"),
    ([("n", "Souibgui, M. A., & Kessentini, Y. (2022). DE-GAN: A conditional generative adversarial network for document enhancement. "), ("i", "IEEE Transactions on Pattern Analysis and Machine Intelligence, 44"), ("n", "(3), 1180–1191. ")], "https://doi.org/10.1109/TPAMI.2020.3022406"),
    ([("n", "Tesseract OCR Contributors. (n.d.). "), ("i", "Improving the quality of the output"), ("n", ". Tesseract User Manual. Retrieved December 24, 2026, from ")], "https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html"),
    ([("n", "Wilcoxon, F. (1945). Individual comparisons by ranking methods. "), ("i", "Biometrics Bulletin, 1"), ("n", "(6), 80–83. ")], "https://doi.org/10.2307/3001968"),
]


def read_qmd_line(label: str, keep_label: bool = False) -> str:
    """Return the English abstract/keyword line of makale_kisa.qmd as builder markup."""
    prefix = f"*{label}:*"
    qmd = (ROOT / "makale_kisa.qmd").read_text(encoding="utf-8")
    line = next(s.strip() for s in qmd.splitlines() if s.strip().startswith(prefix))
    if not keep_label:
        return line[len(prefix):].strip()
    line = re.sub(r"\*([A-Za-z]+):\*", r"**\1:**", line)  # Typst bold
    return re.sub(r"_([^_]+)_", r"*\1*", line)  # Typst italic


def read_qmd_en_abstract() -> str:
    """Return the single-paragraph English abstract of makale_kisa.qmd as builder markup."""
    lines = (ROOT / "makale_kisa.qmd").read_text(encoding="utf-8").splitlines()
    start = next(i for i, s in enumerate(lines) if "[Abstract]]" in s)
    end = next(i for i in range(start, len(lines)) if lines[i].strip().startswith("*Keywords:*"))
    paras = [s.strip() for s in lines[start + 1 : end] if s.strip() and not s.strip().startswith("#")]
    if len(paras) != 1:
        raise ValueError(f"Expected one English abstract paragraph, found {len(paras)}")
    return re.sub(r"_([^_]+)_", r"*\1*", paras[0])  # Typst italic -> builder italic


class SrcDocBuilder(bd.DocBuilder):
    """DocBuilder with caption and reference spacing taken from the SRC template."""

    def table_caption(self, label: str, text: str):
        p = super().table_caption(label, "")
        for r in list(p.runs)[1:]:
            r._r.getparent().remove(r._r)
        pf = p.paragraph_format
        pf.space_before = bd.Pt(0)
        pf.space_after = bd.Pt(6)
        p.runs[0].font.size = bd.Pt(CAPTION_PT)
        bd.add_rich_runs(p, text, bd.BODY_FONT, CAPTION_PT)
        return p

    def figure(self, img_path: Path, width_cm: float, label: str, caption: str):
        super().figure(img_path, width_cm, label, "")
        p_cap = docx.text.paragraph.Paragraph(self.anchor.getprevious(), self.doc)
        p_cap.paragraph_format.space_after = bd.Pt(6)
        p_cap.runs[0].font.size = bd.Pt(CAPTION_PT)
        bd.add_rich_runs(p_cap, caption, bd.BODY_FONT, CAPTION_PT)

    def equation(self):
        super().equation()
        tbl = self.anchor.getprevious().getprevious()
        for r in tbl.findall(f".//{{{bd.W_NS}}}tc")[-1].iter(qn("w:r")):
            sz = r.find(f"{qn('w:rPr')}/{qn('w:sz')}")
            if sz is not None:
                sz.set(qn("w:val"), str(CAPTION_PT * 2))

    def add_src_table(self, *args, **kwargs):
        kwargs["font_pt"] = TABLE_PT
        return super().add_src_table(*args, **kwargs)

    def reference_entry(self, parts, doi_url=None):
        p = self._new_p()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.left_indent = bd.Cm(1.3)
        pf.first_line_indent = bd.Cm(-1.3)
        pf.space_before = bd.Pt(0)
        pf.space_after = bd.Pt(6)
        pf.line_spacing = 1.0
        for kind, txt in parts:
            r = p.add_run(txt)
            bd.set_run_font(r, bd.BODY_FONT, 11, italic=(kind == "i"))
        if doi_url:
            bd.add_hyperlink(p, doi_url, doi_url, bd.BODY_FONT, 11)

    def declaration(self, title: str, text: str):
        self.h1(title, numbered=False)
        return self.body_p(text)


def fmt_signed(val: float, dec: int = 2) -> str:
    sgn = "+" if val >= 0 else "−"
    return f"{sgn}{abs(val):.{dec}f}"


def build_omml_equations_short() -> list[etree._Element]:
    print("[1/3] Converting 4 display equations to native Word OMML via quarto pandoc...")
    md = "\n\n".join(f"$${eq}$$" for eq in EQUATIONS_LATEX)
    with tempfile.TemporaryDirectory() as td:
        md_p = Path(td) / "eqs.md"
        dx_p = Path(td) / "eqs.docx"
        md_p.write_text(md, encoding="utf-8")
        subprocess.run(
            ["quarto", "pandoc", str(md_p), "-f", "markdown", "-t", "docx", "-o", str(dx_p)],
            check=True,
        )
        with zipfile.ZipFile(dx_p) as z:
            xml = etree.fromstring(z.read("word/document.xml"))
        omaths = xml.findall(f".//{{{bd.M_NS}}}oMathPara")
        if len(omaths) != len(EQUATIONS_LATEX):
            raise RuntimeError(f"Expected {len(EQUATIONS_LATEX)} OMML equations, got {len(omaths)}")
        out = []
        for om in omaths:
            om_copy = copy.deepcopy(om)
            om_pr = om_copy.find(f"{{{bd.M_NS}}}oMathParaPr")
            if om_pr is None:
                om_pr = etree.Element(f"{{{bd.M_NS}}}oMathParaPr")
                om_copy.insert(0, om_pr)
            jc = om_pr.find(f"{{{bd.M_NS}}}jc")
            if jc is None:
                jc = etree.SubElement(om_pr, f"{{{bd.M_NS}}}jc")
            jc.set(f"{{{bd.M_NS}}}val", "left")
            for mr in om_copy.findall(f".//{{{bd.M_NS}}}r"):
                rpr = mr.find(f"{{{bd.W_NS}}}rPr")
                if rpr is None:
                    rpr = etree.Element(f"{{{bd.W_NS}}}rPr")
                    mr.insert(0, rpr)
                rf = rpr.find(f"{{{bd.W_NS}}}rFonts")
                if rf is None:
                    rf = etree.SubElement(rpr, f"{{{bd.W_NS}}}rFonts")
                rf.set(f"{{{bd.W_NS}}}ascii", "Cambria Math")
                rf.set(f"{{{bd.W_NS}}}hAnsi", "Cambria Math")
                sz = rpr.find(f"{{{bd.W_NS}}}sz")
                if sz is None:
                    sz = etree.SubElement(rpr, f"{{{bd.W_NS}}}sz")
                sz.set(f"{{{bd.W_NS}}}val", "21")
                szcs = rpr.find(f"{{{bd.W_NS}}}szCs")
                if szcs is None:
                    szcs = etree.SubElement(rpr, f"{{{bd.W_NS}}}szCs")
                szcs.set(f"{{{bd.W_NS}}}val", "21")
            out.append(om_copy)
        return out


def patch_short_template_zip(src_zip: Path, dst_zip: Path):
    """Reuse bd.patch_template_zip, then update the short-version title in footer2.xml."""
    with tempfile.TemporaryDirectory() as td:
        mid_zip = Path(td) / "mid.docx"
        bd.patch_template_zip(src_zip, mid_zip)
        old_title = (
            "Effect of lighting and shadow setups on Otsu thresholding and the role of "
            "illumination correction in smartphone-captured printed text images: A controlled comparison."
        )
        new_title = (
            "Effect of illumination correction on OCR character error rate in shadowed "
            "smartphone photographs: An exploratory experiment."
        )
        with zipfile.ZipFile(mid_zip, "r") as zin, zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                buf = zin.read(item.filename)
                if item.filename == "word/footer2.xml":
                    txt = buf.decode("utf-8")
                    assert old_title in txt, "Expected long title in footer2.xml"
                    buf = txt.replace(old_title, new_title).encode("utf-8")
                zout.writestr(item, buf)


def build_docx():
    ommls = build_omml_equations_short()

    manifest_df = pd.read_csv(DATA_DIR / "dataset_manifest.csv")
    si_shadow = pd.read_csv(DATA_DIR / "ocr_single_image.csv")
    si_bal = pd.read_csv(DATA_DIR / "ocr_single_image_balanced.csv")
    stats_df = pd.read_csv(DATA_DIR / "short_statistical_tests.csv")
    all_si = pd.concat([si_shadow, si_bal], ignore_index=True)

    print("[2/3] Assembling kısaversiondergiword.docx from official SRC template...")
    with tempfile.TemporaryDirectory() as td:
        patched_tpl = Path(td) / "tpl_short.docx"
        patch_short_template_zip(TEMPLATE_DOCX, patched_tpl)
        doc = docx.Document(str(patched_tpl))
        body = doc.element.body

        # --- Page 1 Section 0: Title, Authors (keep ORCID drawings), Affiliation ---
        p_title = docx.text.paragraph.Paragraph(body[1], doc)
        for r in list(p_title._p.findall(qn("w:r"))):
            p_title._p.remove(r)
        rt = p_title.add_run(SHORT_TITLE)
        bd.set_run_font(rt, bd.HEAD_FONT, 16, bold=False)

        orig_author_runs = body[3].findall(qn("w:r"))

        def orcid_run(src_run, orcid: str):
            if not orcid:
                return None
            run = copy.deepcopy(src_run)
            link = run.find(".//{http://schemas.openxmlformats.org/drawingml/2006/main}hlinkClick")
            rid = link.get(qn("r:id"))
            doc.part.rels[rid]._target = f"https://orcid.org/{orcid}"
            return run

        orcid_draw_1 = orcid_run(orig_author_runs[5], ORCID_KAYALARLIOGULLARI)
        orcid_draw_2 = orcid_run(orig_author_runs[14], ORCID_AKBAS)
        p_auth = docx.text.paragraph.Paragraph(body[3], doc)
        for r in list(p_auth._p.findall(qn("w:r"))):
            p_auth._p.remove(r)
        author_parts = [
            ([("Mehmet Çağdaş Kayalarlıoğulları", False), ("1", True), ("*", False)], orcid_draw_1),
            ([(", Furkan Akbaş", False), ("1", True)], orcid_draw_2),
        ]
        for parts, orcid_el in author_parts:
            if orcid_el is not None:
                parts = parts + [(" ", False)]
            for text, sup in parts:
                ra = p_auth.add_run(text)
                bd.set_run_font(ra, bd.HEAD_FONT, 11)
                if sup:
                    ra.font.superscript = True
            if orcid_el is not None:
                p_auth._p.append(orcid_el)

        p_aff = docx.text.paragraph.Paragraph(body[5], doc)
        for r in list(p_aff._p.findall(qn("w:r"))):
            p_aff._p.remove(r)
        r1 = p_aff.add_run("1")
        bd.set_run_font(r1, bd.HEAD_FONT, 9); r1.font.superscript = True
        r2 = p_aff.add_run(
            "İzmir Kâtip Çelebi University, Graduate School of Natural and Applied Sciences, "
            "Department of Software Engineering, 35620, İzmir, Türkiye"
        )
        bd.set_run_font(r2, bd.HEAD_FONT, 9)

        # Remove unused second Delft affiliation paragraph
        body.remove(body[6])

        def find_p(substr: str, start_idx: int = 0):
            for el in list(body)[start_idx:]:
                if el.tag == qn("w:p"):
                    txt = "".join(t.text or "" for t in el.findall(f".//{{{bd.W_NS}}}t"))
                    if substr in txt:
                        return el
            raise KeyError(f"Template paragraph not found: {substr}")

        def replace_p_text(el, new_text: str, font_name=bd.HEAD_FONT, size_pt=8.0, bold=None, justify=False):
            p = docx.text.paragraph.Paragraph(el, doc)
            for r in list(el.findall(qn("w:r"))):
                el.remove(r)
            rn = p.add_run(new_text)
            bd.set_run_font(rn, font_name, size_pt, bold=bold)
            if justify:
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        # --- Page 1 Section 1 Left Column ---
        replace_p_text(find_p("mehmet.cevik@ikcu.edu.tr"), "cagdaskaya@hotmail.com", bd.HEAD_FONT, 8.0)
        replace_p_text(find_p("Received:"), "Received: [Day Month Year]", bd.HEAD_FONT, 8.0)
        replace_p_text(find_p("Accepted:"), "Accepted: [Day Month Year]", bd.HEAD_FONT, 8.0)
        replace_p_text(find_p("Published:"), "Published: [Day Month Year]", bd.HEAD_FONT, 8.0)

        kw_hdr_idx = list(body).index(find_p("Keywords"))
        kw_els = [
            find_p("Engineering", kw_hdr_idx + 1),
            find_p("Technology", kw_hdr_idx + 1),
            find_p("Applied sciences", kw_hdr_idx + 1),
            find_p("Architecture", kw_hdr_idx + 1),
        ]
        kw_list = [kw[0].upper() + kw[1:] for kw in read_qmd_line("Keywords").rstrip(".").split(", ")]
        assert 3 <= len(kw_list) <= 5, f"Journal allows 3–5 keywords, got {len(kw_list)}"
        for el, kw in zip(kw_els, kw_list[:4]):
            replace_p_text(el, kw, bd.HEAD_FONT, 8.0)
        for el in kw_els[len(kw_list):]:
            body.remove(el)
        prev = kw_els[3]
        for kw in kw_list[4:]:
            extra = copy.deepcopy(kw_els[3])
            replace_p_text(extra, kw, bd.HEAD_FONT, 8.0)
            prev.addnext(extra)
            prev = extra

        # --- Page 1 Section 1 Right Column: Single-paragraph Abstract (150–300 words) ---
        abstract_text = read_qmd_en_abstract()
        abs_wc = len(abstract_text.replace("*", "").split())
        assert 150 <= abs_wc <= 300, f"Abstract word count {abs_wc} outside the SRC 150–300 limit!"
        print(f"      Abstract word count: {abs_wc} (SRC limit: 150–300) OK")

        abs_el = find_p("The abstract must clearly emphasize")
        replace_p_text(abs_el, "", bd.BODY_FONT, 10.0, justify=True)
        bd.add_rich_runs(docx.text.paragraph.Paragraph(abs_el, doc), abstract_text, bd.BODY_FONT, 10.0)
        # Keep the Abstract heading and text in the right column, as in the template; Word would
        # otherwise balance a long abstract across both columns.
        col_run = bd.OxmlElement("w:r")
        col_break = bd.OxmlElement("w:br")
        col_break.set(qn("w:type"), "column")
        col_run.append(col_break)
        abs_head_el = abs_el.getprevious()
        assert "Abstract" in "".join(abs_head_el.itertext())
        abs_head_el.find(qn("w:pPr")).addnext(col_run)

        abs_idx = list(body).index(abs_el)
        for el in list(body)[abs_idx + 2 : -1]:
            body.remove(el)
        final_sectPr = body[-1]

        b = SrcDocBuilder(doc, final_sectPr, ommls)

        # =====================================================================
        # 1. INTRODUCTION
        # =====================================================================
        b.h1("Introduction")
        b.body_p(
            "With the widespread availability of smartphone cameras, printed documents can be digitized "
            "with mobile devices alongside traditional desktop scanners (Burie et al., 2015). Optical "
            "character recognition (OCR) systems are commonly used to convert these photographs into "
            "searchable and editable text (Smith, 2007). Before recognition, binarization—separating "
            "ink pixels from paper background—plays a direct role in OCR accuracy, particularly when "
            "page illumination is degraded (Gonzalez & Woods, 2018; Sezgin & Sankur, 2004)."
        )
        b.body_p(
            "On uniformly illuminated, high-contrast pages, global thresholding methods often perform "
            "adequately (Otsu, 1979; Sezgin & Sankur, 2004). In smartphone photographs, however, "
            "directional lighting or occlusion by a hand or phone body frequently casts soft or "
            "sharp-edged shadows across the page (Bako et al., 2017; Jung et al., 2019). Under shadow, "
            "darkened paper gray levels approach or fall below illuminated ink levels (Gonzalez & "
            "Woods, 2018; Figure 3). Consequently, a "
            "single global threshold either labels large shadowed-paper areas as ink or, when lowered, "
            "erodes thin illuminated strokes (Gonzalez & Woods, 2018)."
        )
        b.body_p(
            "The primary research question is whether a pipeline combining Gaussian illumination "
            "correction (IC) with global Otsu reduces dictionary-disabled Tesseract 5.4.0 character error "
            "rate (CER) in shadowed smartphone photographs relative to a direct-grayscale pipeline. "
            "Because deskewing and thresholding occur in different orders, the primary comparison "
            "evaluates the total performance difference between the complete pipelines, not the "
            "isolated effect of illumination correction. In the secondary, exploratory comparison, "
            "the Gaussian-corrected Otsu pipeline is compared with uncorrected Otsu while retaining "
            "the same external-thresholding order."
        )
        b.body_p(
            "To examine these questions, a single-image evaluation pipeline operating directly on "
            "raw shadowed photographs was used at test time without pixel-level reference masks or "
            "image registration. CER was calculated from the original printed source texts, while "
            "reference masks were used only to select parameters on development pages. No novel "
            "algorithm is claimed. The main contribution is a quantitative comparison of the OCR "
            "performance of two pipelines across matched smartphone captures of identical printed "
            "pages under different lighting conditions. All data and scripts are openly archived "
            "in the accompanying repository."
        )

        # =====================================================================
        # 2. LITERATURE REVIEW
        # =====================================================================
        b.h1("Literature Review")
        b.body_p(
            "Document binarization methods are commonly grouped into global thresholding, local "
            "adaptive thresholding, and preprocessing-based illumination correction (Gonzalez & Woods, "
            "2018). Global Otsu thresholding selects a single intensity maximizing between-class "
            "variance (Otsu, 1979), but its threshold becomes fragile under uneven illumination and "
            "severe class imbalance (Kittler & Illingworth, 1985; Sezgin & Sankur, 2004)."
        )
        b.body_p(
            "Local adaptive methods compute pixel-specific thresholds from neighborhood statistics. "
            "Classical examples include Niblack (1986), based on local mean and standard deviation, and "
            "Sauvola and Pietikäinen (2000), which suppresses background noise on uniform regions. "
            "Although local thresholding handles shadows more flexibly than global Otsu, performance "
            "remains dependent on window size and sensitivity parameters (Sezgin & Sankur, 2004)."
        )
        b.body_p(
            "Preprocessing-based approaches explicitly model uneven illumination before thresholding. "
            "Lu et al. (2010) used iterative polynomial surface fitting to balance page backgrounds, "
            "while Bako et al. (2017) derived shadow maps from local-to-global background ratios for "
            "camera-captured documents. Jung et al. (2019) introduced a fast diffusion-based "
            "water-filling algorithm for shadow removal. Deep learning approaches—such as selectional "
            "auto-encoders (Calvo-Zaragoza & Gallego, 2019), conditional generative adversarial "
            "networks (Souibgui & Kessentini, 2022), and the BEDSR-Net document-shadow removal model "
            "(Lin et al., 2020)—achieve strong results, but are excluded here "
            "because of training-data requirements and our focus on training-free classical baselines."
        )
        b.body_p(
            "Studies on smartphone document capture and OCR also highlight illumination degradation "
            "as a major obstacle (Burie et al., 2015). Bloechle et al. (2024) focus on proposing a "
            "new binarization method, and Chaves et al. (2025) on comparing methods by quality, "
            "time, and memory. Contemporary assessments are supplied by Bloechle et al. (2024), "
            "Chaves et al. (2025), and Michalak and Okarma (2020). This study aims to complement "
            "those comparisons by measuring, in a "
            "reference-free setup with matched smartphone captures of the same printed pages, how "
            "classical division-based illumination correction affects OCR error relative to "
            "Tesseract's internal thresholding and uncorrected Otsu."
        )

        # =====================================================================
        # 3. MATERIALS AND METHODS
        # =====================================================================
        b.h1("Materials and Methods")

        b.h2("Dataset and Capture Protocol")
        b.body_p(
            "Ten original A4 printed text pages (S01–S10) representing diverse typographic layouts were "
            "prepared. Standard *Lorem ipsum* text was used to keep content uniform across pages while "
            "disabling dictionary correction during OCR. Pages varied in typeface (serif / sans serif), "
            "font size (9–15 pt), and line/character spacing (tight, semi-tight, normal, wide). Pages "
            "were printed on plain white A4 paper using an Epson L3550 printer in grayscale at 100% "
            "scale, backed by blank white A4 sheets to prevent show-through."
        )
        b.body_p(
            "Photographs were captured with an **iPhone 11** smartphone (3024 × 4032 px, *f*/1.8, "
            "flash off) mounted perpendicularly in a fixed rig. Auto-exposure and auto-white-balance "
            "remained enabled (Exchangeable image file format [EXIF] `ExposureMode = 0`, "
            "`WhiteBalance = 0`) to reflect typical mobile "
            "capture. Each page was photographed under three setups (10 × 3 = 30 images): **(1) Balanced "
            "Light** (ISO 50–64, 1/100 s), **(2) Soft / Gradient Shadow** (dimmed ambient light; ISO "
            "800–1000, 1/17–1/20 s), and **(3) Sharp Half-Page Shadow** (ISO 80–125, 1/50 s). The "
            "single desk lamp remained approximately 50 cm above the page in all three setups. "
            "The sharp half-page shadow was produced by placing low-translucency cardboard in front "
            "of the lamp. For soft shadow, no separate shadow-casting object was used; ambient light "
            "around the page was reduced while the illumination from the lamp retained a natural "
            "brightness gradient. This setup did not have the fixed sharp boundary of the sharp-shadow "
            "condition; the background range in Table 1 quantifies that gradient. Because "
            "dimmed lighting drove ISO up 12.5–20× and exposure time up 5–6×, *in addition to the "
            "shadow gradient, low-light and high-ISO image noise may also have influenced results "
            "under this setup; these effects were not measured separately*. Original HEIC images "
            "were converted to Q95 JPEG; this conversion may introduce additional compression loss "
            "(Gonzalez & Woods, 2018)."
        )
        b.body_p(
            "Pages S01 and S02 served strictly for development (parameter selection), while S03–S10 "
            "formed the test set. Table 1 summarizes EXIF settings and luminance statistics across "
            "the three setups. For the central part of each raw frame (10–90% of the width and "
            "14–84% of the height; 2419 × 2822 px), it reports the mean gray level at quarter scale "
            "and the background brightness range estimated with a Gaussian filter (σ = 31). In "
            "Figure 1, the raw S03 captures (a–c) are the inputs to the "
            "pipeline. Cropping, deskewing, and OCR are applied to every input; illumination "
            "correction appears only in the Gaussian and morphological IC + Otsu inputs, and the "
            "global Otsu step is skipped for direct grayscale. For binarized inputs, rotation "
            "follows binarization. The local mean and Sauvola inputs used under shadow are not "
            "shown in the diagram."
        )

        cond_info = [
            ("dengeli", "Balanced Light", "ISO 50–64", "1/100 s"),
            ("hafif", "Soft Shadow", "ISO 800–1000", "1/17–1/20 s"),
            ("belirgin", "Sharp Shadow", "ISO 80–125", "1/50 s"),
        ]
        t1_rows = []
        for ck, cname, iso_s, exp_s in cond_info:
            sub = manifest_df[manifest_df["condition"] == ck]
            rat = sub["bg_max"] / sub["bg_min"]
            t1_rows.append([
                cname,
                iso_s,
                exp_s,
                f"{sub['mean_gray'].mean():.1f} ± {sub['mean_gray'].std(ddof=1):.1f}",
                f"{int(sub['bg_min'].min())}–{int(sub['bg_max'].max())}",
                f"{rat.mean():.2f} ± {rat.std(ddof=1):.2f}",
            ])
        b.table_caption(
            "Table 1",
            "Capture settings and central-region luminance statistics of the 30-image dataset "
            "(10 A4 pages × 3 setups; iPhone 11, 3024 × 4032 px; BG ratio = max BG / min BG; mean ± SD).",
        )
        b.add_src_table(
            ["Lighting Setup", "ISO Range", "Exposure", "Mean Gray (± SD)", "BG Range", "BG Ratio (± SD)"],
            t1_rows,
            col_widths_pct=[21, 16, 16, 17, 14, 16],
        )
        b.body_p(
            "*Note:* Development set: S01 (12 pt Times New Roman, normal), S02 (9 pt Times New Roman, "
            "normal). Test set: S03 (15 pt, normal), S04 (11 pt, tight), S05 (12 pt, wide; low ink "
            "density), S06 (11 pt Arial, normal), S07 (9.5 pt Arial, tight), S08 (11 pt Georgia italic, "
            "normal), S09 (11 pt Cambria with headings, semi-tight), and S10 (mixed 9/11/14 pt).",
            space_after=4,
        )
        b.figure(
            FIG_DIR / "fig1_dataset_pipeline_en.png",
            15.6,
            "Figure 1",
            "Raw captures of sample page S03 under the three lighting setups (top row) and the "
            "four-step reference-free single-image OCR pipeline used in this study (bottom row; "
            "IC: Illumination Correction).",
        )

        b.h2("Compared Inputs and Illumination Correction")
        b.body_p(
            "Four core OCR inputs were generated for each cropped test image *I*(*x*, *y*); under "
            "shadow, two local thresholding methods were added as descriptive comparisons:"
        )
        b.list_item(
            "The cropped grayscale image was passed directly to Tesseract 5.4.0 without external "
            "binarization. According to the Tesseract User Manual, the default internal "
            "binarizer is Otsu, with adaptive Otsu and Sauvola options available since version 5.0.0 "
            "(Tesseract OCR Contributors, n.d.). In this study, direct grayscale represents the "
            "default internal binarization setting.",
            label="1. Direct Grayscale (Baseline):",
        )
        b.list_item(
            "A single global threshold *T*~Otsu~ maximizing between-class variance classifies pixels "
            "as ink (1) or paper (0) (Eq. 1; Otsu, 1979):",
            label="2. Uncorrected Global Otsu:",
        )
        b.equation()
        b.list_item(
            "Slowly varying background illumination *L̂*~*G*~(*x*, *y*) is estimated with a large "
            "Gaussian low-pass filter (*σ* = 100; on 8-bit `uint8` images with `ksize = (0, 0)`, "
            "OpenCV generates a 601 × 601 px kernel; Gonzalez & Woods, 2018). The division-based "
            "equalization using this estimate is conceptually related to the background-modeling "
            "approach of Lu et al. (2010) and the shadow-map approach of Bako et al. (2017). The "
            "image is divided pixel-wise in `float32` by *L̂*~*G*~(*x*, *y*) + *ε* (*ε* = 1), "
            "rescaled to [0, 255] via full min–max normalization, and binarized with global Otsu (Eq. 2):",
            label="3. Gaussian Illumination Correction + Otsu (Gaussian IC + Otsu):",
        )
        b.equation()
        b.list_item(
            "To verify that gains do not depend on a single background estimator, background "
            "illumination is alternatively estimated via morphological closing (*I* • *S*~*r*~) "
            "using an elliptical structuring element (*r* = 20, 41 × 41 px), followed by identical "
            "division, min–max normalization, and global Otsu (Eq. 3; Gonzalez & Woods, 2018):",
            label="4. Morphological Closing + Otsu (Morphological IC + Otsu):",
        )
        b.equation()
        b.list_item(
            "For each pixel, the mean *μ*(*x*, *y*) of a 51 × 51 px window was computed, and pixels "
            "with *I*(*x*, *y*) ≤ *μ*(*x*, *y*) − *C* (*C* = 14) were classed as ink (OpenCV "
            "`adaptiveThreshold`, `ADAPTIVE_THRESH_MEAN_C`; Gonzalez & Woods, 2018).",
            label="5. Local Mean Thresholding:",
        )
        b.list_item(
            "With local mean *μ* and standard deviation *s* over the same window, the threshold "
            "was *T* = *μ*[1 + *k*(*s*/*R* − 1)] (*k* = 0.20, *R* = 128), and pixels with *I* ≤ *T* "
            "were classed as ink (Sauvola & Pietikäinen, 2000).",
            label="6. Sauvola Thresholding:",
        )
        b.body_p(
            "Local mean and Sauvola parameters were fixed and, unlike *σ* and *r*, were not "
            "selected on the development pages; the comparison between methods is therefore not "
            "on an equal tuning footing."
        )
        b.h2("Parameter Selection")
        b.body_p(
            "To allow pixel-level comparison during parameter selection, shadowed images were "
            "aligned to the balanced-light frame of the same page using scale-invariant feature "
            "transform (SIFT) matching (Lowe, 2004), random sample consensus (RANSAC) homography "
            "estimation (Fischler & Bolles, 1981), and enhanced correlation coefficient (ECC) refinement (Evangelidis & Psarakis, 2008), and all "
            "frames were cropped to the same text body (2820 × 2935 px). The vertical limits of "
            "the inspection region were found by automatic text-line detection and corrected by "
            "hand on pages where lines were clipped. "
            "For parameter selection on development pages (S01–S02), a fixed region of interest "
            "(ROI, 1880 px wide, centered on the shadow transition boundary and spanning three to "
            "four full lines of text) and pixel F1 (the harmonic mean of precision and recall with "
            "ink pixels treated as the positive class) were used. Scale parameters (*σ* = 100, "
            "*r* = 20) were selected to maximize mean ROI pixel F1 against a reference mask "
            "automatically generated from the balanced-light capture via polynomial background "
            "flattening and Otsu thresholding (*σ* ∈ {25, 35, 45, 60, 80, 100, 130}; "
            "*r* ∈ {15, 20, 25, 30, 40, 50}), without direct optimization on OCR CER, and were "
            "held constant on test pages (S03–S10). Mean ROI F1 varied by less than 0.001 across "
            "all *r* candidates and all *σ* candidates at or above 60, so the selected values were "
            "not a sharp optimum within those grids. For every candidate value, ROI pixel F1 results "
            "on the development pages are provided in the open repository in "
            "`data/dev_parameter_grid.csv`."
        )

        b.h2("Evaluation Pipeline and Statistical Analysis")
        b.body_p(
            "**Reference-free single-image pipeline.** All test images (S03–S10) were processed without "
            "balanced-light reference captures or inter-image alignment. A fixed generic crop "
            "(2820 × 2935 px) removed the top ID strip and outer margins. Residual page tilt was "
            "estimated directly from each photograph using the horizontal projection-profile "
            "variance method documented in skew-detection literature (Hull, 1998), on a quarter-scale "
            "Gaussian-corrected, Otsu-binarized copy (±3° in 0.1° steps) and "
            "the same estimated angle was used for all OCR inputs of that image. In the Gaussian "
            "IC + Otsu pipeline, rotation followed external binarization; in the direct-grayscale "
            "pipeline, it preceded Tesseract's internal binarization."
        )
        b.body_p(
            "**OCR and CER metric.** Recognition used **Tesseract OCR 5.4.0** with the English Latin "
            "model (`lang=\"eng\"`) and dictionary modules disabled (`--oem 1 --psm 6 "
            "-c load_system_dawg=0 -c load_freq_dawg=0`). Both the raw Tesseract output and the original "
            "source text underwent the same normalization: every whitespace run (`\\s+`), including "
            "line breaks, tabs, and repeated spaces, was replaced by one ASCII space, and leading and "
            "trailing spaces were removed. Levenshtein edit distance (substitutions *S*~*c*~, "
            "deletions *D*~*c*~, insertions *I*~*c*~) between those normalized strings was then used "
            "to compute CER, in line with edit-distance-based OCR evaluation metrics "
            "(Eq. 4; Navarro, 2001; Neudecker et al., 2021):"
        )
        b.equation()
        b.body_p(
            "*N*~*c*~ is the number of characters in the normalized source text, and all edits in the "
            "numerator were counted on the same normalized strings. CER can exceed 100% when insertion "
            "errors dominate."
        )
        b.body_p(
            "**Primary and secondary tests.** The sole primary hypothesis states that *Gaussian IC + "
            "Otsu reduces CER relative to direct grayscale input*. It was tested under soft and sharp "
            "shadows across *n* = 8 paired test pages using two-sided **exact Wilcoxon signed-rank "
            "tests** (Wilcoxon, 1945) with a Bonferroni threshold (Dunn, 1961) "
            "*α* = 0.05/2 = 0.025 (smallest "
            "attainable exact *p* without ties at *n* = 8 is 2/2^8^ = 0.0078). Effect sizes report "
            "mean difference, raw median, **Hodges–Lehmann (HL)** estimate over all 36 Walsh pair "
            "averages (Hodges & Lehmann, 1963), and 10,000-resample (`seed = 42`) **95% percentile "
            "bootstrap confidence intervals (CIs)** for the mean difference (Efron, 1979). Because "
            "percentile bootstrap coverage can deviate from nominal levels at *n* = 8, CIs should be "
            "interpreted cautiously (Hesterberg, 2015)."
        )
        b.body_p(
            "**Secondary checks and software environment.** Gaussian IC vs. uncorrected Otsu, "
            "Morphological IC vs. grayscale and Otsu, and the balanced-light single-image control are "
            "reported as **secondary (exploratory)** checks; local mean and Sauvola results are "
            "descriptive only. No superiority test between Gaussian and "
            "morphological estimators is performed. Experiments ran in Python 3.12, "
            "OpenCV 5.0.0, NumPy 2.5.4 (Harris et al., 2020), Pandas 3.1.0 (McKinney, 2010), "
            "Matplotlib 3.11.2 (Hunter, 2007), Pillow 13.0.0, and `pytesseract` 0.3.13."
        )

        # =====================================================================
        # 4. RESULTS
        # =====================================================================
        b.h1("Results")

        b.h2("Primary Result: Illumination Correction Under Shadow")
        b.body_p(
            "Table 2 summarizes reference-free single-image CER across all three setups on test pages "
            "S03–S10. Figure 2 plots paired per-page shadow CER trajectories, and Table 3 lists all "
            "eight paired statistical comparisons. Differences between methods are reported in "
            "percentage points (pp)."
        )

        m_labels = {
            "grayscale": "Direct Grayscale",
            "otsu": "Global Otsu",
            "yerel": "Local Mean",
            "sauvola": "Sauvola",
            "gauss_otsu": "Gaussian IC + Otsu",
            "morph_otsu": "Morphological IC + Otsu",
        }
        t2_rows = []
        for ck, cname in [
            ("hafif", "Soft Shadow"),
            ("belirgin", "Sharp Shadow"),
            ("dengeli", "Balanced (Control)"),
        ]:
            methods = (
                ("grayscale", "otsu", "yerel", "sauvola", "gauss_otsu", "morph_otsu")
                if ck != "dengeli"
                else ("grayscale", "otsu", "gauss_otsu", "morph_otsu")
            )
            sub_c = all_si[
                (all_si["condition"] == ck)
                & (all_si["method"].isin(methods))
            ]
            min_m = sub_c.groupby("method")["cer_pct"].mean().min()
            for mk in methods:
                vals = sub_c[sub_c["method"] == mk]["cer_pct"]
                ms = f"{vals.mean():.2f} ± {vals.std(ddof=1):.2f}"
                if abs(vals.mean() - min_m) < 1e-9:
                    ms = f"**{ms}**"
                t2_rows.append([
                    cname,
                    m_labels[mk],
                    ms,
                    f"{vals.median():.2f}",
                    f"{vals.min():.2f}–{vals.max():.2f}",
                ])
        b.table_caption(
            "Table 2",
            "Reference-free single-image dictionary-disabled Tesseract 5.4.0 CER (%) summary on test "
            "pages S03–S10 (*n* = 8; lower is better; local mean and Sauvola are secondary exploratory "
            "descriptive comparisons without a superiority test against the Gaussian pipeline; "
            "balanced light is a secondary control).",
        )
        b.add_src_table(
            ["Lighting Setup", "OCR Input", "Mean ± SD (%)", "Median (%)", "Min–Max (%)"],
            t2_rows,
            col_widths_pct=[21, 27, 18, 14, 20],
            group_size=4,
        )

        b.body_p(
            "**Primary tests.** Under soft shadow, direct grayscale produced severe and variable errors "
            "(mean **57.93 ± 25.07%**, median 71.50%). Gaussian IC + Otsu lowered mean CER to "
            "**1.96 ± 2.63%** (median 0.73%), improving on **8/8** test pages (mean diff. **−55.97 pp**, "
            "HL = −54.96 pp, 95% CI [−71.84, −38.50], unadjusted exact Wilcoxon *p* = **0.0078** < 0.025). The difference was statistically significant at the Bonferroni-adjusted threshold."
        )
        b.body_p(
            "Under sharp half-page shadow, mean whole-page CER for direct grayscale was "
            "**44.92 ± 1.47%**. Under this condition, the direct-grayscale OCR output was only "
            "54.5–59.5% as long as the source text on the eight pages, and at least 96% of the edit "
            "operations were deletions; most of the error therefore stems from text that was not "
            "read at all. This aggregate CER does not locate errors within the page; the "
            "S03 qualitative example is merely consistent with a thresholding problem in the "
            "shadowed region. **Under sharp shadow, the Gaussian IC + Otsu pipeline produced "
            "lower whole-page CER than the direct-grayscale pipeline on all eight test pages.** "
            "Mean CER was 44.92% for direct grayscale and **2.50 ± 3.28%** for Gaussian IC + Otsu "
            "(median 0.77%; mean diff. **−42.42 pp**, HL = −43.13 pp, 95% CI [−44.85, −39.39], "
            "unadjusted *p* = **0.0078** < 0.025). This difference was also statistically significant at the Bonferroni-adjusted threshold. In both primary comparisons, the difference had "
            "the same direction on all eight pages, and the mean differences (−55.97 and −42.42 pp) "
            "correspond to 94–97% of the mean direct-grayscale CER."
        )
        b.body_p(
            "Local-thresholding results were presented only as secondary, exploratory descriptive "
            "comparisons. "
            "In Table 2, local mean produced **2.85%/2.57%** and Sauvola **3.69%/2.98%** mean CER "
            "under soft/sharp shadow, respectively; no superiority test against Gaussian IC + Otsu "
            "was performed."
        )
        b.figure(
            FIG_DIR / "fig2_cer_pages_en.png",
            15.6,
            "Figure 2",
            "Per-page reference-free single-image CER (%) across test pages S03–S10 under soft and "
            "sharp shadows for the four OCR inputs. Vertical light-blue lines show paired drops from "
            "direct grayscale to Gaussian IC + Otsu; a symmetric log (`symlog`) y-axis displays 0% cleanly.",
        )

        b.h2("Secondary Analyses: Uncorrected Otsu and Morphological Closing")
        b.body_p(
            "Table 3 shows that illumination correction produced a similar reduction not only "
            "relative to Tesseract's internal grayscale thresholding but also relative to external "
            "**uncorrected global Otsu** input. Under soft shadow, the mean difference between "
            "Gaussian IC + Otsu and external Otsu (64.29 ± 26.70%) was −62.33 pp (8/8 pages, "
            "*p* = 0.0078); under sharp shadow (46.35 ± 1.60%) it was −43.85 pp (8/8 pages, "
            "*p* = 0.0078) in favor of Gaussian IC + Otsu."
        )
        b.body_p(
            "Replacing Gaussian smoothing with **morphological closing** reproduced the same pattern: "
            "Morphological IC + Otsu reduced mean CER to **2.98 ± 3.20%** (soft) and **3.16 ± 4.28%** "
            "(sharp), improving over both grayscale and uncorrected Otsu on **8/8** pages (*p* = 0.0078 "
            "across all secondary pairs). The marked CER reduction was therefore of similar size with "
            "both background estimators examined; because only two estimators were tested, this "
            "observation cannot be generalized to other background-estimation methods."
        )

        role_en = {"birincil": "Primary", "ikincil": "Secondary"}
        comp_en = {
            "Yumuşak: Gauss AD + Otsu − Gri Düzey": "Soft: Gaussian IC − Grayscale",
            "Belirgin: Gauss AD + Otsu − Gri Düzey": "Sharp: Gaussian IC − Grayscale",
            "Yumuşak: Gauss AD + Otsu − Otsu": "Soft: Gaussian IC − Otsu",
            "Belirgin: Gauss AD + Otsu − Otsu": "Sharp: Gaussian IC − Otsu",
            "Yumuşak: Morfolojik AD + Otsu − Gri Düzey": "Soft: Morphological IC − Grayscale",
            "Belirgin: Morfolojik AD + Otsu − Gri Düzey": "Sharp: Morphological IC − Grayscale",
            "Yumuşak: Morfolojik AD + Otsu − Otsu": "Soft: Morphological IC − Otsu",
            "Belirgin: Morfolojik AD + Otsu − Otsu": "Sharp: Morphological IC − Otsu",
        }
        t3_rows = []
        for _, r in stats_df.iterrows():
            t3_rows.append([
                role_en[r["role"]],
                comp_en[r["comparison"]],
                f"{int(r['n_improved'])}/8",
                fmt_signed(r["mean_diff"], 2),
                fmt_signed(r["median_diff"], 2),
                fmt_signed(r["hl_estimate"], 2),
                f"[{fmt_signed(r['boot_ci_low'], 2)}, {fmt_signed(r['boot_ci_high'], 2)}]",
                f"{r['exact_wilcoxon_p']:.4f}",
            ])
        b.table_caption(
            "Table 3",
            "Paired reference-free single-image CER (%) differences under shadow (S03–S10, *n* = 8; "
            "Impr. = number of pages on which CER decreased; "
            "negative values favor the first method; Bonferroni *α* = 0.025 for the two primary "
            "tests). HL is the Hodges–Lehmann estimate; the 95% CI is a percentile bootstrap interval "
            "for the mean page-level CER difference, from 10,000 resamples of the differences in the "
            "available photographs. Because only one photograph was taken for each page–condition, "
            "these intervals do not separately estimate same-page same-condition recapture "
            "variability. All *p*-values are "
            "unadjusted exact Wilcoxon *p*-values; the Bonferroni "
            "threshold applies only to the two primary tests, secondary comparisons are "
            "exploratory, and no multiple-comparison correction was applied to them.",
        )
        b.add_src_table(
            ["Type", "Comparison (CER Diff.)", "Impr.", "Mean (pp)", "Median", "HL", "95% CI (mean diff.)", "*p*"],
            t3_rows,
            col_widths_pct=[13, 30, 8, 9, 10, 9, 13, 8],
            font_pt=8.5,
        )

        b.h2("Balanced-Light Control and Qualitative Example")
        b.body_p(
            "In the **balanced-light single-image control** (S03–S10; no added shadow), mean CER was **6.13 ± 6.00%** "
            "(median 3.91%) for direct grayscale, **6.01 ± 8.56%** (median 1.41%) for global Otsu, "
            "**1.74 ± 3.27%** (median 0.51%) for Gaussian IC + Otsu, and **1.94 ± 2.58%** (median "
            "0.76%) for Morphological IC + Otsu. Otsu's large SD stemmed mainly from **S05** "
            "(22.77%) and **S04** (15.68%), where Gaussian IC achieved 0.00% and 0.68%. "
            "Across the seven non-S05 pages, differences narrowed (grayscale 4.39%, Otsu 3.61%, "
            "Gaussian 1.99%, morphological 2.21%). Excluding S04 and S05 together reversed the "
            "ranking: mean CER fell to 1.60% for uncorrected Otsu and 2.21% for Gaussian IC + Otsu. "
            "Uncorrected Otsu scored lower than Gaussian on "
            "S09 (0.53% vs. 1.14%) and S10 (5.64% vs. 9.69%). The contributions of ink density, spacing, and "
            "background variation to these differences were not tested separately. The background "
            "is also not fully uniform under this setup (per-page background ratio 1.49–1.61), "
            "and page-level values are sensitive to the image-processing pipeline (see "
            "Limitations)."
        )
        b.body_p(
            "Figure 3 provides a qualitative correction example consistent with the result on "
            "sharp-shadow test page S03. On the raw grayscale profile (panel a), global Otsu "
            "(*T* = 143) sits above the shadowed paper region in this profile, turning the displayed "
            "right-hand strip black (panel d; full-page single-image CER = 46.54%). After "
            "Gaussian correction (panel b), the background flattens in the inspected section and the "
            "Otsu threshold on the normalized [0, 255] scale (*T* = 109; not directly comparable to the raw scale) "
            "provides clear ink–background separation in that section (panel e; full-page CER = 0.38%). "
            "This single section does not establish the mechanism across all pages."
        )
        b.figure(
            FIG_DIR / "fig3_qualitative_en.png",
            15.0,
            "Figure 3",
            "Qualitative example on sharp-shadow test page S03: (a) raw-scale 1D luminance profile and "
            "global Otsu threshold (*T* = 143), (b) normalized [0, 255] profile after Gaussian IC and "
            "updated Otsu threshold (*T* = 109; the two scales are not directly comparable), and (c–e) "
            "raw grayscale, uncorrected Otsu, and Gaussian IC + Otsu strips with full-page single-image "
            "CER values. (a–b) profiles are averages of five rows around row 910 in the cropped image "
            "(rows 908–912; x = 480–2360 pixels).",
        )

        # =====================================================================
        # 5. DISCUSSION
        # =====================================================================
        b.h1("Discussion")

        b.h2("Interpretation and Mechanism")
        b.body_p(
            "In the primary comparison, Gaussian IC + Otsu reduced CER relative to direct grayscale "
            "by approximately 56 percentage points under soft shadow and 42 percentage points under "
            "sharp shadow. The intensity profiles of the S03 example in Figure 3 show "
            "that, before correction, the gray levels of the shadowed paper overlap with those of "
            "illuminated text. After Gaussian correction, ink–background separation improved in the "
            "inspected section, but the contribution of this local change to the full-page CER "
            "reduction was not measured. The morphological IC + Otsu pipeline separately yielded "
            "low mean CER under soft and sharp shadow (2.98% and 3.16%, respectively), but those "
            "values do not show that the same thresholding mechanism operated. "
            "In the primary comparison, deskew rotation occurred after external binarization in "
            "the Gaussian IC + Otsu pipeline but before Tesseract's internal binarization in the "
            "direct-grayscale pipeline. Thus, the measured CER difference belongs to the complete "
            "pipelines and the contribution of operation order is not isolated. The secondary "
            "comparison between Gaussian IC + Otsu and uncorrected external Otsu keeps the external "
            "thresholding order the same and therefore provides supporting but exploratory "
            "evidence for the combined contribution of the illumination-correction steps; the "
            "separate contributions of division and min–max scaling were not measured. According "
            "to the Tesseract User Manual, the engine's default internal binarizer is global Otsu "
            "(Tesseract OCR Contributors, n.d.). Since Tesseract 4, this binary image is used for "
            "line and block segmentation rather than for character recognition, which operates on "
            "the grayscale image (Sachunsky, 2020). That the direct-grayscale output under sharp "
            "shadow was only 54.5–59.5% as long as the source text is consistent with text lines "
            "in the shadowed region being missed during segmentation; however, because the "
            "engine's intermediate mask was not exported, this mechanism was not directly verified."
        )
        b.body_p(
            "Local mean and Sauvola also produced low mean CER under shadow (Table 2). Under soft "
            "shadow, mean CER was 1.96%, 2.85%, and 3.69% for Gaussian IC + Otsu, local mean, and "
            "Sauvola, respectively; under sharp shadow, the corresponding values were 2.50%, 2.57%, "
            "and 2.98%. These small descriptive differences do not establish superiority or equivalence."
        )
        b.body_p(
            "In the balanced-light control, mean CER of Gaussian IC + Otsu (1.74%) was lower than "
            "that of uncorrected Otsu (6.01%), but uncorrected Otsu was better on S09 and S10. The "
            "difference depends largely on a few pages and is sensitive to the image-processing "
            "pipeline. Because the background is not fully uniform either, the observed Otsu "
            "errors cannot be considered independent of illumination. This descriptive control is "
            "therefore insufficient to show that illumination correction is beneficial, or always "
            "harmless, when no shadow is added."
        )

        b.h2("Comparison with Previous Studies")
        b.body_p(
            "The high OCR error from uncorrected global Otsu on unevenly illuminated document "
            "photographs is consistent with the literature trend. In this study, the same global "
            "threshold after Gaussian illumination correction produced low CER under both shadows. "
            "On 176 "
            "such photographs of *Lorem ipsum* text, Michalak and Okarma (2020) reported OCR "
            "F-measures with Tesseract 4 of 0.68 for global Otsu and 0.94 for Sauvola. On the same "
            "WEZUT dataset, Bloechle et al. (2024) reported character F-scores with Google Vision "
            "OCR of 73.48% for global Otsu, 99.86% for Sauvola, and 99.93% for their adaptive "
            "ZigZag method. In the present study, CER under shadow was likewise far higher for "
            "uncorrected global Otsu (64.29% and 46.35%) than for local mean, Sauvola, or the "
            "illumination-corrected Otsu pipeline (1.96–3.69%). Because the metrics (F-measure and CER), OCR engines, cameras, and "
            "datasets differ, the values cannot be compared directly; the comparison applies only "
            "to the direction of the effect."
        )
        b.body_p(
            "The similarly high CER from direct grayscale input and uncorrected Otsu indicates that "
            "preprocessing shadowed smartphone images warrants consideration before direct Tesseract "
            "input. Because adaptive methods perform well in the literature and local "
            "methods produced CER close to Gaussian correction here, our contribution is not the "
            "superiority of a particular method but a measurement of the OCR effect of a pipeline "
            "that processes each test photograph without a reference image, on matched smartphone "
            "captures. During parameter selection, reference masks were generated from "
            "balanced-light development images; during testing, source texts were used to compute "
            "CER. Compared with broad assessments of binarization methods for "
            "photographed documents across multiple mobile devices, quality, time, and memory "
            "(Chaves et al., 2025), the present results are limited to one device and eight test "
            "pages."
        )

        b.h2("Limitations")
        b.body_p("Nine limitations frame the interpretation of these results:")
        b.list_item(
            "All captures used one iPhone 11, one printer, plain white A4 paper, and a fixed "
            "perpendicular rig; free-angle handheld perspective distortion and curved book pages were "
            "not tested.",
            label="• Single device and fixed setup:",
        )
        b.list_item(
            "The test set contains *n* = 8 pages, with only one photograph for each "
            "page–lighting-condition combination. All *p*-values and CIs should therefore be "
            "interpreted as exploratory. The Table 3 bootstrap CIs are based on page-level CER "
            "differences from the available photographs; variability from recapturing the same "
            "page under the same condition could not be estimated separately in this design.",
            label="• Small sample, single capture, and exploratory scope:",
        )
        b.list_item(
            "*Lorem ipsum* Latin text standardized pages, so diacritic-rich real-world documents "
            "(e.g., Turkish) require separate validation.",
            label="• Synthetic text content:",
        )
        b.list_item(
            "Only dictionary-disabled Tesseract 5.4.0 was evaluated; other OCR engines or "
            "dictionary-assisted pipelines may behave differently. The direct grayscale condition "
            "represents the default internal binarization setting.",
            label="• Single OCR engine:",
        )
        b.list_item(
            "Dimmed lighting elevated ISO to 800–1000 and exposure to 1/17–1/20 s, confounding "
            "gradient shadow effects with sensor noise.",
            label="• ISO confounding in soft shadow:",
        )
        b.list_item(
            "The three conditions were not captured in randomized order but as balanced, sharp-shadow, "
            "then soft-shadow conditions over approximately 20 minutes. Therefore, condition effects "
            "were not separated from camera, paper, or lamp changes that could occur over time.",
            label="• Non-randomized capture order:",
        )
        b.list_item(
            "Parameters *σ* = 100 and *r* = 20 were selected on development pages (S01–S02) using "
            "mean ROI pixel F1 against an automatically generated balanced-light reference mask "
            "rather than direct OCR CER (*σ* ∈ {25, 35, 45, 60, 80, 100, 130}; "
            "*r* ∈ {15, 20, 25, 30, 40, 50}). The reference masks were generated automatically; "
            "therefore F1 is a proxy metric and does not directly measure true error boundaries.",
            label="• Hyperparameter tuning:",
        )
        b.list_item(
            "Local mean and Sauvola were reported only as descriptive secondary comparisons under "
            "shadow, without superiority tests; runtime benchmarks and deep learning models lie "
            "outside the scope of this study.",
            label="• Excluded methods:",
        )
        b.list_item(
            "Under balanced light, mean CER across all eight pages differs between pipelines: 10.16% "
            "and 2.26% for Otsu and Gaussian IC + Otsu, respectively, in the aligned-image pipeline, "
            "versus 6.01% and 1.74% in the single-image pipeline. Excluding S05 changes the ranking "
            "between pipelines, and the pipelines also differ in registration, cropping, and deskew "
            "processing (Section 3.4); stepwise ablation therefore cannot identify the responsible "
            "preprocessing step. The mean advantage of Gaussian IC + Otsu over direct grayscale "
            "under shadow was retained in both pipelines.",
            label="• Sensitivity to the image pipeline:",
        )

        # =====================================================================
        # 6. CONCLUSIONS
        # =====================================================================
        b.h1("Conclusions")
        b.body_p(
            "In this single-device (iPhone 11), fixed-setup, eight-test-page exploratory experiment, "
            "the pipeline combining Gaussian illumination correction and Otsu thresholding "
            "produced a lower CER than the direct-grayscale input pipeline in shadowed smartphone "
            "photographs. Under the reference-free single-image evaluation, the difference had the "
            "same direction on all eight "
            "test pages. This finding reflects the overall performance difference between two "
            "complete pipelines; the separate contributions of operation order and preprocessing "
            "steps were not isolated."
        )
        b.body_p(
            "The reduction relative to uncorrected Otsu and the local-thresholding results were "
            "secondary and exploratory. Because balanced-light "
            "page-level results are sensitive to the image-processing pipeline, no firm conclusion "
            "about the benefit of correction can be drawn under that condition."
        )
        b.body_p(
            "The results should be interpreted within the limits of one device, a fixed capture "
            "setup, synthetic-text pages, one OCR engine, and a small test sample. Future studies "
            "should isolate the contributions of individual processing steps in controlled "
            "comparisons and evaluate different cameras, handheld images, real documents, and "
            "additional OCR engines."
        )

        # =====================================================================
        # BACK MATTER (unnumbered sections in SRC template order)
        # =====================================================================
        b.declaration(
            "Authorship Contribution Statement",
            "Both authors (Mehmet Çağdaş Kayalarlıoğulları and Furkan Akbaş) contributed equally to "
            "the conceptualization, dataset preparation, software implementation, experimental "
            "evaluation, and manuscript preparation. Both authors have read and approved the final "
            "manuscript.",
        )
        b.declaration("Conflict of Interest", "The authors declare no conflict of interest.")
        b.declaration(
            "Ethical Statement",
            "This study involves no human or animal participants and relies exclusively on original "
            "text sheets printed by the authors; ethical approval is not required.",
        )
        b.declaration("Acknowledgments", "This research received no external funding.")
        p_data = b.declaration(
            "Data Availability",
            "The 30-image dataset, source texts, development reference masks, alignment, "
            "mask-generation, OCR, and statistics scripts, and CSV outputs are openly available at ",
        )
        repo_url = "https://github.com/cagdaskayalar/EffectofIlluminationCorrection"
        bd.add_hyperlink(p_data, repo_url, repo_url, bd.BODY_FONT, 11)
        rd = p_data.add_run(".")
        bd.set_run_font(rd, bd.BODY_FONT, 11)
        b.declaration(
            "Declaration of Generative AI Use",
            "In preparing this work, the authors used generative AI tools (Google Antigravity/Gemini "
            "and GitHub Copilot) for drafting and language editing of the text, Turkish–English "
            "consistency, writing analysis and document-generation scripts, and checking numerical "
            "consistency. Both authors read and verified all content, approved the final version, "
            "and take full responsibility for the publication.",
        )

        # =====================================================================
        # REFERENCES (33 alphabetized APA 7 entries with clickable DOIs/URLs)
        # =====================================================================
        b.h1("References", numbered=False)
        for parts, doi_url in REFERENCES_SHORT_APA7:
            b.reference_entry(parts, doi_url)

        doc.save(str(OUT_DOCX))
    print(f"[3/3] Saved {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_docx()
