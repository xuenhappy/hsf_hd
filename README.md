# HSF-HD | A Generative Dynamics Framework for Intelligence

[简体中文](README.zh-CN.md) · [Working outline](OUTLINE.md) · [Editorial handoff](golas.md)

How can activity in a system with finite resources change which states it can reach later? What evidence distinguishes a lasting trace, feedback toward a target, and an active search for information?

XuEn’s Chinese book *A Generative Dynamics Framework for Intelligence* develops Holographic Semantic Fields and Hierarchical Dynamics (HSF-HD) around that question. It distinguishes the relations that constrain activity from the content those relations carry. Activity can change the relations themselves. The book asks what gets retained, who can use it, how much that costs, and which observations would rule out a proposed mechanism.

## Read Part I

[Full outline and source map](OUTLINE.md)

1. [How intelligence emerges](chp/01.tex) derives how activity changes structure, how feedback modifies a response, and when a probe improves a later decision.
2. [System boundaries](chp/02.tex) follows the same trail from the perspective of an ant, a colony, and a colony together with the ground that carries its traces.
3. [Resource budgets](chp/03.tex) compares devices with equal energy budgets but different peak power, then checks storage, communication, and replenishment against a deadline.
4. [Effective state spaces](chp/04.tex) derives a finite-resolution covering bound and compares two sixteen-state systems that can solve different tasks.

## Part II · Form, content and structure

[Chapter 5](chp/05.tex) defines positions, relations and local content. It derives error bounds for selective resets and approximations on different time scales.

[Chapter 6](chp/06.tex) constructs a disjoint union of state spaces indexed by structure. It examines changes of basis, transfer of state across modes, and the evolution of update rules.

[Chapter 7](chp/07.tex) tests whether a joint response requires a higher-order relation. [Chapter 8](chp/08.tex) develops sections, parallel transport and shared observations across heterogeneous nodes.

[Chapter 9](chp/09.tex) derives Fisher metrics for Bernoulli trials and Gaussian covariance matrices. [Chapter 10](chp/10.tex) compares language, vision and group decisions under a common protocol and asks which internal distinctions survive observation.

## Part III · Unified dynamics of open complex systems

[Chapter 11](chp/11.tex) derives the port power balance from mechanical and electrical measurements. [Chapter 12](chp/12.tex) couples activity to structure and uses independent perturbations to distinguish interconnection, shared storage, cross-dissipation and common inputs.

[Chapter 13](chp/13.tex) tracks frictional heating in a slider and separates heat, entropy production and information gain. [Chapter 14](chp/14.tex) derives boundary power and compares diffusion with wave propagation. [Chapter 15](chp/15.tex) bounds active time and tests whether apparent transitions arise from changes in stability, noise or a readout threshold.

## The three volumes

The plan spans ten parts, 60 chapters and 327 main sections, plus 28 sections in six appendices. Volume I builds a model of open systems from measurable constraints. Volume II examines memory, structural change, observation and control, then tests the additional assumptions needed for four geometric equations. Volume III compares biological, collective and artificial systems. Its [ten predictions for language models](OUTLINE.md#experiments) are proposed tests with explicit failure criteria.

The [full book draft](output/pdf/hsf_hd.pdf) includes the opening essays and all 80 sections of Volume I (Chapters 1–15). Editorial review is pending. Chapters 16–60 and appendices A–F contain headings for planned material. The [editorial handoff](golas.md) indexes the project’s reference materials.

## Editing and builds

Use Python 3.9+, Make, XeLaTeX and latexmk with ctex and TikZ. The A4 ElegantBook entry point is [hsf_hd.tex](hsf_hd.tex). Edit the manuscript in frontmatter/, chp/ and appendices/.

|Command|Result|
|---|---|
|make progress|Refresh [progress.csv](progress.csv) and [dependencies.xml](dependencies.xml) after edits.|
|make check|Verify the original source checksum, structure and reports.|
|make draft|Build the full working edition in build/hsf_hd.pdf, including planned sections.|
|make pdf|Replace the root PDF once the front matter, section lengths and illustrations pass the release checks.|
|make clean|Remove build/ only.|

## Credits and license

Author: XuEn. The project uses [ElegantBook on GitHub](https://github.com/ElegantLaTeX/ElegantBook) and [CTAN](https://ctan.org/pkg/elegantbook). Thanks to sikouhjw, syvshc, ChinaTeX and LaTeX Studio. See [License](License) for the LaTeX Project Public License and [Chinese credits](README.zh-CN.md) for attribution.
