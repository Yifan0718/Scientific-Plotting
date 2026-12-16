# 开源论文绘图工具：可编辑性、职责与质量路线

核查日期：2026-12-08。核查对象为项目官方仓库、官方文档、实际 LICENSE 或官方许可证正文；没有安装这些项目、调用付费 API，也没有把 README 展示图当成自行复现实验。表中“无 API”表示正常本地生成路径不需要外部模型服务，不表示软件不提供编程接口。版本与依赖应在正式复现时锁定。不能以 star 数、宣传语、默认输出或自动评分代替质量证据。

## 1. 先选择职责，再选择工具

质量是唯一最高标准。工具只承担它能可靠完成的环节：图的科学语义由经过核对的内容规格约束；标准拓扑、数字、公式、数据图使用可追溯的确定性源文件；AI 图像负责候选构图或适合的插画素材；最终排版使用可编辑母版；独立验收决定交付。任何默认轮数、候选数量、模型上下文设置、审稿代理自评分或成本参数，都不能成为停止修复的理由。

“开源”只说明可检查或按许可证使用代码，不能推导出无模型服务费用、无外部依赖、全图可编辑、科研内容正确或输出达到投稿要求。表中收录12项不同职责或实现路线，其中若干可相互替代；正式项目按任务选择。

## 2. 十二项精选工具

