# 顶会方法首图：版式语法、开源流程与可执行验收

调研日期：2026-12-08。本文是对既有绘图手册的补充研究，不改动原有论文语言指导。论文截图用于内部目视研究；交接规则从可核查的设计做法归纳，不把别人的图直接当成自己的母版。

## 1. 本轮应落实的判断

**最值得迁移的是“科学对象如何变化、方法优势如何被看见、复杂结构如何分层”，而不是某一种粉彩配色或一个一键出图工具。** 当前字体问题应通过稿件字体契约解决，几十节点的问题应通过主干、子系统与局部展开解决，JEPA 类问题应通过输入图像、遮挡位置、token、表示、预测与目标的对象状态来解释。整图统一大号粗体 Helvetica、均匀排列彩色矩形、每个对象一套图标，会让不同论文看起来相同，也会让方法的独特性变弱。

本轮实际检查了 **8 篇顶会论文**：CVPR 的 Restormer、MAE、I-JEPA；NeurIPS 的 BYOL、DDPM；ICLR 的 ReAct；以及 ICCV 的 SAM、DiT。前六篇满足 CVPR / NeurIPS / ICLR 覆盖；SAM、DiT 是额外补充。本轮新增下载并逐页查看 MAE、I-JEPA、BYOL、DDPM、ReAct，另查看 Restormer 与 DiT 的首图页，共新增查看 13 张完整论文页；SAM Fig.1、Restormer Fig.2、DiT Fig.3 的实图与字体证据复用同会话已完成的检查。**首图不必等于完整架构图**：例如 I-JEPA、BYOL、Restormer 先展示性能优势，方法图随后出现；DiT、DDPM 先用实际生成结果形成视觉焦点。[P1–P8]

开源项目中，最有价值的可复用部分是：参考检索与布局规划、结构化节点与边、确定性几何、独立文字层、实际渲染检查、逐条关系检查、完整版本记录。**框架自评分、默认轮数和预算不参与最终验收判定。** 图内主张与 Ours 的优势必须保持清晰、直接；内部校验项留在制作与验收记录，不复制到图注成为自我削弱的尾句。

## 2. 实际论文页面观察

下表的“观察”来自实际渲染页；“迁移”是针对本手册的设计归纳。页码均指 PDF 页，不与会议印刷页混淆。

