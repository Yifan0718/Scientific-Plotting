# 第三方资料与许可记录

本项目的 MIT OR Apache-2.0 双许可仅覆盖原创部分。材料的公开分发由维护者确认，第三方内容仍适用各自的许可和署名要求。各案例的原图、实验素材、重绘代码与生成的论文页分别查证。文件哈希用于确认版本，案例验收记录用于确认制作质量。

## 论文、原图与重绘案例

从[论文分析索引](Figures/research/full_paper_library/LITERATURE_150.csv)查阅论文题名、作者、固定版本、原始网址与分析文件。从[案例选择记录](Figures/examples/real_paper_reproductions/FINAL_SELECTION.json)辨认正式案例与历史候选。下表中的编号对应各案例目录。

| 材料 | 如何定位来源 | 包内记录的范围 |
|---|---|---|
| 方法图 | 各方法目录的 `sources.json`。可对照 [M01](Figures/examples/real_paper_reproductions/methods/M01_transformer/sources.json) 的原图裁切记录与 [M26](Figures/examples/real_paper_reproductions/methods/M26_visual_communication/sources.json) 的实验图像清单 | 记录作者、论文版本、原图号、页码、原图与素材来源。未见涵盖所有原图及素材的统一开放许可。 |
| 定量图 | 各编号目录的 `sources.json`、`extraction.json` 与数据文件。例如 [Q21 来源](Figures/examples/real_paper_reproductions/quantitative/Q21/sources.json)和[提取记录](Figures/examples/real_paper_reproductions/quantitative/Q21/extraction.json) | 区分原图标注、从图形坐标提取的数据和重新绘制的图。来源记录中未列出统一的数据或图片再利用许可。 |
| 定性图 | [逐例素材权利记录](Figures/examples/real_paper_reproductions/qualitative/ASSET_RIGHTS_LEDGER.json)及各案例 `sources.json` 的 `license`、`pixel_assets` 字段 | 共 38 条，含 36 个正式案例及 V05、V14 两个历史候选。V05 单列如下。其余 37 条的出处和适用范围请按原论文及项目页面逐项查看。 |

**V05 · IconShop**　Ronghuan Wu、Wanchao Su、Kede Ma、Jing Liao，SIGGRAPH Asia 2023。素材来自[项目网站](https://icon-shop.github.io/)上对应论文 Figure 1 的[预告图](https://icon-shop.github.io/static/images/teaser.png)。[来源与改动记录](Figures/examples/real_paper_reproductions/qualitative/cases/V05/sources.json)注明，网站图像的衍生素材及该案例重绘沿用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。本案例对图标进行了裁切、重新分组和标注，保留原图标像素。

## 字体、教学素材与排版模板

| 材料 | 记录与适用范围 |
|---|---|
| V09 日文标签 | [原生文字说明](Figures/examples/real_paper_reproductions/qualitative/cases/V09/assets/NATIVE_TEXT_README.md)与[字体元数据](Figures/examples/real_paper_reproductions/qualitative/cases/V09/assets/japanese_prompt_metadata.json)将 Noto Serif CJK JP 标为 SIL Open Font License 1.1。标签 PDF 嵌入字体子集，实验图片的来源另查该案例的素材记录。 |
| 教学用照片 | [照片来源与许可](Figures/examples/qualitative_grid/ASSET_LICENSES.md)记录 scikit-image v0.25.2 的 Camera（Lav Varshney，CC0 1.0）及 Astronaut（NASA，公有领域）。[处理记录](Figures/examples/qualitative_grid/DEMO_PROCESSING.json)列出教学用模糊处理。 |
| 语义手绘教学素材 | [生成素材清单](Figures/examples/semantic_comics/assets/ASSET_MANIFEST.json)与[生成请求](Figures/examples/semantic_comics/assets/GENERATION_REQUESTS.json)记录制作方式和素材身份。清单未列出统一的开放许可。 |
| 会议排版模板 | [CVPR 来源](Figures/examples/fig1_paper_suite/vendor/cvpr/SOURCE.json)记录作者工具包版本和文件哈希。[NeurIPS 来源](Figures/examples/fig1_paper_suite/vendor/neurips/SOURCE.json)记录 2026 年模板的来源压缩包和样式文件。两份来源记录均未单列再分发许可。 |

## 参考代码与文档

[参考仓库清单](Figures/references/fig1_patterns/repository_identity.json)按仓库记录上游地址、提交版本、文件路径及校验值。其许可证元数据将 SakanaAI/AutoIllustrate 和 google-research/papervizagent 标为 Apache-2.0，将 ResearAI/AutoFigure、ResearAI/AutoFigure-Edit 和 K-Dense-AI/scientific-agent-skills 标为 MIT。具体引用范围可对照各仓库对应版本的 `LICENSE` 记录。