| 工具 / 主要职责 | 适用图类与实际输入输出 | 可编辑性与必须交接的源 | 依赖 / 模型 API | 具体边界与质量检查 | 已读许可证 |
|---|---|---|---|---|---|
| **Matplotlib** / 数据与几何图元生成 | 真实数据、Python 脚本 → 曲线、散点、柱形、误差、热图及自定义面板；支持 PDF、SVG、PNG 等输出 | 交接 `.py`、实际数据、参数、环境；PDF/SVG 中的矢量对象可编辑，但图内照片、栅格化对象不会自动变成矢量 | Python 及项目依赖；常规本地路径无模型 API | 负责忠实绘制，不负责证明统计方法有效；显式记录轴、单位、归一化、误差定义和变换。最终图不得用生成式重绘替换数据 marks | **Matplotlib License**，基于 PSF 许可证，不应简写为 MIT；按官方 LICENSE 保存适用声明 [M1–M2] |
| **SciencePlots** / Matplotlib 样式层 | 给已有 Matplotlib 图应用字体、线宽、配色等样式；输出能力继承 Matplotlib | 保留原脚本与所用样式名、额外 rcParams；不能只留风格化 PNG | Python + Matplotlib；`science` 风格需 LaTeX，README 提供 `no-latex` 组合用例；使用前导入 `scienceplots`；无模型 API | 不是流程图生成器，也不是自动版式或投稿认证器。样式名含期刊名不等于自动符合当前投稿要求；实际字体、尺寸与缩印效果必须验收 | **MIT** [S1–S2] |
| **seaborn** / 统计图语义层 | 表格数据 → 分布、关系、类别统计和分面图；基于 Matplotlib | 保留数据、估计器、区间定义、筛选与 `.py`；最终导出通过 Matplotlib；Axes-level 与 Figure-level 的布局控制方式不同 | Python + 项目依赖；无模型 API | 适合 Fig.1 中真实证据面板，不适合作为任意模块流程图编辑器。默认聚合和误差展示必须与研究设计一致，不能因默认视觉好看便沿用 | **BSD 3-Clause** [B1–B2] |
| **Altair / Vega-Lite 路线** / 声明式数据图 | Python 或 Vega-Lite JSON + 数据 → 可交互图，亦可导出 SVG、PNG、PDF 与 HTML | 同时交接 Python/JSON、数据与静态出版图；SVG 不是原始数据与语义规格的替代品 | Python；静态导出使用 `vl-convert-python` 等官方支持路径；交互前端运行 JavaScript；常规路径无模型 API | 用于探索、图形语法与数据面板；不能让期刊读者依赖 hover 才能读懂核心信息。最终静态版的尺度、图例和标签需单独验收 | **Altair：BSD 3-Clause**；Vega、Vega-Lite、vl-convert 等组件按各自版本另核许可证，不把 Altair 的许可外推 [A1–A3] |
| **Inkscape** / 矢量排版与人工精修 | SVG 矢量图、文字、嵌入图片 → 组合母版；导出 PDF/PNG 等 | SVG 作为可编辑母版，连同嵌入素材与字体记录交接；避免只交 PDF 或文字已转曲的唯一副本 | 本地桌面与命令行；无模型 API | 适合统一边距、对齐、箭头路由、字级、面板标号。SVG 内可以包含位图，不能按扩展名宣称“全矢量”。导出后的字体、透明度、裁边另检 | 官方许可证页面给出 **GNU GPL v2** 正文；输出作品权利与软件许可分开处理 [I1–I2] |
| **Graphviz** / 图拓扑与自动布局 | DOT 中明确节点、边、子图 → 层级/依赖/网络结构；导出 SVG/PDF/PNG 等 | DOT 是语义和拓扑源；导出的 SVG 可精修，但 SVG 修改不会自动回写 DOT。确定哪个文件是最终权威母版并记录后期调整 | 本地 Graphviz；PDF 输出需对应渲染支持（官方文档列 Cairo）；无模型 API | 适合复杂连接关系的正确骨架；自动布局不保证最佳叙事、无交叉或期刊美观。逐边核对方向、起终点、汇合与反馈，必要时重新布局 | 当前官方许可证页：**Eclipse Public License 2.0**，不要沿用旧教程中的 EPL 1.0/CPL [G1–G3] |
| **PGF/TikZ** / 精确矢量图与数学排版 | TeX 结构、坐标、样式和数学文本 → 可重复编译的 PDF；适合标准框图、符号、几何关系 | 保留 `.tex`、样式、素材、字体与编译方式；若后期改 PDF，需同步回源或明确最终权威源。SVG 是额外转换路线，须检查转换结果 | TeX 工具链；无模型 API | 适合数学密集或需要严格几何约束的图；不自动决定叙事层级。过密坐标布局、线路碰撞和缩印字级仍由人工与独立审读解决 | 代码可选 **GPL v2 或 LPPL v1.3c**；文档可选 GFDL v1.2 或 LPPL v1.3c，不混为一个许可 [T1–T2] |
| **PlotNeuralNet** / 特定神经网络结构组件 | Python 接口或 TeX 描述 → TikZ 网络层/特征图块 → PDF | 保留 Python、生成 `.tex`、样式与编译说明；不能仅交网络示意截图 | Python 接口、TeX、仓库 shell 编译脚本；无模型 API | 适合实际需要卷积层、特征图尺寸等视觉编码的结构。不是任意网络自动解析器；不应把所有 Agent、算法或因果图硬套成立体 CNN 方块 | **MIT** [P1–P2] |
| **NN-SVG** / 参数化网络结构素材 | 浏览器参数 → FCNN、LeNet 风格 CNN、AlexNet 风格网络图 → SVG | SVG 几何可继续编辑；另记网络层数、连接与样式参数，不能假定工具会保存完整可复现配置 | 浏览器 JavaScript；仓库使用 D3/Three.js；无模型 API | 合适范围为其支持的三种网络表现。图形模板不能证明真实模型结构、张量维度或连接正确；需逐项和模型规格核对 | **MIT** [N1–N2] |
| **Colorcet** / 科学色图素材 | 指定色图和映射范围 → 为 Matplotlib 等提供颜色序列 | 记录色图名称、版本、归一化、范围与色条；颜色本身不能替代单位或标注 | Python 色图资源；无模型 API | 负责颜色映射，不负责图布局或图表正确性。按变量的顺序、中心点、周期或类别语义选色；“感知均匀”不等于每个色图在所有色觉条件下都可读，仍需独立色觉与灰度检查 | 本次实际读取的仓库 **LICENSE.txt 为 CC BY 4.0**；不能按常见 Python 包习惯写成 MIT/BSD [C1–C2] |
| **PaperVizAgent（PaperBanana 官方实现）** / AI 候选图生成与自评迭代 | 方法文本、caption、参考图 → 检索、规划、风格、可视化、批评代理 → 图像候选、迭代轨迹；README 给出 PNG/ZIP 导出 | 必须保留输入规格、参考来源、提示、模型版本、输出与修改记录；官方 README 未证明输出均为原生可编辑矢量，不能将 PNG 当可编辑母版 | Python/uv；按选择的模型后端配置 API 凭据；依赖参考数据与外部模型服务 | README 明示参考数据缺失时可跳过 Retriever；本流程不能把跳过参考研究当等价质量路线。内部 Critic、候选分数和轮数只是生成环节，须重构精确文字/边线/数据并通过独立验收 | 官方 `google-research/papervizagent` 仓库 **Apache 2.0**；作者后续 fork 与官方实现不能混称同一版本 [V1–V3] |
| **AutoIllustrate** / 可编辑框架 + 图像增强 | 文档与说明 → Plan、Render panels、Inspect、Compose、Enhance、Verify；先产 `.drawio`，再生成 enhanced PNG | 交接 `.drawio`、确定性导出 PNG、增强 PNG；Matplotlib 子图是嵌入图片，应另交数据与脚本；照片/手绘等占位符可能只在增强 PNG 中补全，不能声称最终增强图全元素可编辑 | draw.io 桌面 CLI、Node≥22、Python≥3.10、Headless CLI 与选定代理；默认视觉/增强需模型 API，所选后端决定凭据 | 官方 README 指出第 3/6 阶段审计修复循环默认关闭、`--mode full` 才开启。正式流程必须启用必要检查并另行独立验收；增强阶段不得擅改数字、科学图形、拓扑或关系。增强 PNG 与原始 `.drawio` 是否一致需逐项核对 | **Apache 2.0** [U1–U2] |

