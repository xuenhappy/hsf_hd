# 智能的生成式动力学架构

全息语义场与层级化动力学（HSF-HD） · XuEn

书稿以“有限约束下的状态网络演化动力学”为主线。卷一从资源限制出发，建立网络的可行演化和局部可实施性。卷二从组织改写、多尺度闭合和可观测能力出发，进入连续物理模型和有附加条件的几何场模型。卷三以跨载体干预、语言模型的十项待检验预测和可控工程实现来限定共同规律的适用范围。

## 阅读

- `pdf/` 内含十一册分篇 PDF、附录分册和贯通全书的合订插图版。分篇保留全书的章、节编号，部分跨篇引用只显示编号。需要跨篇跳转时使用合订稿。
- `hsf_hd.tex` 为全书入口。三卷十一篇的 65 章和附录 A–F 均有正文。364 节正文与附录 30 节按同一标准计量。
- `part01.tex` 至 `part11.tex` 为分篇入口，`appendices.tex` 为附录入口。第一册含前言和符号说明，卷首导读放在各卷首篇。
- `HSF_HD重构指导文件.md` 确定工程和审读规则，`outline.md` 确定卷篇章节及目标，`HSF_HD数学体系重构纲要.md` 给出推导依据与文献线索。数字式号及 N 系列是纲要索引，书稿局部公式按章编号。检索原章请用目录末尾的 O 编号和不可变底本 `hsf_hd.tex.bak`。
- `审校记录.md` 记录本次核查范围。节级数据见 `progress.csv`，依赖、出处和稿件指纹见 `dependencies.xml`。章合计和图数在同一章的各行重复，统计时按章去重。人工签审单列。

## 构建

使用 Python 3.9 或更新版本、Make、XeLaTeX 和 latexmk。需要 TikZ、AMS 数学宏包、fontspec、titlesec、fancyhdr、caption、enumitem、needspace、tabularx 等常用宏包。随包提供原 ElegantBook 类。在本次编译环境中，完整中文类依赖缺失，故使用 A4、11pt 的 book 兼容排版以及 Noto Serif CJK SC、Noto Sans CJK SC、Noto Sans Mono CJK SC 字体。完整 TeX 环境的自动选择逻辑见 `frontmatter/preamble.tex`。不同的类、字体或版本可能导致重新分页。

在项目根目录执行以下命令。构建输出写入 `build/`。交付 PDF 单独保存在 `pdf/`，不会被 `make clean` 清除。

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

## 复核与维护

- 逐篇检查可用 `python3 scripts/review.py --strict --part 10`。逐章检查示例为 `python3 scripts/review.py --strict --chapter 59` 或 `python3 scripts/review.py --strict --chapter D`。可选的 `python3 scripts/verify_pdfs.py` 需要 PyMuPDF，检查 13 份本地构建及其日志。字体环境变化可能导致重新分页。
- `scripts/editions.py` 根据目录重建合订入口与分册入口，不改章节正文。更新正文中的引用后，先生成合订版取得各章的辅助文件，再运行一次入口脚本并重编分册。若要强制使用兼容类，可在 `frontmatter/preamble.tex` 最前面加入 `\def\UsePortable{1}`。
- 第一卷第 15 章与 C.6、第二卷第 17 章与 C.2、第 27 章与 C.4、第 39–40 章与 C.1、C.3 可对读。C.5 对应第 29、31 章。附录 C 的六项基础计算与 D.2 的计数脚本只用 Python 标准库，复算输出见 `checks/examples.json` 和 `checks/schedules.json`。两项脚本不调用语言模型。
- 预测 P1–P10 的登记草案与空白记录见 `experiments/`。第 59 章与附录 D 给出基线、配平、判据与未决条件。登记表中未填的运行结果为待测项。
- `make draft` 只在构建目录生成合订 PDF。默认发布目标会写入工程根目录的 PDF，人工签审前请使用上述显式目标。本交付没有记录作者签审或向远端仓库发布。



## 底稿插图的迁移与复建

全书 165 幅编号图，正文各章与附录各章至少两幅。另有三页篇首意象。图册选取每章一幅，共 71 幅，复用 fig:plus 开头的 TikZ 源码。图册不计入合订本图数。

- [落实表](figure/底稿插图落实表.csv) 按旧图索引列出新图号、印刷页码、PDF 页序、章节源文件与标签。[原评估表](figure/底稿插图迁移表.csv) 保留建议和依据。原稿索引中的路径指向历史仓库。
- 本轮的 19 幅正文图直接保存在相应章节中，搜索 fig:legacy- 即可定位。18 幅使用 TikZ 重新绘制，另 1 幅将两张苹果图放入同一幅对照图。三页篇首由 frontmatter/plates.tex 控制。五张沿用的底稿 PNG 已放入 figure/，编译无需拉取远程图片。
- 横版图册的问题见 figure/questions.txt，页码见 figure/guide.csv。先按前文构建合订本和分册，再运行以下命令同步图册、更新页码和核对 PDF。校验与定位脚本需要 PyMuPDF。

    python3 scripts/gallery.py
    latexmk -bibtex- -xelatex -halt-on-error -outdir=build gallery.tex
    python3 scripts/verify_pdfs.py
    python3 scripts/check_gallery.py
    python3 scripts/legacy.py
