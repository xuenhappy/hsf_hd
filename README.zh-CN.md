# 智能的生成式动力学架构

[English](README.md) · [写作目录](OUTLINE.md) · [交接说明](golas.md)

全息语义场与层级化动力学（HSF-HD）研究资源有限的系统怎样通过活动改变结构，又怎样依据交互后果选择值得保留的改变。

本工程已按 [new_outline.md](new_outline.md) 重建。三卷十篇共 60 章、327 节，另有附录 A–F 共 28 节。当前为目录骨架，正文和卷首待写。根目录 PDF 是原版，原始源码保存在 [hsf_hd.tex.bak](hsf_hd.tex.bak)。

|卷|章节|研究主题|
|---|---|---|
|一|1–15|有限物理条件下的形质构成|
|二|16–42|结构演化与广义智能的生成|
|三|43–60|跨载体验证与人工系统构造|

## 写作与构建

使用 Python 3.9+、Make、XeLaTeX、latexmk 和带有 ctex 与 TikZ 的 TeX 发行版。入口为 hsf_hd.tex。分别编辑 frontmatter/、chp/ 和 appendices/ 下的手稿。

- 修改后运行 make progress，更新工作目录、[进度表](progress.csv) 和 [依赖图](dependencies.xml)。
- make check 核验结构和底本。make draft 在 build/hsf_hd.pdf 生成工作稿。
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