## 3. 应优先采用的路线

### A. 精确标准框图 / 方法架构

先写节点—边语义规格，标明信息流、参数共享、训练与推理、反馈和可选模块。根据结构选择 DOT、TikZ 或直接 SVG 构建；Graphviz 用于检查与探索拓扑，TikZ 用于数学与几何精确控制，Inkscape 用于完成统一视觉排版。工具之间的转换不能悄悄改变权威源。对每一条边核对起点、终点、方向与含义，再做版式与精致度验收。

若需要 AI 做初始规划，可让它生成可审查的节点表、边表和布局候选。节点坐标正确不等于科研关系正确；结构锁定后，文字与连接线应能逐项修改。图像模型产生的整体构图可作为参考，不应直接替代确定性拓扑源。

### B. 手绘卡通 / 混合科学插画

把科学关系与插画素材分成可明确管理的层。AI 用于对象、场景、局部隐喻和风格探索；精确文字、编号、箭头、数字、公式、真实数据面板在可编辑母版中组合。手绘线条可以轻微不规则，但角色、镜头、线粗、光照、配色与简化程度应遵循统一样式规格。不能用“手绘感”解释乱码、含义歧义、遮挡、断箭头或结构错连。

PaperVizAgent 可补充参考驱动的候选生成；AutoIllustrate 可补充结构化 `.drawio` 骨架与后续外观处理。两者均应把生成阶段和最终出版母版分开管理。若增强结果在准确性与可编辑性上偏离母版，应重新组合或重绘，不能只保留一个漂亮但不可复现的终图。

### C. 真实数据 / 证据面板

真实数据 → 明确统计与尺度规则 → Matplotlib 或 seaborn → 科学配色与一致排版 → SVG/PDF → 组合到 Fig.1。SciencePlots 是可选样式起点，Colorcet 是可选色图来源；它们不能替代投稿尺寸、字体、误差与图例验收。

Altair 适合先探索交互关系与声明式规格，再输出完整可读的静态图。图中所有数据点、曲线和误差范围应可由数据与脚本重建。生成式增强若可能改变数据 marks，应把该面板保护在增强范围外，再在最终母版中合成。

### D. 神经网络结构专门组件

只有当网络层、连接、特征图和尺寸本身就是读者需要理解的科学信息时，采用 PlotNeuralNet 或 NN-SVG。抽象方法模块优先使用简洁的二维模块语言。立体块、张量栈、阴影等都应承载明确含义，不能只是为了看起来像深度学习论文。

## 4. 与 AutoFigure / AutoFigure-Edit 的比较应使用这些维度

