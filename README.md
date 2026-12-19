# 智能的生成式动力学架构 · HSF-HD

XuEn · 全息语义场与层级化动力学

[中文说明](README.zh-CN.md) · [Review record](审校记录.md) · [Writing guide](HSF_HD重构指导文件.md) · [Outline](outline.md) · [Mathematics](HSF_HD数学体系重构纲要.md)

Volume I develops feasible state-network dynamics under finite constraints. Volume II covers learning, interaction, scales, general intelligence, dissipation and conditional field models. Volume III tests the scope of cross-carrier comparisons, proposes falsifiable language-model experiments and examines implementable control. The manuscript includes all 65 chapters, 6 appendices and 394 numbered sections. The 14 PDFs in `pdf/` include the collected edition, eleven individual parts, an appendix volume and a separate illustrated guide. Use the collected PDF for links across parts.

## Rebuild

Use Python 3.9+, Make, XeLaTeX, latexmk and a full TeX Live installation. The included ElegantBook class is retained. The supplied PDFs use the A4 book fallback in `frontmatter/preamble.tex` with Noto Serif, Sans and Sans Mono CJK SC because the complete Chinese class dependencies were unavailable. To force that fallback define `\def\UsePortable{1}` at the top of the preamble. Fonts and classes affect pagination.

```sh
make progress
make check
python3 scripts/review.py --strict
make draft
python3 scripts/editions.py
for f in part01 part02 part03 part04 part05 part06 part07 part08 part09 part10 part11 appendices
do
  latexmk -bibtex- -xelatex -halt-on-error -outdir=build "$f.tex" || exit 1
done
python3 scripts/examples.py
python3 scripts/schedules.py
```

Run `python3 scripts/review.py --strict --part 10` or pass `--chapter D` for an individual appendix. Optional checks of the thirteen built PDFs and logs require PyMuPDF and run with `python3 scripts/verify_pdfs.py`. Section counts, provenance and PDF checks are in `progress.csv`, `dependencies.xml` and `pdf_checks.csv`. Numbered references to other parts in standalone copies are resolved by rerunning the edition script after building the collected edition.

The two calculation scripts exercise the six cases in Appendix C and the schedules in Appendix D. They require only the Python standard library. The records in `experiments/` are planning templates. No model tests are reported as having been run. Read Chapters 15 and 17 alongside C.6 and C.2, then Chapter 59 alongside Appendix D.

The original TeX is preserved as `hsf_hd.tex.bak`. Use explicit Make targets. The default publication target writes the root PDF. This review edition awaits author sign-off.


## Illustrated edition

All 71 chapters including appendices have at least two numbered figures. The book has 165 numbered figures and three unnumbered part openers. The 19 additions use the prefix fig:legacy-. The gallery selects 71 editable diagrams with the prefix fig:plus. See figure/底稿插图落实表.csv for source labels and page locations. The companion gallery matches the printed page numbers in the collected edition. After completing the rebuild above, regenerate the gallery and run the following checks. The PDF checks and figure index require PyMuPDF.

    python3 scripts/gallery.py
    latexmk -bibtex- -xelatex -halt-on-error -outdir=build gallery.tex
    python3 scripts/verify_pdfs.py
    python3 scripts/check_gallery.py
    python3 scripts/legacy.py