| 论文 / 一手 PDF | 实际图号与 PDF 页 | 已看到的视觉机制 | 可迁移之处与需重做的部分 |
|---|---|---|---|
| [MAE, CVPR 2022][P1] | Fig.1 p1；Fig.2–3 p2 | 少量可见图像块进入较大的 encoder；补入 mask token 后进入较小 decoder；最终目标图像保留 patch 网格。后页结果按固定三元组排列。 | 用**对象数量、对象状态和模块体量**表达非对称设计；重建图像与 latent token 分开。Fig.1 只有必要短标签，预训练与部署说明放在 caption。原图约 6.33 pt 的 Arial 标签是观察值，不是本包应照搬的下限。 |
| [I-JEPA, CVPR 2023][P2] | Fig.1 p1；Fig.2 p2；Fig.3 p3 | Fig.1 青色方法点及直接标签突出效率–精度优势。Fig.2 比较三类自监督架构。Fig.3 上方上下文、下方完整目标图像，三色位置与三支预测表示对应。 | 每一种图形对象承担具体含义；预测对象是**表示**，目标 ROI 与预测位置对应。通用 JEPA 概念图与 I-JEPA 实例图分开理解；不要把 Fig.2 的一般条件变量直接套进所有 JEPA 实现。 |
| [BYOL, NeurIPS 2020][P3] | Fig.1 p1；Fig.2 p4 | 首图红色 BYOL 曲线与蓝色 supervised 参照形成焦点。方法图两条横向泳道，按 view / representation / projection / prediction 对齐；online 独有 predictor，target 有 stop-gradient。 | 双路径首先对齐共同阶段，再让关键不对称显现。Target 的 EMA 更新写在正文公式，部署保留 encoder 写在 caption；不能把 EMA target 画成永久不更新的冻结模型。 |
| [DDPM, NeurIPS 2020][P4] | Fig.1 p1；Fig.2 p2；Algorithms 1–2 p4 | Fig.1 由样本自身承担视觉冲击。Fig.2 是稀疏状态链及反向虚线过程，端点小图锚定噪声与图像。训练与采样的完整步骤分列在 TeX 算法中。 | 方法图表达状态、方向与关键核；完整算法和推导留给 TeX。前向扩散和逆向采样不是任意“反馈循环”，方向与时间下标必须逐项核对。 |
| [ReAct, ICLR 2023][P5] | Fig.1 p2，作者标明的 camera-ready arXiv v3 | 同题下不同 prompting 方法并排，正确与错误片段被局部标记；两类任务中，本文轨迹有明确成功终点。图内的短文本本身是轨迹证据。 | 比较图应在相同输入上展示机制差异和成功证据；闭环图可由方法归纳成 thought→action→observation，但**原 Fig.1 实际是轨迹比较，不是环形框图**。完整长轨迹适合正文/附录，首图保留决定性片段。 |
| [Restormer, CVPR 2022][P6] | Fig.1 p1；Fig.2 p3 | 首图四个效率–质量面板直接标出 Restormer (Ours)。方法图以多尺度 encoder–decoder 为主干，下方展开两个核心 block，张量尺寸与简短图例辅助读图。 | 大结构用轮廓解释，创新块用局部展开解释；几十节点需要这样的分层，而非把每个算子等权堆在同一行。四个小图中的密集标签应按本稿最终列宽重新设计。 |
| [SAM, ICCV 2023][P7] | Fig.1 p1；Fig.4 p5 | 首图 task / model / data 三联，真实图像与模型关系、数据引擎各有角色；模型图用少量模块连接图像、prompt 与多解 mask。 | 用“任务是什么→机制如何支持→规模或证据从何来”组织多贡献论文。图内 Times 系正文字体与稿件衔接自然，提供 serif 方案的真实例子；不需要额外大标题。 |
| [DiT, ICCV 2023][P8] | Fig.1 p1；Fig.3 p3 | 首图大样本与小样本分层，caption 直接提出质量主张。方法图将总管线与三种 block 设计并列展开。 | Teaser 把像素面积留给结果，结构图把面积留给机制；模块变体共享对齐与颜色语义。原架构图的多字体混用和小字不应作为统一规范继承。 |

本次新增页图见 `page_renders/`，哈希与实看记录见 `render_manifest.json`；新 PDF 身份见 `paper_download_identity.json`。之前已看过的 SAM / Restormer 方法图 / DiT 方法图路径见 `source_provenance.json`。

## 3. 可直接写进流程的版式语法

以下是归纳后的通用设计规则；它们不是某个会议强制模板。“优势锚点”可以是新机制、新能力、清晰结果或直接可读的收益，必须与论文真正的中心贡献一致。

