# 智能的生成式动力学架构

[English](README.md) · [写作目录](OUTLINE.md) · [交接说明](golas.md)

一条河床会保留上次冲刷的痕迹，恒温器能在开窗后重新调节室温，送货人则可能为了明天少走弯路，今天特地绕道看一眼桥通不通。这三种过程都使过去影响未来。要说一个系统学会了选择，还需要哪些证据？

XuEn 在《智能的生成式动力学架构》中以全息语义场与层级化动力学（HSF-HD）研究这个问题。书中把关系及其约束称作“形”，把在这些关系中实际承载的内容与活动称作“质”。活动可以改变结构，改变后的结构又会影响下一轮活动。全书追问谁能读到行动的后果，改变要付出多少代价，哪些经验值得保留，以及什么实验能使我们撤回一项解释。

## 从第一篇读起

[完整目录与迁移索引](OUTLINE.md)

1. [智能生成的基本问题](chp/01.tex) 从一张写着“到了”的纸条讲起。送一次货和送五次货，值得花在问路上的时间为什么不同？
2. [从主体边界到开放环境](chp/02.tex) 把同一条觅食路径分别放在单只蚂蚁、蚁群和包含地面痕迹的系统中，追查记忆由谁保存。
3. [有限介质上的物理预算](chp/03.tex) 比较总能量相同、峰值功率不同的执行方案，把补给、通信、占用与截止时间放到同一条时间线上核查。
4. [有效状态空间与流形状态机](chp/04.tex) 从有限精度读数推导覆盖上界，再用两个各有十六个状态的系统说明，存得下和来得及用是两件事。

## 全书路线

三卷十篇计划包含 60 章、327 节，另有附录 A–F 共 28 节。第一卷从可以测量的量出发，建立开放系统的收支与结构模型。第二卷研究记忆、重构、内外双循环和目的性控制，逐一检验引入四类几何方程所需的假设。第三卷把这些解释带到生物、群体和人工系统中比较，为大语言模型提出[十项可被否决的预测](OUTLINE.md#experiments)，并给出工程复算和失败记录的要求。这些预测是研究设计，实测结论仍待验证。

[全书工作稿](output/pdf/hsf_hd.pdf) 已包含卷首和第一篇 4 章 21 节的正文。第二至十篇及附录 A–F 暂列标题。根目录 PDF 是原版，原始源码保存在 [hsf_hd.tex.bak](hsf_hd.tex.bak)。

## 写作与构建

使用 Python 3.9+、Make、XeLaTeX、latexmk 和带有 ctex 与 TikZ 的 TeX 发行版。入口为 hsf_hd.tex。分别编辑 frontmatter/、chp/ 和 appendices/ 下的手稿。

- 修改后运行 make progress，更新[进度表](progress.csv) 和 [依赖图](dependencies.xml)。
- make check 核验结构和底本。make draft 在 build/hsf_hd.pdf 编译包含全部卷篇与附录的工作稿。
- make pdf 通过全书完整性检查后更新根目录 PDF。make clean 清理 build/。

## 贡献者

- **作者**: XuEn


## 协议 License

本项目遵循 LaTeX 项目公共许可证 1.3c 或更高版本。如果是衍生作品，请务必加入协议声明和模板信息（GitHub、CTAN 地址）。

## 致谢

特别感谢以下社区和个人：

- [sikouhjw](https://github.com/sikouhjw) 和 [syvshc](https://github.com/syvshc) 对于 GitHub 上 issue 的快速回应。
- [ChinaTeX](https://www.chinatex.org/) 和 [LaTeX 工作室](http://www.latexstudio.net/) 对于本系列模板的宣传与推广。

## 相关链接

- [ElegantBook 官方主页](https://elegantlatex.org/)
- [GitHub 仓库](https://github.com/ElegantLaTeX/ElegantBook)
- [CTAN 页面](https://ctan.org/pkg/elegantbook)

