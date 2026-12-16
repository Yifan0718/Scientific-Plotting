# 22 · CS/AI论文图谱：从表达任务选择构图

当前全文研究入口是[完整论文阅读索引](../research/full_paper_library/READING_INDEX.md)、[全文与逐图逐表规则](../research/full_paper_library/READING_PROTOCOL.md)和[全文研究怎样进入绘图](24_full_paper_to_figure_rules.md)。逐篇分析涵盖各自锁定论文的正文、附录、正式补充材料与全部科学图表；按文献索引查看 150 篇论文及其来源。

下述62篇/113图是此前扩展阶段的明确研究范围，继续作为按任务检索的历史图谱使用；它不代替当前全文库，也不作为当前完整阅读数量。

新增研究的入口是 [62篇论文图谱](../research/v1_4_expansion/PAPER_ATLAS_62.md)：**62篇不同论文、113幅实际逐图审阅的目标图**，每篇均含Fig.1。图谱按领域与图的任务检索；完整版本、页码、字体、bbox和外链见 [研究说明](../research/v1_4_expansion/README.md) 与 [113行图级目录](../research/v1_4_expansion/catalogue.csv)。原论文图像在各条记录链接的原文中复核，不作为包内截图交付。

## 先决定图要完成什么解释

| 需要读者理解什么 | 可借鉴的组织方式 | 具体研究入口 |
|---|---|---|
| 一个动作为何改变结果 | 固定对象的前后状态，显示干预位置 | [SAM2 图2](../research/v1_4_expansion/PAPER_ATLAS_62.md#b18)、[DragGAN 图1](../research/v1_4_expansion/PAPER_ATLAS_62.md#b20) |
| 错误如何被反馈修正 | 目标、失败、诊断、修订与新产物 | [Reflexion](../research/v1_4_expansion/PAPER_ATLAS_62.md#a06)、[AutoGen](../research/v1_4_expansion/PAPER_ATLAS_62.md#a19) |
| 同一对象如何进入抽象表示 | 具体对象与表示逐层对应 | [Instant-NGP](../research/v1_4_expansion/PAPER_ATLAS_62.md#b11)、[DreamFusion](../research/v1_4_expansion/PAPER_ATLAS_62.md#b14) |
| 机制与基线差在哪里 | 相同入口、相同行列或镜像结构 | [DINO](../research/v1_4_expansion/PAPER_ATLAS_62.md#b06)、[ControlNet](../research/v1_4_expansion/PAPER_ATLAS_62.md#b16)、[QLoRA](../research/v1_4_expansion/PAPER_ATLAS_62.md#c18) |
| 特征怎样传播与更新 | 固定节点、邻域、消息及更新结果 | [GAT](../research/v1_4_expansion/PAPER_ATLAS_62.md#x02)、[GraphSAGE](../research/v1_4_expansion/PAPER_ATLAS_62.md#x03) |
| 时间或存储约束怎样影响效率 | 状态轨迹、地址映射与独立时间图 | [PagedAttention](../research/v1_4_expansion/PAPER_ATLAS_62.md#c16)、[Speculative Decoding](../research/v1_4_expansion/PAPER_ATLAS_62.md#c20) |

## 这批研究最稳定的规律

**对象身份比画风更关键。** Generative Agents的城镇是场景总览，角色晨间行为才是连续叙事；GraphSAGE的节点也能承担状态分镜。先列出对象、操作、不变量和终态，再决定照片、矢量、代码片段或场景插画怎样承载它们。[对应观察](../research/v1_4_expansion/PAPER_ATLAS_62.md#a01)

**箭头需要单一且可检查的职责。** SAM2区分时间传播与人工纠正，3DGS区分操作与梯度，QLoRA区分参数更新、梯度流和分页。图中的箭头应能回答“传递什么、触发什么、落在何处”。[对应观察](../research/v1_4_expansion/PAPER_ATLAS_62.md#b12)

**Fig.1不必承担全部机制。** Voyager、iBOT、DreamerV3等先呈现结果；Flamingo先呈现能力；真正机制在后图展开。首页可用任务—贡献—证据建立阅读目标，再把必要的细节放入后续图。[图谱按任务入口](../research/v1_4_expansion/PAPER_ATLAS_62.md)

**字体按角色协调，字号按最终物理尺寸检查。** 代码、普通标签、数学和图注有不同职责，现有全部字体模式继续保留。可提取文字、可识别字族和可编辑源文件是三项不同判断；18幅空字体摘要也不代表只有18幅存在未知字族。未知Type3与局部栅格都如实保留。[分组字体证据](../research/v1_4_expansion/README.md)

这些规律来自跨案例归纳；精确科学关系仍由当前研究的方法定义。迁移时保留能支持论点的对象和关系，不复制不适用于本方法的模块、图标或分镜步骤。