| Pattern | 版式语法与适用论文角色 | 视觉焦点 | 图内与 TeX 分工 | 反模式 | 可执行验收 |
|---|---|---|---|---|---|
| **P01 结果主导 teaser** | 主要结果占主区域，少量次级结果构成规则网格；适合生成、重建、编辑、感知能力展示。参照 DiT / DDPM 首图。 | 最能体现本文能力的实际输出；可用一个同步 ROI 强调核心恢复细节。 | 图内保留识别结果所需的短标签；caption 首句给贡献主张，后续给数据/设置/面板解释；算法放方法节。 | 图内再加整段标题；给所有样本不同大小却暗示可比；用无关插画遮住实际结果。 | 每张结果有源文件与样本 ID；比较组共享裁切坐标和显示变换；最终列宽下关键细节可辨；结果像素来自真实实验输出。 |
| **P02 任务–机制–支撑三联** | 三块按一个阅读方向连接，分别交代任务、核心机制、数据/评测支撑；适合多贡献基础模型。参照 SAM Fig.1。 | 中间关键机制与最右支撑事实之间的因果叙事。 | 图内用语义对象及短角色名；贡献之间的逻辑、规模数字的定义和引用由 caption / 正文承担。 | 三张互不相干的小海报；每块均放多个大标题；机械强行做三栏。 | 独立读者能复述三块各自作用；读图顺序唯一；跨块同一符号/颜色含义一致；每块对同一主张提供信息。 |
| **P03 对象状态变化** | 输入对象→中间表示→输出对象；通过数量、遮挡、尺度、排列变化说明操作；适合 masked modeling、压缩、蒸馏、token 化。参照 MAE Fig.1。 | 本文独有的状态转换或处理位置。 | 图内给对象、操作和必要符号；采样比例、训练目标、部署处理与完整定义进入 TeX。 | 只画 Encoder→Decoder 等普通方块，完全看不见变换了什么；把 latent 画成最终像素。 | 每个对象类型在语义表中有定义；输入/输出状态对应真实算法；数量变化与维度检查一致；加入或丢弃的对象都有确切位置。 |
| **P04 对齐的双路径** | 两条泳道按相同阶段对齐；公共部分复用视觉语言，不同部分明确突出；适合 online–target、teacher–student、双模态。参照 BYOL / I-JEPA。 | 真正的不对称：predictor、目标构造、条件位置、梯度处理等。 | 图内显示关键差异与必要 sg / EMA 关系；更新公式和全部优化细节在 TeX。 | 画得完全对称导致创新消失；用装饰锁把 EMA target 误画成冻结；上下路径名称和实际参数混用。 | 每个分支逐节点对照实现；共享权重、EMA、stop-gradient、loss target 分别核查；各阶段列对齐；同一输入派生关系可追踪。 |
| **P05 训练–推理分区** | 共用模块用同一 ID；训练与部署分别成清晰区域或两个小面板，必要时只在 caption 说明移除组件。参照 MAE / BYOL 的图文分工及 DDPM 算法。 | 本文训练机制如何变成部署能力或效率收益。 | 图内只留决定读图的 train / inference 差别；完整训练循环、采样循环、优化器和推导保留在 TeX。 | 同一箭头被读成数据流又被读成参数更新；把所有训练超参塞进 Fig.1；推理路径仍残留训练专用分支。 | 从推理输入独立遍历至输出，不能经过训练专用节点；共享模块参数身份一致；端点、时间下标与代码匹配；部署差异与正文一致。 |
| **P06 多尺度折返主干** | 单调下采样–瓶颈–单调上采样，skip 走独立通道；小面板展开创新 block。参照 Restormer Fig.2。 | 本文 block 与多尺度信息如何交互。 | 图内可显示尺度/通道、融合操作和模块简称；层数表、算子定义及复杂度证明留在 TeX。 | 所有层画成立体砖块；skip 线穿过节点；为了整齐更改真实融合位置。 | 每条 skip 的源/目标尺度相符；concat/add 等融合含义单独核查；所有端口可辨；主干与展开模块的名称、符号、次数一致。 |
| **P07 总览＋创新局部展开** | 上/左是整体流程，下/右是 1–3 个核心模块放大；用对应标记建立定位，绝不把细节重复塞回主干。参照 Restormer / DiT。 | 本文区别于通用 backbone 的局部。 | 总览保留角色；局部保留决定性操作；完整公式、推导和变体设置由 TeX 负责。 | 把普通部分比创新部分画得更大更亮；局部与主干连接对不上；所有细节平铺造成几十节点无层级。 | 每个 inset 有明确来源节点；每条局部输入/输出可映射到总览端口；不同层次有清楚尺度差；最终缩印后细节仍可读。 |
| **P08 推理–行动–观察闭环** | 环路或折返泳道表达下一轮输入来自前一轮观察；旁边放一个决定性真实轨迹片段。由 ReAct 的方法与 Fig.1 轨迹归纳。 | 本文利用新观察改变下一步动作并完成任务的能力。 | 图内保留角色、状态对象和决定性证据；完整 prompts / 轨迹 / 终止判据在 TeX 与附录。 | 机器人/脑图标取代方法语义；把开放环装成闭环；箭头回到错误状态；长文本占满首图。 | 对一条真实轨迹逐步重放；每条反馈边指向真实更新位置；停止/输出可定位；动作与观察不可互换；成功片段可追溯。 |
| **P09 同题问题–方案比较** | 基线与本文共享输入、阶段和空间锚点；在真实发生差异的部位对照，而不是各画一套不同世界。参照 ReAct Fig.1 与 I-JEPA Fig.2 的对齐思想。 | 本文补上的机制与可见改进。 | 图内标出结构差异或证据细节；caption 正面陈述本文机制与收益，正文解释原因。 | 给基线低分辨率/不同裁切；虚构基线失败；为了“平衡”取消本文视觉焦点。 | 对照条件一致；差异注释逐项有证据；baseline 仍完整可识别；本文优势一眼可见；结论与正文主张同向。 |
| **P10 效率–质量优势锚点** | 精简 Pareto / trade-off 图，直接标注方法名；Ours 使用统一强调编码，相关基线保留可读性。参照 I-JEPA / BYOL / Restormer 首图。 | 本文占据的性能–资源位置及已核实的收益。 | 图内用直接 gain / speedup 标注、单位、必要图例；实验定义、测量设置与统计说明在 caption / 正文。 | 所有点同等视觉权重；为了克制取消 Ours；用装饰“better”箭头代替真实可读数据；不一致横轴成本口径。 | 所有值由数据重建；收益宏与表/正文同源；方向标记与坐标含义一致；标签无覆盖；灰度也能识别 Ours。 |

