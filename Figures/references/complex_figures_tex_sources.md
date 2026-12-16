# v1.2 补充研究：复杂方法图与真实 TeX 协作

核查日期：2026-12-08。这里补充复杂结构、图文分工和导出接口的研究。既有跨领域图型、定量图、图像处理和社区资料继续保留在本目录各专题中。

## 实际查看的原论文图页

三份官方 PDF 均已取得，并渲染对应页面后实际查看。下载身份、PDF页序和校样哈希记录在 `complex_figures_source_identity.json`。下表区分 Fig.1 与后续方法架构图。

| 原论文与官方来源 | 实际图页 | 本次观察与采用 |
|---|---|---|
| [Restormer，CVPR 2022](https://openaccess.thecvf.com/content/CVPR2022/papers/Zamir_Restormer_Efficient_Transformer_for_High-Resolution_Image_Restoration_CVPR_2022_paper.pdf) | PDF第3页，Fig.2 | 主网络和关键模块展开使用不同层级；特征体表达尺度，操作标签紧凑。采用“总览 + 贡献模块展开”组织，本包实例的具体注意力与损失按自身正文定义。 |
| [Autonomous chemical research with large language models，Nature 2023](https://www.nature.com/articles/s41586-023-06792-0) | PDF第2页，Fig.1 | 系统模块、工具边界和实际实验对象组合在同一总览中，核心规划身份清楚。采用科学对象与精确关系分层表达，并把完整说明交给论文图注。 |
| [AlphaFold 3，Nature 2024](https://www.nature.com/articles/s41586-024-07487-w) | PDF第3页，Fig.2 | 架构图将表示、运算、训练/推理关系和局部细节分组，图注在图外解码。采用可追踪对象与层级展开；完整符号与训练解释由TeX正文承担。 |

参考研究用于提炼组织原则。本包的三种科学机制和四套Fig.1处理具有各自的定义、可编辑图源和审查记录。

## 工具与模板的一手依据

| 来源 | 采用内容 | 实际验证 |
|---|---|---|
| [PGF官方仓库](https://github.com/pgf-tikz/pgf)、[官方手册](https://pgf-tikz.github.io/pgf/pgfmanual.pdf)、[CTAN包信息](https://www.ctan.org/pkg/pgf) | 命名锚点、相对布局、矩阵与背景层；图形和TeX字体共编译 | 四套密集图、三结构草案及真实论文页 |
| [Matplotlib PGF文档](https://matplotlib.org/stable/users/explain/text/pgf.html) | Python计算几何和数据，TeX排版文字与公式 | 六个定量/定性paper版、源值与像素核查、实际pdfLaTeX字体 |
| [Inkscape PDF+LaTeX说明](https://tug.ctan.org/info/svg-inkscape/InkscapePDFLaTeX.pdf)、[当前CLI手册](https://manpages.debian.org/unstable/inkscape/inkscape.1.en.html) | 图形PDF与TeX文字层分离；裁剪、渐变、遮罩和局部效果按目标渲染器处理 | 实际SVG桥接样例、嵌入位图像素与有效分辨率核查、共享数学宏 |
| [CVPR官方author-kit](https://github.com/cvpr-org/author-kit) | 官方样式、真实栏宽、首页teaser与正常浮动体 | 固定版本的真实编译、TeX盒宽检查和整页查看 |
| [NeurIPS 2026官方征稿页](https://neurips.cc/Conferences/2026/CallForPapers) | 从官方链接取得模板；按其正文宽度选择适合的图 | 适合窄版的图与桥接样例实际编译 |

CVPR固定commit、NeurIPS下载身份、原样样式文件哈希和更多具体资料，见 `examples/fig1_paper_suite/SOURCES.md` 与 `vendor/*/SOURCE.json`。三系统安装与CI资料见第15章及 `ci/README.md`。

## 从资料到本包规则

这些来源支持具体的科学图组织观察、模板行为和工具接口。三轮独立审读、设计卡、结构草案比较、优势焦点和每个正式版式的质量门槛属于本包的制作要求。实际采用后仍通过源核查、实图阅读、真实尺寸、整页和重建验证确认效果。
