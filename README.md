# 科研绘图流程

[跳转到配套写作指南](https://github.com/Yifan0718/Scientific-Writing)　·　[下载绘图工具](https://github.com/Yifan0718/Scientific-Plotting/archive/refs/heads/main.zip)　·　**[下载写作与绘图合集](https://github.com/Yifan0718/Scientific-Plotting/releases/download/bundle/Research-Toolkit.zip)**

**Scientific-Plotting 是为自动化科研 Agent 工作流设计的论文制图模块。** 它让 Codex、Claude Code 等能读写项目文件、运行脚本的 Agent，直接从论文草稿、方法代码和实验结果出发，完成构图、制图、图注撰写和论文排版。

你可以在实验结束后让 Agent 把结果表画成性能与代价对比图，在方法定稿时让它沿代码画出训练与推理路径，也可以在转投时让它按新模板重新排版。**交付物包含可编辑图源、成图、配套文字与重建命令。**

## 为什么做 Scientific-Plotting

过去几个月，我用 GPT 系列模型辅助科研时，发现**过度防御、反复免责、回避判断**的问题越来越严重。它甚至会影响绘图 Agent 选什么证据、把什么放在最醒目的位置，以及怎样写图注。

例如，读者需要一眼看出新方法改了哪一步，Agent 却把所有模块画得一样醒目。明明要展示在相同条件下节省了多少显存，图注却只说“不同方法的性能比较”，接着提醒读者“结果可能无法推广到其他环境”。图上的数字都在，科学发现却被这类免责声明埋没了。

**我做这套流程，是想让 Agent 把作者的科学判断画清楚。** 例如，一张显存对比图应该让读者直接找到比较对象、序列长度和占用差距。图注说清在什么条件下相差多少，正文解释这项差异为什么值得关注。每个突出显示的数字，都能回到原始数据核对。

这也是我把制图和独立读图分开的原因。制图 Agent 负责呈现已经确定的贡献。另一个没看过作者解释的 Agent 先看图，再读图注，用自己的话复述发现，并指出证据在图上哪里。这样就能直接检验读者到底看到了什么。

关于论文改写中的防御性表达，Liao 等人的预印本 [*Defensive Writing in GPT Models*](https://arxiv.org/abs/2610.11355v2) 记录了一个与我经历相近的现象。AI 评审给带有额外限定语的改写打出了更高分，参与小规模阅读实验的人却觉得这些段落更难读。

## 在自动化科研流程中的位置

| 上游输入 | 绘图 Agent 执行的任务 | 交给下游的结果 |
|---|---|---|
| 摘要、引言、科学主张 | 识别首图要回答的问题，比较不同构图 | [Figure 1](Figures/handbook/20_fig1_patterns_and_frameworks.md)、动机对照或方法总览 |
| 模型代码、算法、公式 | 追踪输入输出、共享参数、监督信号与分支 | [网络架构图](Figures/handbook/04_standard_diagrams.md)、[手绘机制图](Figures/handbook/21_semantic_comics.md) |
| CSV、训练日志、消融表 | 读取真实数值，按指定统计口径计算差值和区间 | [学习曲线、误差带、热图和性能对比图](Figures/handbook/05_quantitative_plots.md) |
| 实验图像、视频帧、三维结果 | 对齐样本、时刻与视角，同步裁剪和标注 | [定性对照、局部放大和误差图](Figures/handbook/06_images_and_composites.md) |
| 现有图件、论文 TeX 工程 | 统一符号和字体，按目标栏宽重排并编译 | [论文整页](Figures/handbook/16_tex_collaboration.md)、图注、正文引用和可重建源文件 |

## 接入你的 Agent

将仓库放入 Agent 可读取的工作区。**统一入口是 [Figures/HANDOFF_PROMPT.md](Figures/HANDOFF_PROMPT.md)**，它按图型和制作阶段分配任务。项目包含 24 章制作规范、12 份分阶段提示词、设计模板和可执行工具。调度 Agent 可以按需调用其中一环，也可以组织完整的制图流程。

将下面这段放入项目的 `AGENTS.md`、`CLAUDE.md` 或绘图 Agent 的任务配置中。目录名按实际位置填写。

```text
遇到论文首图、方法图、实验图或已有图件修订任务时，调用 Scientific-Plotting。
先读 Scientific-Plotting/Figures/HANDOFF_PROMPT.md 和同目录的
AUTHOR_CLAIM_FIDELITY.md，再按图型选取 handbook 和 prompts 中的对应文件。

读取当前稿件、作者确定的结论、方法代码或原始数据，以及目标栏宽。
已有图表清单时直接沿用。确定读者要回答的问题、画面重点和证据来源。
用论文中的真实对象、数值和像素制作图件，保留可编辑源文件与重建命令。

将图件放回论文模板，按实际尺寸检查。安排独立读者先看图、再看图注。
把成图、图注、正文建议和文件位置交给写作 Agent。
把来源疑问和待确认的科学含义单独交给作者。
```

### 一次实际调用可以这样写

> 根据训练代码、推理入口和方法草稿画一张跨双栏的架构图。读者最关心部署时要不要运行教师网络。请沿两段代码分别追踪数据流，把训练监督和推理输入画清楚，沿用主稿符号。用论文模板编译，交付图源、PDF、图注和正文引用。

假设代码显示教师只在训练时提供监督，Agent 可以把训练和部署并排画出，让两条路径中的学生网络保持相同的名称和颜色。独立读者试读时，沿着部署路径从输入看到输出，应能说出实际运行了哪些模块。写作 Agent 随后可以用同一套名称说明延迟表测的是哪个模型。

## 工作原理

**先确定图要说明的发现。** 同一份实验表，问“哪个方法最快”时，可以按延迟排列。问“精度相近时能节省多少延迟”时，Agent 将精度和延迟放在两个坐标轴上，标出可比较的工作点。已有论文的图表清单可以直接作为[设计卡](Figures/templates/DESIGN_CARD.md)的输入。

**让每个视觉元素对应真实材料。** 方法图按公式与代码确定对象、端口和连线。定量图用脚本从同一份数据计算曲线和收益标注。定性图保留实验像素，在各列使用相同区域。需要插画时，由图像工具表达对象和动作，数值、公式、文字和连接关系交给代码与 TeX 精确排放。

**用实际论文页检验读者能否看懂。** Agent 分别检查科学内容、视觉层次和版面。独立读者先复述图中的主线，再借助图注解释条件和符号。实际栏宽下的文字、细线、下标、灰度与整页位置都在检查范围内。

## 按任务调用

| Agent 当前要做什么 | 直接读取 |
|---|---|
| 从论文规划整套图件 | [全文图件规划](Figures/prompts/01_content_and_figure_plan.md) · [图表清单](Figures/templates/figure_inventory.csv) |
| 寻找构图并确定视觉重点 | [参考图调研](Figures/prompts/02_reference_figure_research.md) · [构图与风格](Figures/prompts/03_layout_and_style.md) |
| 制作插画、结构图或数据图 | [手绘资产](Figures/prompts/04_hand_drawn_assets.md) · [矢量组合](Figures/prompts/05_precise_vector_composition.md) · [定量绘图](Figures/prompts/06_quantitative_plotting.md) |
| 将图件接回稿件 | [图注与正文](Figures/prompts/07_caption_and_body_editing.md) · [写作协同](Figures/handbook/13_language_guidance_integration.md) |
| 独立读图与交付 | [读者复述](Figures/prompts/08_independent_reader.md) · [数据核对](Figures/prompts/09_scientific_and_statistical_review.md) · [视觉检查](Figures/prompts/10_visual_and_publication_review.md) · [修订复查](Figures/prompts/11_revision_and_regression.md) · [最终交付](Figures/prompts/12_final_release_review.md) |

## 制图工具与参考库

[150 篇论文的图表分析](Figures/research/full_paper_library/READING_INDEX.md)和 [101 个完整复现案例](Figures/examples/real_paper_reproductions/CASE_INDEX.md)供 Agent 选择与当前研究问题相近的表达方式。每个正式案例都可以沿着来源、图件、图注和论文页查看具体实现。

![在同一图中分别展示注意力运行时间和显存占用，标出曲线交叉位置与同长度下的显存比值](Figures/workbench/preview/Q21.webp)

以 *FlashAttention* 图 3 的重绘为例，左图标出运行时间曲线的交叉区域。右图中，4K 时 PyTorch 的显存占用约为 FlashAttention 的 20 倍，64K 时 Linformer 的占用约为 FlashAttention 的 2 倍。图注分别写明了两处比较的对象。Agent 可以参照[数据来源](Figures/examples/real_paper_reproductions/quantitative/Q21/scientific_brief.md)、[可编辑图源](Figures/examples/real_paper_reproductions/quantitative/Q21/figure.pgf)、[图注](Figures/examples/real_paper_reproductions/quantitative/Q21/caption.tex)和[论文整页](Figures/examples/real_paper_reproductions/quantitative/Q21/paper.pdf)，用新稿自己的数据和比较对象制作同类图件。

<details>
<summary>运行环境、真实图片输入与案例重建</summary>

Agent 需要能读取论文与数据、执行对应的 Python 或 TeX 命令，并能查看导出图或调用视觉审读工具。按任务配置[运行环境](Figures/handbook/15_portable_execution.md)。下载完整仓库后打开 [START_HERE.html](START_HERE.html) 即可离线浏览。

**输入自己的图片。** 对已按像素对齐的实验结果，Agent 可用[真实数据配置模板](Figures/examples/qualitative_grid/config_real.template.json)填写样本、方法列、图像路径、局部坐标与图注，再调用 [render_grid.py](Figures/examples/qualitative_grid/render_grid.py) 输出 PDF、SVG、PNG 和文字草稿。详见[配置说明](Figures/examples/qualitative_grid/CONFIG_REFERENCE.md)。

**重建现有案例。** 下面的命令只用于重建上图 Q21。需要 Python、完整 TeX Live 和相关字体，输出目录应尚未创建。

```text
cd Figures
python -m pip install -r requirements-verification.txt
python -B workbench/rebuild.py ../../example-q21 Q21 --jobs 1
```

</details>

## 与写作模块联合使用

[Scientific-Writing](https://github.com/Yifan0718/Scientific-Writing) 负责组织论证，交付读者问题、图表结论、证据来源和论文位置。绘图 Agent 沿用这些信息制作图件，把成图与配套文字交回写作 Agent。两个模块可独立接入，也可以[下载合集](https://github.com/Yifan0718/Scientific-Plotting/releases/tag/bundle)后分别指定目录。

[完整手册](Figures/README_FIRST.md) · [提示词](Figures/prompts/) · [模板](Figures/templates/) · [绘图与检查工具](Figures/tools/) · [重建说明](handoff/WORKFLOW_MAINTENANCE.md)

## 许可

原创内容采用 [MIT](LICENSE-MIT) 或 [Apache-2.0](LICENSE-APACHE) 许可，使用者可任选其一。第三方论文、原图、数据、模板和字体沿用上游条款，详见[第三方资料说明](THIRD_PARTY_NOTICES.md)。