## 4. 手绘、线稿与标准框图使用同一科学结构

风格是表现层，节点、边、对象状态与证据身份是内容层。应先锁定结构，再分别渲染标准框图、简笔线稿或手绘卡通版本。三个风格通过相同节点—边清单和对象映射验收，不能因手绘风格降低端口、方向、文字、裁切或 TeX 规则。

| 风格 | 适合承载的内容 | 保持精确的层 | 风格专属验收 |
|---|---|---|---|
| 标准二维框图 | 算法、网络、训练/推理、数学关系 | 矢量几何、端口、文字、公式、数据 | 对齐与线宽统一；模块/数据对象可区分；重心落在创新结构；无无意义立体效果。 |
| 简笔线稿 | 系统角色、真实对象的抽象、输入输出状态 | 路径拓扑和 TeX 标签仍独立 | 轮廓简化后对象仍可辨；同一对象在不同阶段保持身份；笔画与箭头不混淆。 |
| 手绘卡通＋技术结构 | 有助于理解的对象或场景、跨领域概念首图 | 科学文字、节点端口、箭头、数值、公式与真实证据独立组装 | 角色比例、视角、线条、色彩和细节层级一致；物件能说明机制；装饰不压过结果；不在插画里烘焙论文大段文字。 |
| 混合结果–架构图 | 真实图像/信号＋抽象机制 | 原始图像或数据面板受保护，叠加标签独立 | 实际输入输出不被生成式“美化”；关键 ROI 坐标共享；示意对象与实验结果在内部来源表中可区分。 |

**JEPA 类语义物件层的具体启示**：先区分真实观测、上下文选择、目标区域、编码表示、预测表示、位置条件、误差/一致性目标七类对象，再按实际方法删选；不是所有 JEPA 实现都具备完全相同的七类模块。采用同一图像坐标系约束 ROI；同一目标身份从图像区域贯穿位置条件与表示比较。纯抽象 embedding 用网格/向量形态，像素结果用真实图像形态。把 EMA、stop-gradient、target loss 等关系逐项写入内容规格，再决定哪些关系必须在图中显现、哪些由紧邻的 TeX 说明完成。[P2–P3]

## 5. 已核查的开源 skill 与框架

以下均为一手仓库和源码检查，代码许可已经实际读取。固定 commit 身份与读取文件清单见 `repository_identity.json`，不能把不同项目、fork 或版本混称为一套实现。下表的“成熟证据”是具体可检查内容，不使用 star 数作判断。

