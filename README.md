# 科研绘图流程

[下载写作指南](https://github.com/Yifan0718/Scientific-Writing/archive/refs/heads/main.zip)　·　[下载绘图工具](https://github.com/Yifan0718/Scientific-Plotting/archive/refs/heads/main.zip)　·　**[下载写作与绘图合集](https://github.com/Yifan0718/Scientific-Plotting/releases/download/bundle/Research-Toolkit.zip)**

从一个读者关心的问题出发，把论文中的方法、数据和图像做成可以阅读、编辑、重建的科研图件。

这里有 **24 章手册、150 篇论文的图表分析和 101 个完整复现案例**。每个正式案例都提供独立图、论文整页、图源、图注和正文。可以直接在仓库中阅读 Markdown。下载完整目录后，打开 [START_HERE.html](START_HERE.html) 即可离线选图和比较，无需启动服务。

[制作手册](Figures/README_FIRST.md) · [案例索引](Figures/examples/real_paper_reproductions/CASE_INDEX.md) · [论文分析](Figures/research/full_paper_library/READING_INDEX.md) · [写作指导](https://github.com/Yifan0718/Scientific-Writing) · [用 AI 协作](Figures/HANDOFF_PROMPT.md)

## 从你的图开始

| 你要让读者看懂什么 | 先看一个完整案例 | 制作方法 |
|---|---|---|
| 一个动作如何改变系统状态 | [M06 · MoCo 的动态字典](Figures/examples/real_paper_reproductions/methods/M06_moco/) | [构图与首图](Figures/handbook/20_fig1_patterns_and_frameworks.md) |
| 不同参与者看到哪些信息 | [M26 · 从画画到理解](Figures/examples/real_paper_reproductions/methods/M26_visual_communication/) | [语义手绘](Figures/handbook/21_semantic_comics.md) |
| 序列变长后，速度与显存如何变化 | [Q21 · FlashAttention](Figures/examples/real_paper_reproductions/quantitative/Q21/) | [定量比较](Figures/handbook/05_quantitative_plots.md) |
| 相同位置的纹理和结构有何差异 | [V24 · 超分辨率](Figures/examples/real_paper_reproductions/qualitative/cases/V24/) | [图像与多面板](Figures/handbook/06_images_and_composites.md) |

### 一张图如何讲清两个比较

![Q21 在相同序列长度下分别比较注意力运行时间和显存占用](Figures/workbench/preview/Q21.webp)

[Q21 的来源与数据](Figures/examples/real_paper_reproductions/quantitative/Q21/scientific_brief.md)来自 *FlashAttention* 的图 3。左图展示运行时间的交叉区域，右图在 4K 和 64K 两个长度上标明各自的显存比值。读者可以对照[可编辑图源](Figures/examples/real_paper_reproductions/quantitative/Q21/figure.pgf)、[图注](Figures/examples/real_paper_reproductions/quantitative/Q21/caption.tex)和[论文整页](Figures/examples/real_paper_reproductions/quantitative/Q21/paper.pdf)查看信息如何分配。

## 给自己的论文做图

1. **确定问题与证据。** 先用一句话写下读者的问题和作者的回答。已有论文图表清单时，直接沿用其中的来源、比较条件与结论。[设计卡](Figures/templates/DESIGN_CARD.md)用于补充面板、风格和实际栏宽。
2. **比较构图。** 选择表达同一种关系的原图，观察读者如何找到输入、关键改变与结果。下载后用[按主张选图](Figures/FIGURE_FINDER.html)筛选，用[同宽对照](Figures/COMPARE.html)查看原图和重绘。
3. **在稿件中完成图。** 图内标清对象与变化，图例解释编码，图注写出具体发现，正文说明意义。用[图文分工](Figures/handbook/07_labels_captions_text.md)和 [TeX 协作](Figures/handbook/16_tex_collaboration.md)检查实际论文页。
4. **请陌生读者复述。** 先看图，再看图注。核对实际理解与数据来源，完成[独立审读和成品检查](Figures/handbook/09_quality_acceptance.md)。

## 重建一个案例

浏览现成图件无需安装依赖。运行示例需要 Python、完整 TeX Live（含 pdfLaTeX、TikZ、PGFPlots 和 standalone）及对应字体。建议在独立 Python 环境中，从本目录执行以下命令。输出目录应尚未创建。

```text
cd Figures
python -m pip install -r requirements-verification.txt
python -B workbench/rebuild.py ../../example-q21 Q21 --jobs 1
```

打开输出目录下的 `workspace/examples/real_paper_reproductions/quantitative/Q21/paper.pdf` 查看排版。替换编号即可试其他案例。具体依赖和选项见[重建说明](handoff/WORKFLOW_MAINTENANCE.md)和[跨平台使用指南](Figures/handbook/15_portable_execution.md)。

## 配合论文写作

绘图工具可独立运行。需要同时写作时，请下载上方的合集，打开同级的 `Scientific-Writing` 目录。根据第 02 章确定图表要回答的问题和证据，再用第 07 章安排图文分工。两边仓库都提供同名合集，具体对应的提交见[合集页](https://github.com/Yifan0718/Scientific-Plotting/releases/tag/bundle)。

## 仓库导航

[手册源文件](Figures/handbook/) · [提示词](Figures/prompts/) · [模板](Figures/templates/) · [绘图与检查工具](Figures/tools/) · [文献与技术参考](Figures/references/) · [第三方资料说明](THIRD_PARTY_NOTICES.md)

## 许可

原创内容采用 [MIT](LICENSE-MIT) 或 [Apache-2.0](LICENSE-APACHE) 许可，使用者可任选其一。第三方论文、原图、数据、模板和字体沿用上游条款，详见[第三方资料说明](THIRD_PARTY_NOTICES.md)。
