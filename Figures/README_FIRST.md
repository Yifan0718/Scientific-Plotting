# 科研绘图制作、复现与验收框架｜v1.5

制作与验收均遵循[作者主张与科学忠实性](AUTHOR_CLAIM_FIDELITY.md)。作者确定主张和表达强度，工具核对方法、数值、图文及视觉映射；研究/QA记录不自动转入成图或变成降调要求。

**1217 公开准备版 · 2026-12-17。** 本包面向未来科研中的整套图件：Fig.1、方法架构、语义手绘、简笔画、定量比较、真实图像、视频、空间与三维证据，以及图例、图注和正文协同。

质量由科学准确、贡献可见、风格成立、紧凑清楚的版面、原生尺寸可读、真实TeX整合及可复建交付共同决定。每一维分别验收。默认工具轮数、节省token或自动美观评分不能降低任何一项要求。

## 从这里开始

离线阅读用 [HANDBOOK.html](HANDBOOK.html)；150 篇完整分析在 [RESEARCH_LIBRARY.html](RESEARCH_LIBRARY.html)，整图、图注和论文页在 [CASE_GALLERY.html](CASE_GALLERY.html)。示例包含 25 张方法图、40 张定量图和 36 组定性证据。

1. 接手者读 [HANDOFF_PROMPT.md](HANDOFF_PROMPT.md)，随即读取当前论文与真实输入。
2. 按当前图型和阶段取用相应章节。完整规范随包提供，开工无需先填写全部模板。
3. 用 [设计卡](templates/DESIGN_CARD.md) 固定科学任务、作者确定的结论、优势焦点、原图参考与正式尺寸。
4. 从 [真实复现入口](examples/real_paper_reproductions/README.md) 选择接近当前任务的真实论文案例，查看完整原图、重绘、科学简报、源文件、caption/body和论文页。
5. 单篇论文按图件和实际版式验收，制图及独立阅读直接复用论文已有材料。发布通用流程时，对选定基准库统一冻结、重建和终验。详见[第09章](handbook/09_quality_acceptance.md)。

## 画好一张图的六个要点

- **手绘主体真正承担机制。** 科学对象、动作、诊断部件及空间关系先成立，再统一轮廓和笔触。机器人贴图、泛化卡片、同一种抖线矩形不能让标准框架变成语义漫画。
- **版面密度向优秀原图学习。** 同宽并排核查主体面积、面板组织、局部净空和外围白边。保留有效的紧凑关系，不用统一三卡片版式或放大画布来回避局部排版。
- **真实论文检验代替空泛流程。** 方法图核对真实模型与算法；定量图核对出版数据/路径和定义；定性图核对真实像素、样本身份、ROI与条件。复现中发现的问题反向修改流程和脚本。
- **优势清楚、科学口径准确。** 关键机制与Ours获得明确视觉焦点；数值收益直接可读，局部优势有同步证据。图注用准确肯定句承接论点；内部质检与制作说明留在记录中。
- **TeX拥有论文表达。** 标签、数学、caption、正文和交叉引用按职责分层，保留全部字体选择。多图同页检验数值宏、名称、颜色与样式作用域，避免一张图改变另一张图或正文。
- **验收绑定最终实物。** 独立审读、原图比较、原生尺度、高清、灰度、整页与干净重建均有对应对象。哈希证明版本身份，视觉与科学结论来自实际阅读。

## 规则按任务索引

| 工作 | 章节 |
|---|---|
| 全文图件职责、信息选择、Fig.1构图 | [01](handbook/01_workflow.md)、[02](handbook/02_information_design.md)、[20](handbook/20_fig1_patterns_and_frameworks.md) |
| 手绘、简笔画、漫画、图标语义 | [03](handbook/03_hand_drawn.md)、[11](handbook/11_styles_and_icon_semantics.md)、[21](handbook/21_semantic_comics.md) |
| 标准架构、端口与复杂结构迭代 | [04](handbook/04_standard_diagrams.md)、[17](handbook/17_complex_fig1_iteration.md) |
| 定量比较与本文优势 | [05](handbook/05_quantitative_plots.md)、[14](handbook/14_visual_focus_and_comparisons.md) |
| 真实图像、多面板、同步ROI与空间证据 | [06](handbook/06_images_and_composites.md)、[14](handbook/14_visual_focus_and_comparisons.md) |
| 标签、图例、图注、正文与语言指导 | [07](handbook/07_labels_captions_text.md)、[13](handbook/13_language_guidance_integration.md)、[16](handbook/16_tex_collaboration.md) |
| 大图、小图、字体、间距和边界 | [12](handbook/12_large_small_and_insets.md)、[19](handbook/19_typography_and_space.md)、[23](handbook/23_font_decisions_from_literature.md) |
| 工具、重建、跨平台和导出 | [08](handbook/08_tools_and_reproducibility.md)、[15](handbook/15_portable_execution.md) |
| 质量验收与故障修复 | [09](handbook/09_quality_acceptance.md)、[10](handbook/10_troubleshooting.md) |
| 实例与研究导览 | [18](handbook/18_example_gallery.md)、[22](handbook/22_cs_ai_paper_atlas.md) |

prompts/ 按制作和独立验收阶段取用；templates/ 按实际协作需要取用。模板数量不构成质量证据。

## 与论文写作配合

[配套写作指导](language_guidance/README.md)由 Scientific-Writing 独立维护。沿用论文规划阶段确定的读者问题、证据和图表结论，把主要改变或发现放到图中最容易辨认的位置。制图和执笔共享术语、方法定义和数据源。

## 交付内容的职责

- handbook/：通用的制作、表达与验收规则。
- research/：来源研究、全文分析、逐图表观察与方法迁移。
- examples/real_paper_reproductions/：真实论文案例的图源、数据/像素、独立TeX图文、产物和重建入口。
- tools/ 与 ci/：技术检查、干净重建、平台执行和发布一致性。

- HANDBOOK.html：离线导航与阅读，Markdown为内容源。
- RESEARCH_LIBRARY.html：150 篇完整分析的离线全文检索；[CSV 筛选表](research/full_paper_library/LITERATURE_150.csv)保留固定版本和来源身份，[设计综合](research/full_paper_library/SYNTHESIS_FOR_FIGURE_WORKFLOW.md)将逐图经验落实为选图和制作策略。
- CASE_GALLERY.html：按图型和论文检索真实整图；所展示图片与图注可直接连接到每个案例的 PDF、TeX 和论文页。

每个正式版式都要能够回答：科学内容来自哪里、优势在哪里、风格怎样成立、尺寸怎样验证、图文怎样配合、最终哪一版经过审读、另一台机器怎样重建。

## 发布通用流程时的两个验收对象

| 对象 | 纳入标准 | 检查入口 |
|---|---|---|
| 充分分析的论文库 | 至少150篇不同论文；阅读全文、逐图逐表分析科学任务与视觉优点，记录具体版本、页码、观察与可迁移经验 | research/full_paper_library/ |
| 真实图表复现库 | 至少100个完整原图案例；方法图超过20个，其他图超过50个；不以面板或字体/尺寸变体扩充计数 | examples/real_paper_reproductions/ |