| 项目 / 固定身份 | 实际能力与成熟证据 | 可采用的流程部件 | 本包应替换的默认项 |
|---|---|---|---|
| **K-Dense scientific-visualization 1.4**；仓库 release v2.72.0，commit `06ce43d059369d7e1d7c3dad9f9df57c120f9368`；MIT | 有独立导出、颜色、尺寸/字体元数据脚本、示例与版本记录。已实际运行 palette audit 和 PDF metadata 两个无网络 CLI。[F1] | 真实数据→确定性图形→导出元数据→最终稿检查；作用域样式；物理尺寸不被 tight bbox 意外改写。 | 期刊 profile 是带日期的参考，不替代目标模板；PDF 脚本只看首页面字体资源，不能代替全文逐图与文字角色检查。 |
| **K-Dense scientific-schematics 1.10**；同 commit；MIT | 自然语言→PNG→视觉模型自评；源码限制 1–2 次生成，版本图与 review JSON 明确。[F2] | 明确组件/连接/标签的生成输入；版本化候选和 critique；用来探索构图或生成插画资产。 | 两轮上限、按文档类型自评分即停不作为交付逻辑；统一 sans/最小 10pt 也不能直接外推最终论文尺寸；文字与拓扑重构为可编辑源。 |
| **PaperVizAgent（原 PaperBanana 官方实现）**；`google-research/papervizagent`，commit `e088a8fff74cc363b6897c0843631fff76484908`；Apache-2.0 | Retriever / Planner / Stylist / Visualizer / Critic 分工；论文 v2 有 NeurIPS 2025 方法图基准与人评；源码的 **plot 路线生成 Matplotlib 代码**，diagram 路线调用图像生成。[F3] | 先参考同类论文，再制定内容与风格规格；保留候选和自评轨迹；图与 caption 分开。 | 读取到的 plot worker 最终保存 JPEG；需要另存真实数据、代码及矢量输出。参考数据缺失时自动绕过 Retriever、Critic 说无需修改而复用上一图，都不能让本流程省掉相应检查。 |
| **AutoFigure**；commit `d6e57ccfa28f9c344d73aaa77d955bc1fd4eb6c4`；MIT | 原论文 arXiv:2602.03828v2 标记 ICLR 2026；有 FigureBench、作者评审、SDK 与 SVG/mxGraph 中间结构，后续可做生成式增强。[F4] | 长文先抽取对象和关系；先结构后外观；精确文字独立渲染的思想。 | `max_iterations=5` 与 `quality_threshold=9` 是运行参数；文本修复、SVG 可解析、生成成功都不等于对当前论文的语义与出版质量验收。 |
| **AutoFigure-Edit**；当前 main commit `9382aad466eb367aea6dc1c7108ece8c1920cf53`；最近公开 release v1.1；MIT | ACL 2026 系统演示论文；raster draft→SAM 分割→SVG scaffold→透明图标组装；有编辑器、v1.1 release、运行产物说明。当前 main 与 release 分别记录，不视为同一快照。[F5] | 图标分离、固定 ID、结构母版与独立素材、可继续编辑的排版。 | 源码通过 SVG `<image>` 嵌入透明 PNG，所以是**可移动/替换的位图资产＋矢量结构**，不能写成每个图标内部均为矢量路径。默认 4K Lanczos 放大不是新增细节；最终尺寸与字体需重新验收。 |
| **AutoIllustrate**；commit `af1c9a43b8cbcf430089882b8f2b0f05ba25b217`；Apache-2.0 | Plan→Render→Inspect→Compose→Enhance→Verify；确定性 Python 几何、`.drawio`、检验与测试文件；逐箭头 semantic probes 有具体定义。[F6] | 所有端口/路径有坐标；图层与语义规格；每条边检查连接/方向/标签；面板与全图分层验收。 | medium 默认跳过 inspect/verify；full 也有有限次数。Helvetica 粗模块标签、统一 `strokeWidth=3`、不同颜色交叉免检、增强整画布都不能直接成为我们的标准。数据面板用原始确定性结果重新合成。 |

### 5.1 发现的关键设计差异

**不要把 PaperBanana 一概归为“所有图都靠图像模型”。** 当前官方 `agents/visualizer_agent.py` 的统计图分支生成并执行 Matplotlib 代码，同时保留代码；问题在于其展示 worker 导出 JPEG，最终交接仍应补齐矢量格式和数据来源。这与“生成图像当定量图”是两种不同能力。[F3]

**不要直接把“fully editable SVG”写成“全矢量可编辑”。** AutoFigure-Edit 的 `replace_icons_in_svg` 把透明 PNG 作为 `<image>` 放入 SVG。整体位置和文字/路径可编辑，与图标的每条内部线段可编辑是不同要求。本包应按对象记录 vector / raster / TeX 三种层的真实身份。[F5]

**验收必须保护承担语义的样式。** AutoIllustrate 的 style guide 把实线/虚线定义为不同流，但其箭头 probe 条款把样式变化排除在核心探针外。本包将“颜色/线型是否承载语义”写进契约：承担语义的属性逐项核查；纯外观属性由风格验收控制。改变边线颜色不自动豁免交叉检查。[F6]

**一个渲染成功的中间图不是完成态。** 生成器自评分用于定位问题；最终以源文档、实际数据、可编辑母版、编译稿和独立检查为依据。若已知问题仍在，换工具、换版式或重构相关层继续修复；不以轮数、token、预算或先前自评分终止质量闭环。

### 5.2 本轮确实运行了什么

