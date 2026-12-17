# HSF-HD | A Generative Dynamics Framework for Intelligence

[简体中文](README.zh-CN.md) · [Working outline](OUTLINE.md) · [Editorial handoff](golas.md)

XuEn's Chinese manuscript explores how activity changes the future choices available to a resource-limited system and how feedback helps the system decide which changes to retain.

The project follows [new_outline.md](new_outline.md). The current TeX sources contain headings and labels for three volumes, ten parts, 60 chapters and six appendices. The 327 main sections and 28 appendix sections await drafting. The root PDF remains the original edition. Its source is preserved in [hsf_hd.tex.bak](hsf_hd.tex.bak).

## Editing and builds

Use Python 3.9+, Make, XeLaTeX and latexmk with ctex and TikZ. The A4 ElegantBook entry point is [hsf_hd.tex](hsf_hd.tex). Edit the manuscript in frontmatter/, chp/ and appendices/.

|Command|Result|
|---|---|
|make progress|Refresh OUTLINE.md, [progress.csv](progress.csv) and [dependencies.xml](dependencies.xml) after edits.|
|make check|Verify the original source checksum, structure and reports.|
|make draft|Preview incomplete chapters in build/hsf_hd.pdf.|
|make pdf|Replace the root PDF once the front matter, section lengths and illustrations pass the release checks.|
|make clean|Remove build/ only.|

## Credits and license

Author: XuEn. The project uses [ElegantBook on GitHub](https://github.com/ElegantLaTeX/ElegantBook) and [CTAN](https://ctan.org/pkg/elegantbook). Thanks to sikouhjw, syvshc, ChinaTeX and LaTeX Studio. See [License](License) for the LaTeX Project Public License and [Chinese credits](README.zh-CN.md) for attribution.
