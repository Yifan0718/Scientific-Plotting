# 外部一手来源索引

核查日：2026-12-08。工具与期刊政策会变化；执行新项目时应复核适用版本。这里列出支持本包具体事实的出处，设计建议与验收流程仍由本包明确的质量目标决定。

## 方法图与AI框架

- **T-AF**：[AutoFigure官方仓库](https://github.com/ResearAI/AutoFigure)。用于核对SVG/mxGraph输出、生成—评价—改进与当前默认配置；本包不沿用默认轮数作为质量上限。
- **T-AFE**：[AutoFigure-Edit官方仓库](https://github.com/ResearAI/AutoFigure-Edit)。用于核对位图、分割、SVG模板、资产组合及可编辑边界。
- **T-AI**：[AutoIllustrate官方仓库](https://github.com/SakanaAI/AutoIllustrate)。用于核对draw.io、确定性导出与增强PNG区别，默认审计环与完整模式。
- **T-PV**：[PaperVizAgent官方仓库](https://github.com/google-research/papervizagent)。用于核对参考检索/规划/风格/可视化/批评流程和参考缺失路径。
- 12项精选工具表及对应的官方功能/许可证链接和已核验边界见 [open_source_tools.md](open_source_tools.md)；与上面四项交叉去重后为14项主要工具，另列2项替代路线。

## 定量图与出版

- **Q1**：Weissgerber et al. (2015), [Beyond Bar and Line Graphs: Time for a New Data Presentation Paradigm](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.1002128)。本次实际看原PDF第2、3页有关分布与配对的图。
- **Q2**：Krzywinski & Altman (2013), [Error bars](https://www.nature.com/articles/nmeth.2659)，[原版PDF副本](https://genetics.bwh.harvard.edu/courses/Biophysics205/Papers/Primers/Error.pdf)。本次实际看PDF第1页。
- **Q3**：[Matplotlib官方 Choosing Colormaps](https://matplotlib.org/stable/users/explain/colors/colormaps.html)。色图类型与变量语义。
- **Q4**：Crameri et al. (2020), [The misuse of colour in science communication](https://www.nature.com/articles/s41467-020-19160-7)。本次核对期刊检索索引，正文未成功展开；具体色图操作同时依据Q3，不把本条写作全文精读。
- **Q5**：[Nature Preparing figures](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)。图件规格与显示要求。
- **Q6**：[Nature Building and exporting figure panels](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)。该刊尺寸、字体、面板和导出要求，不是所有论文通用规格。
- **Q7 / E-NATURE-INTEGRITY**：[Nature Image Integrity](https://research-figure-guide.nature.com/figures/image-integrity/)，另参照[图像完整性政策](https://www.nature.com/nature/editorial-policies/image-integrity)。真实图像、处理一致性、拼接、原始证据和生成式素材限制。
- **Q8**：[Matplotlib Rasterization for vector graphics](https://matplotlib.org/stable/gallery/misc/rasterization_demo.html)。对象级栅格化与导出范围。

## 图注与正文规则的依据身份

本包第07章的分工、模板与改写例子是依据用户要求和本次图件研究形成的通用写作规范，不冒称来自某刊统一模板。实际期刊对caption标题、字数、统计描述位置、引用格式的要求优先按该刊执行；“具体、可解码、条件完整、证据强度匹配”的质量门槛保留。

## 独立审读新增核查

- **Q9**：[Springer Nature AI guidance](https://group.springernature.com/gp/group/ai/ai-guidance-for-researchers-editors-reviewers)。直接读取FAQ，区分一般生成式图像限制、有限例外及不含图像的文本/数值显示项。此说明修正对Q7简版页面的过度概括，不能据此假定所有刊物或研究图像自动允许。
- **Q10**：Gsteiger, Bretz & Liu (2011), [Simultaneous confidence bands for nonlinear regression models](https://pubmed.ncbi.nlm.nih.gov/21516565/)，[出版者入口](https://www.tandfonline.com/doi/abs/10.1080/10543406.2011.551332)。实际读取摘要/出版者索引，支持逐点与同时覆盖的区分；未记为全文精读或方法复现。
- **Q11**：[ggplot2 Connect observations](https://ggplot2.tidyverse.org/reference/geom_path.html)。直接读取官方连接顺序与NA断线文档，辅助区分观测点连接和真实缺测，不以软件默认值替代科学采样设计。

## 非纯ML的实验首图

SHERLOCK实验生物检测、LIGO观测证据、石墨烯材料表征的14项总表入口见 [paper_figures.md](paper_figures.md)，准确一手PDF、版本、图号、页码和图注事实在各卡记录。三篇额外视觉证据清单为 [nonml_visual_evidence.json](nonml_visual_evidence.json)。全部只研究可迁移的表达原则，不将原论文名气或历史图尺寸当作质量豁免。

## 本轮跨社区补充

[统一入口](community_guidance.md)区分作者经验、软件行为、专业规范与期刊要求；[风格与专业图](community_styles_sizes.md)覆盖10个来源组，[定量与尺寸](community_quantitative_sizes.md)覆盖12个来源组，[通用作者工作链](community_general_sources.md)记录Rougier等人的论文、作者论坛原帖和配套代码。它们是按用途组织的来源组，不等于相同数量的独立实验。详细URL、实读/实看范围、实际图像指纹见各报告与JSON。

[树图/流量图/森林图专项](community_specialized_sources.md)另记录Biopython、Plotly和metafor三组官方文字/API依据，不将这三组计入新增实际看图数。