- 对 K-Dense `palette_audit.py` 运行 `okabe_ito_on_white` / 白底 / graphical role：exit 0；五色与背景的对比筛查均通过，十对灰度比较中四对需复看。说明颜色工具可以提供明确检查信号，最终图仍需直接标签、形状/线型与实际缩印审读。
- 对 `image_metadata.py` 读取本地 SAM 官方 PDF：exit 0；识别 12 页、首页面 215.9×279.4 mm、首页面资源字典 15 个字体资源均嵌入。该工具没有检测图中每个标签的最终字号或视觉角色，因此本包保留额外的 PyMuPDF span 与实际 PDF 目视检查。
- 未调用上述项目的付费生成 API，未安装大模型权重；生成项目的功能判断来自已读取的源码、官方论文和产物规范。相关执行记录见 `local_smoke_evidence.json`。

## 6. 作者、会议与维护者公开指导的可迁移部分

| 来源身份 | 已读取内容 | 迁移到本包 | 适用范围 |
|---|---|---|---|
| **CVPR / ICCV / 3DV 官方 author-kit** [G1] | `sec/2_formatting.tex`；`preamble.tex` 与 teaser 模板为额外核查项 | 图按最终打印大小可读；字号与正文比例协调；用 `\centering` 避免 `center` 额外空白；caption 与交叉引用由 TeX 管理。 | 同一文件还给出 callout 使用 9pt Helvetica regular，因此不能把“与正文协调”误写成“所有图中文字只能 Times”。具体投稿版本跟随目标模板。 |
| **Claus O. Wilke，作者本人公开教材** [G2–G4] | Multi-panel figures；Titles/captions；Use larger axis labels | 多图逻辑排序与可比尺度；文章中的总标题进入 caption；标签与数据 marks 的比例一起调；实际最终尺寸审读。 | 作者方法指导，不是会议强制标准。字号过大也会破坏均衡，正好用于修正当前大号粗体问题。 |
| **MIT Biological Engineering Communication Lab** [G5] | Figure Design 的成功标准、信息媒介、论文/海报/演示差异、直标与聚焦案例 | 每图一个可复述主张，证据直接支撑；把视觉注意力给关键结果；图例能直标时减少来回查找。 | 教学经验指导。采用“主张+证据”的组织方法，不把其具体 caption 文体限制凌驾于当前论文语言指导。 |
| **SciencePlots 维护者官方文档与样式** [G6] | 样式叠加、`science` / `ieee` / `nature`、LaTeX 与 `no-latex` 路线 | 用共享样式控制文字、线宽与物理尺寸；多个 profile 对应不同稿件需求。 | 可复用样式库，不把名为 nature 的样式当所有顶会的字体规范。 |
| **Nature 官方研究图指南** [G7] | 字体、可编辑文字、单位、裁切、图层与最终输出 | 用真实导出文件检查字体与线条，文字/比例尺保持独立，图内装饰服务科学信息。 | Nature 的 Helvetica/Arial 与最终字号规定只用于相应稿件。不得用它覆盖 CVPR / NeurIPS / ICLR 的既有 TeX 栈。 |

本轮没有把未注明身份的论坛帖子提升为规范。公开经验的采用条件是：能解释具体读图问题、与当前图类相符、可在本稿最终 PDF 中验证。需要另做风格探索时可补充社区案例，但仍走同一质量门槛。

## 7. 与当前字体、留白、TeX 协作的接口

### 7.1 字体从稿件进入图，而非图反过来重写正文

保留论文既有 font preamble。每张图声明普通标签、次要标签、面板标签、强调标签、数学、代码/轨迹六种角色，映射到稿件已选字体栈。当前 serif 主线有 SAM 的真实例子支持；若目标模板或稿件使用 coordinated sans，则采用 regular sans，匹配正文的视觉尺寸、笔画重量与字间疏密。常规模块名无需全部加粗；把加粗留给少量层级入口或本文焦点。[P7, G1, G4]

新样本中，MAE Fig.1 为 ArialMT 约 6.332 PDF pt；I-JEPA Fig.3 使用 CMSS8 约 7.213 PDF pt，数学来自 Palatino/Pazo；BYOL Fig.2 是 CMR/CMMI 主字级约 7.824 PDF pt。它们说明不同作者有不同搭配；**这些观察值不成为本手册字号下限，也不改变既有正文**。精确 span 与区域见 `new_paper_font_spans.json`。