主交接包已单独核查 AutoFigure 与 AutoFigure-Edit。新增两种路线的意义不是再列两个“一键出图”名字，而是给出两种不同且可核对的产物：

- **PaperVizAgent**：官方公开实现展示参考检索、规划、风格、可视化、批评的多代理流程，公开 README 的导出说明是 PNG/ZIP。适合提供风格与布局候选证据；未见原生可编辑矢量输出证明的部分不得写成已支持。
- **AutoIllustrate**：明确给出 `.drawio` 结构化源，再加独立 enhanced PNG；可编辑框架是真实优势，子图嵌入与增强结果无法完全回写框架也是实际边界。

比较时应逐项填“科学语义是否可核查、最终母版是否与终图一致、文字与边线是否可编辑、数据能否重建、参考图从何而来、哪些步骤依赖外部 API、谁做独立验收”。仅比较初始渲染效果、模型自评分、生成耗时或默认轮数，不能判断论文成品质量。各仓库对基准结果的自述不等于本次任务复现成功，不应直接写成对用户成品的质量承诺。

## 5. 不论工具路线，都必须通过的交接关口

1. **科学内容关**：节点、边、数值、公式、变量、因果与时序逐项对照源文档；真实数据面板可重建；每个被简化或省略的关系有明确理由。
2. **视觉关**：原始分辨率检查局部瑕疵；实际投稿宽度检查阅读顺序与字体；PDF 中检查字体、线宽和裁切；灰度及色觉检查用作补充，不能只展示降采样缩略图便宣告通过。
3. **独立关**：由未参与生成/自评分的审读者或独立审查步骤逐项检查，先写出看懂的流程再与规格比较。生成器自称合格不算通过。
4. **源与终图一致关**：最终文字、箭头、素材、颜色与线条能追溯到交接源；若最终 PNG 超出原始可编辑源，需重构母版或明确补齐可替换资产与复现步骤，不能隐瞒不可编辑区域。
5. **继续修复规则**：存在致命或主要错误立即退回对应阶段，必要时重写语义规格、重排版、重绘对象；重复局部打补丁已经破坏一致性时应整体重构。默认“五轮”、token、预算、自动分数或完成时长均不构成验收豁免。
6. **可复现交接关**：保留源、数据、外链素材的本地副本或可用位置、许可证与署名、字体与工具版本、完整提示与修改记录、导出配置、验收记录及最终出版文件。未使用外部服务的工具不需要额外 API Key；需要的模型服务配置仅记录环境变量名，不把密钥打进压缩包。

## 6. 一手来源与许可证证据

以下链接用于核对功能与许可。软件许可证不自动涵盖嵌入的第三方图像、论文截图、字体、示例数据或模型权重；素材须按其自己的来源处理。这里没有将论文中的图复用为模板，也没有据此授权复制它们的视觉表达。