将图缩放到论文实际宽度后测字级；含 SVG 的工作流须同时记录 SVG unit、输出物理宽度与缩放比例。TeX 原生文字、PDF+TeX 或 PGF 均由最终 manuscript preamble 排版，不能在最后一步又让浏览器替换为本地 Helvetica/Arial。数学字体按角色检查，不能仅因 PDF 中出现 CMR/CMSY 就判“混搭失败”。

### 7.2 区分三种空白

1. **外部空白**：SVG viewBox / PDF MediaBox 内真正无内容的边带。测量所有可见对象、箭头尖、文本、嵌入图片可见区的联合 bbox 与四边距离；按该图预先声明的外边距修正。不能用加一个透明/白色大矩形的方式伪装填满画布。
2. **结构空白**：泳道、阶段、分组、局部展开之间的隔离。它承担读图功能，不能为了提高“占满率”全部压掉。对齐关系、局部内容密度和主阅读方向一起检查。
3. **TeX 浮动体空白**：图文件之外的 figure/caption/正文间隔。在编译稿里定位；不要通过盲裁图像或负 `\vspace` 去掩盖文件 bbox 与模板浮动规则问题。采用 `\centering`，其余间距跟随稿件模板。[G1]

任何“tight crop”都要在之后复测物理尺寸、文字字级、箭头尖和边界笔画。几何测量负责找问题，最终 PDF 目视负责确认结构呼吸感；一项总占用率不能代替这两者。

### 7.3 图内与 TeX 的稳定分工

**图内**保留对象身份、关键操作、必要符号、面板索引、直接收益、与可见证据绑定的短 callout、必须即时解码的图例。**Caption**给一个明确正面主张，接着说明面板、比较设置和必要读图定义。**正文**解释创新为何起作用，并引用本图定位机制或结果。**算法/公式环境**承担完整步骤和推导，**附录**承担复现细节及完整轨迹。图号、整段 caption、正文论证和防御性内账不烘焙进图像。[G1–G3, P1, P3–P5]

对同一收益，数据表、图中直标、caption 与正文共用一个计算值或 TeX 宏；不手工维护四份数字。内部校验的“该图支持什么”字段转换成正向 claim / evidence 映射；没有内容增量的“仅为示意”“不能单独证明”等尾句不进入 publication 文本。确有必要的设置描述直接写出条件与测量定义。

## 8. 从制作到验收的迭代结构

### 阶段 A：锁定主张、对象与关系

从论文提取本图唯一主张、读者必须看懂的创新、真实证据、对象类型、节点、边、训练/部署角色和变量。由论文内容检查者确认后，再选上表的版式语法。复杂方法可组合 P04＋P07 或 P06＋P10，但每个面板都要有清楚职责。

### 阶段 B：只比较结构候选

生成能表达同一事实的不同布局候选，评价主张是否突出、阅读路径是否清楚、语义物件是否恰当、局部展开是否有必要。此时不以插画精细度掩盖结构问题。选出的布局有完整节点和边的映射；调整布局不改变科学事实。

### 阶段 C：做资产与精确组装

AI 生成适合的语义插画资产；代码绘制图表、mask/ROI、token 网格、连接线和精确几何；TeX 排文字与数学。对象、边、标签和真实数据面板具有独立 ID。所有风格共享内容契约，分别具备自己的视觉样式契约。

### 阶段 D：编译、测量、独立读图

先检查源文件结构，再检查导出的 figure PDF，最后检查论文 PDF。独立读者先不看规划表，写出“图的主张、本文创新、输入到输出路径”，再对照规格。逐条边检查存在性、端口、方向、标签以及承载语义的线型/颜色；每个数据面板检查数据与显示变换；每个文字角色检查实际字体、字号、边界与 TeX 对应。

### 阶段 E：按问题根因修复并回归

语义错回到 A；层级混乱回到 B；资产不合适回到 C；导出/字体/裁切错修复导出层；caption/正文不配套修复 TeX。修改之后重新检查所有受影响关系及完整论文页，不用局部看起来改善替代整体回归。质量收敛才完成，不以固定轮数收尾。

### 最终必须全部满足的验收项

- **主张**：本图中心贡献可直接识别；Ours 具有清楚且一致的强调编码；真实优势没有被无信息的防御性措辞冲淡。
- **科学语义**：节点、边、状态变化、参数身份、训练/推理区别与正文/实现一致；逐条登记的检查无漏项、无未解决的主要错误。
- **比较证据**：样本、ROI、显示尺度、误差归一化与数据来源一致；对照方法保持可读；所有收益与真实计算一致。
- **视觉层级**：主干、创新局部、次级信息分层；不存在文本遮挡、误接、游离箭头、重复标签或无用装饰；当前图风格与同稿其他图一致。
- **字体与边界**：实际投稿尺寸下可读；文字角色遵循稿件字体栈；外边距/结构空白/TeX 间隔分别检查；箭头尖与最外缘笔画完整。
- **TeX 配合**：caption、正文、图例、公式和交叉引用各在正确位置；编译后页上效果通过；生成图中没有烘焙 figure number 或整段 caption。
- **交接**：真实数据、语义规格、资产、可编辑源、TeX、导出文件、工具身份与验收记录对应同一版本；Windows/macOS/Linux 使用相对路径与明确字体依赖，不依赖某个人机器上碰巧存在的系统字体。

## 9. 一手来源

### 论文样本

[P1]: https://openaccess.thecvf.com/content/CVPR2022/papers/He_Masked_Autoencoders_Are_Scalable_Vision_Learners_CVPR_2022_paper.pdf
[P2]: https://openaccess.thecvf.com/content/CVPR2023/papers/Assran_Self-Supervised_Learning_From_Images_With_a_Joint-Embedding_Predictive_Architecture_CVPR_2023_paper.pdf
[P3]: https://proceedings.neurips.cc/paper/2020/file/f3ada80d5c4ee70142b17b8192b2958e-Paper.pdf
[P4]: https://proceedings.neurips.cc/paper/2020/file/4c5bcfec8584af0d967f1ab10179ca4b-Paper.pdf
[P5]: https://arxiv.org/pdf/2210.03629v3
[P6]: https://openaccess.thecvf.com/content/CVPR2022/papers/Zamir_Restormer_Efficient_Transformer_for_High-Resolution_Image_Restoration_CVPR_2022_paper.pdf
[P7]: https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf
[P8]: https://openaccess.thecvf.com/content/ICCV2023/papers/Peebles_Scalable_Diffusion_Models_with_Transformers_ICCV_2023_paper.pdf

### 开源项目与论文身份

- **F1**：https://github.com/K-Dense-AI/scientific-agent-skills/blob/06ce43d059369d7e1d7c3dad9f9df57c120f9368/skills/scientific-visualization/SKILL.md
- **F2**：https://github.com/K-Dense-AI/scientific-agent-skills/blob/06ce43d059369d7e1d7c3dad9f9df57c120f9368/skills/scientific-schematics/SKILL.md ；库论文：https://arxiv.org/abs/2609.00065
- **F3**：https://github.com/google-research/papervizagent/tree/e088a8fff74cc363b6897c0843631fff76484908 ；论文：https://arxiv.org/html/2601.23265v2
- **F4**：https://github.com/ResearAI/AutoFigure/tree/d6e57ccfa28f9c344d73aaa77d955bc1fd4eb6c4 ；论文：https://arxiv.org/html/2602.03828v2
- **F5**：https://github.com/ResearAI/AutoFigure-Edit/tree/9382aad466eb367aea6dc1c7108ece8c1920cf53 ；release：https://github.com/ResearAI/AutoFigure-Edit/releases/tag/v1.1 ；论文：https://aclanthology.org/2026.acl-demo.6/
- **F6**：https://github.com/SakanaAI/AutoIllustrate/tree/af1c9a43b8cbcf430089882b8f2b0f05ba25b217 ；重点文件：`docs/pipeline.md`、`src/modes.ts`、`references/python_layout.md`、`references/style_guide.md`、`references/panel_inspect_agent.md`。

### 公开指导

- **G1**：https://github.com/cvpr-org/author-kit/blob/main/sec/2_formatting.tex ；https://github.com/cvpr-org/author-kit/blob/main/preamble.tex
- **G2**：https://clauswilke.com/dataviz/multi-panel-figures.html
- **G3**：https://clauswilke.com/dataviz/figure-titles-captions.html
- **G4**：https://clauswilke.com/dataviz/small-axis-labels.html
- **G5**：https://mitcommlab.mit.edu/be/commkit/figure-design/
- **G6**：https://github.com/garrettj403/SciencePlots
- **G7**：https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/

网页可引用 ref、PDF/代码 SHA256、源码路径和实图页路径集中在 `source_provenance.json` 与各 identity JSON 中。README、代码、论文的自述与本轮实际执行/目视检查分别记录。