- **[M1] Matplotlib 官方保存接口**：https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html
- **[M2] Matplotlib 许可证正文**：https://matplotlib.org/stable/project/license.html ；仓库文件：https://github.com/matplotlib/matplotlib/blob/main/LICENSE/LICENSE
- **[S1] SciencePlots 官方仓库 / README**：https://github.com/garrettj403/SciencePlots
- **[S2] SciencePlots LICENSE**：https://github.com/garrettj403/SciencePlots/blob/master/LICENSE
- **[B1] seaborn 官方函数体系说明**：https://seaborn.pydata.org/tutorial/function_overview.html
- **[B2] seaborn LICENSE**：https://github.com/mwaskom/seaborn/blob/master/LICENSE.md
- **[A1] Altair 官方导出文档**：https://altair-viz.github.io/user_guide/saving_charts.html
- **[A2] Altair LICENSE**：https://github.com/vega/altair/blob/main/LICENSE
- **[A3] 官方 vl-convert**：https://github.com/vega/vl-convert
- **[I1] Inkscape 官方许可证页**：https://inkscape.org/about/license/
- **[I2] Inkscape 官方命令行说明**：https://wiki.inkscape.org/wiki/Using_the_Command_Line
- **[G1] Graphviz 官方许可证页**：https://graphviz.org/license/
- **[G2] Graphviz SVG 输出**：https://graphviz.org/docs/outputs/svg/
- **[G3] Graphviz PDF 输出**：https://graphviz.org/docs/outputs/pdf/
- **[T1] PGF/TikZ 官方代码**：https://github.com/pgf-tikz/pgf
- **[T2] 实际 LICENSE**：https://raw.githubusercontent.com/pgf-tikz/pgf/master/doc/generic/pgf/licenses/LICENSE ；在线手册许可证：https://tikz.dev/license
- **[P1] PlotNeuralNet 官方 README**：https://github.com/HarisIqbal88/PlotNeuralNet
- **[P2] PlotNeuralNet LICENSE**：https://github.com/HarisIqbal88/PlotNeuralNet/blob/master/LICENSE
- **[N1] NN-SVG 官方仓库**：https://github.com/alexlenail/NN-SVG
- **[N2] NN-SVG LICENSE**：https://github.com/alexlenail/NN-SVG/blob/master/LICENSE
- **[C1] Colorcet 官方介绍**：https://colorcet.holoviz.org/about.html ；仓库：https://github.com/holoviz/colorcet
- **[C2] Colorcet LICENSE.txt**：https://github.com/holoviz/colorcet/blob/main/LICENSE.txt
- **[V1] PaperVizAgent 官方实现**：https://github.com/google-research/papervizagent
- **[V2] PaperVizAgent LICENSE**：https://github.com/google-research/papervizagent/blob/main/LICENSE
- **[V3] Google Research 论文页**：https://research.google/pubs/paperbanana-automating-academic-illustration-for-ai-scientists/
- **[U1] AutoIllustrate 官方仓库**：https://github.com/SakanaAI/AutoIllustrate
- **[U2] AutoIllustrate LICENSE**：https://github.com/SakanaAI/AutoIllustrate/blob/main/LICENSE

### 已核查的替代路线

还读取了 plotnine（MIT；[许可证](https://github.com/has2k1/plotnine/blob/main/LICENSE)；[导出文档](https://plotnine.org/guide/export.html)）和 cmocean（MIT；[许可证](https://github.com/matplotlib/cmocean/blob/main/LICENSE.txt)）。前者是另一种 Python 统计图形语法，后者是面向海洋学语义的科学色图。在本通用 Fig.1 流程中没有把它们继续堆入核心工具表；若论文实际使用这些工具，再按其真实作用纳入项目工具清单。Scientific colour maps 未在本次完成同等深度的许可核查，因此不作授权断言。

## 7. 官方展示成果的实际目视核查

已下载并直接查看以下官方仓库展示文件，目的是区分“外观改进”和“科研信息保持”；没有将这些图描述为本次运行产物，也没有核验对应论文的所有科学内容。

- **AutoIllustrate `example_21` 原始与增强图**：同一案例保留了两层流程与绿/紫/橙的分组语义，增强图提高标题和图标的视觉显著性，重排了面板、公式与留白。一个可见差异是：原图的预训练面板为四簇散点，增强图在簇内添加了点之间的连接线。这不能仅凭截图判定该论文科学错误，但足以证明增强可能改变关系视觉编码；正式验收必须核对新增线、点、纹理是否带来原规格没有的含义。真实数据与关系面板应按语义锁定，必要时用确定性源重合成。
  - 原始：https://raw.githubusercontent.com/SakanaAI/AutoIllustrate/main/docs/assets/example_21.png
  - 增强：https://raw.githubusercontent.com/SakanaAI/AutoIllustrate/main/docs/assets/example_21_enhanced.png
- **PaperVizAgent `teaser_figure.jpg`**：官方拼图展示多种方法架构及统计图，具有分区背景、图标、图像堆叠、数学符号和反馈线等视觉语言。它能证明公开项目展示了这些类型的候选成果，不能据此证明其中全部数值、边线、文本与输入规格一致，也不能证明图中数据面板是可精确重建的矢量成品。方法图与统计图应采用各自的内容校验规则，不能因同一框架都可生成就混用验收标准。
  - 官方展示：https://raw.githubusercontent.com/google-research/papervizagent/main/assets/teaser_figure.jpg

本包保留上述官方链接与观察结论，不附第三方展示图；这些图不是本次工具运行的产物。
