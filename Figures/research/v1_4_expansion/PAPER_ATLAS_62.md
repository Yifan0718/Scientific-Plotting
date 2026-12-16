# 62篇CS/AI论文图形速查图谱

本图谱收录新增62篇不同论文、113幅实际逐图审阅的目标图，其中每篇均有Fig.1。这里压缩为读图要点与可迁移规则；逐篇详细分析、版本、字号、bbox及审阅记录保留在相应研究文件。原图在链接的原论文中复核，本包不含第三方截图。

## 按研究领域查找

| 领域 | 论文数 | 入口 |
|---|---:|---|
| 语言模型、检索、工具与智能体 | 20 | [A01 Generative Agents](#a01) · [A02 Voyager](#a02) · [A03 Toolformer](#a03) · [A04 Tree of Thoughts](#a04) · [A05 Graph of Thoughts](#a05) · [A06 Reflexion](#a06) · [A07 Self-Refine](#a07) · [A08 Self-RAG](#a08) · [A09 Corrective RAG](#a09) · [A10 RAP](#a10) · [A11 LLM+P](#a11) · [A12 ReWOO](#a12) · [A13 HuggingGPT](#a13) · [A14 Chameleon](#a14) · [A15 WebGPT](#a15) · [A16 WebArena](#a16) · [A17 AgentBench](#a17) · [A18 SWE-agent](#a18) · [A19 AutoGen](#a19) · [A20 MetaGPT](#a20) |
| 视觉语言与表征学习 | 10 | [B01 ALIGN](#b01) · [B02 BLIP-2](#b02) · [B03 Flamingo](#b03) · [B04 LLaVA](#b04) · [B05 InstructBLIP](#b05) · [B06 DINO](#b06) · [B07 DINOv2](#b07) · [B08 iBOT](#b08) · [B09 SimCLR](#b09) · [B10 MoCo](#b10) |
| 三维图形、图像生成与视频 | 10 | [B11 Instant-NGP](#b11) · [B12 3D Gaussian Splatting](#b12) · [B13 Mip-NeRF 360](#b13) · [B14 DreamFusion](#b14) · [B15 InstructPix2Pix](#b15) · [B16 ControlNet](#b16) · [B17 Latent Diffusion Models](#b17) · [B18 SAM 2](#b18) · [B19 XMem](#b19) · [B20 DragGAN](#b20) |
| 图学习与消息传递 | 2 | [X02 GAT](#x02) · [X03 GraphSAGE](#x03) |
| 世界模型与机器人 | 14 | [C01 DreamerV3](#c01) · [C02 MuZero](#c02) · [C03 TD-MPC2](#c03) · [C04 Decision Transformer](#c04) · [C05 ALOHA ACT](#c05) · [C06 SayCan](#c06) · [C07 Code as Policies](#c07) · [C08 VIMA](#c08) · [C09 RT-1](#c09) · [C10 RT-2](#c10) · [C11 PaLM-E](#c11) · [C12 PerAct](#c12) · [C13 Octo](#c13) · [C14 OpenVLA](#c14) |
| 高效训练、存储与推理 | 6 | [C15 FlashAttention](#c15) · [C16 PagedAttention](#c16) · [C17 LoRA](#c17) · [C18 QLoRA](#c18) · [C19 Switch Transformers](#c19) · [C20 Speculative Decoding](#c20) |

## 按图要解释的任务查找

| 图的任务 | 优先打开的例子 | 必须保留的关系 |
|---|---|---|
| 连续行动与纠正 | [A01 图3](#a01)、[A19 图1](#a19)、[B18 图2](#b18)、[B20 图1](#b20)、[C06 图1](#c06) | 同一对象、动作、干预位置和前后状态 |
| 样本或证据筛选 | [A03 图2](#a03)、[A08 图1](#a08)、[A09 图2](#a09)、[B07 图3](#b07) | 来源身份、判据和保留/删除结果 |
| 对象跨表示 | [B11 图3](#b11)、[B14 图3](#b14)、[C12 图2](#c12) | 同一坐标、部件或任务对象的对应 |
| 方法结构比较 | [A04 图1](#a04)、[B06 图2](#b06)、[B16 图2](#b16)、[C18 图1](#c18) | 相同入口与同构布局，差异落在新增机制 |
| 数学与消息传递 | [B09 图2](#b09)、[X02 图1](#x02)、[X03 图1](#x03)、[C17 图1](#c17) | 变量身份、邻域/维度、合并运算 |
| 接口、代码与角色交接 | [A11 图1](#a11)、[A15 图1](#a15)、[A18 图3](#a18)、[A20 图1/2](#a20)、[C07 图1](#c07) | 谁得到什么、谁执行什么、交付何种产物 |
| 时间、存储与执行状态 | [C05 图5](#c05)、[C16 图5/6](#c16)、[C20 图1/5](#c20) | 逻辑时间/地址与物理操作的区别 |
| 结果或能力先行 | [A02 图1](#a02)、[B03 图1](#b03)、[B12 图1](#b12)、[C01 图1](#c01)、[C15 图1](#c15) | 比较预算、坐标、任务边界及证据类型 |

分类用于寻找适合的信息组织方式，不是质量排名。同一图可有多个索引标签；gallery、抽象状态图、接口截图和连续叙事在目录中分别保留其职责。完整113行图级目录见[catalogue.csv](catalogue.csv)，机器可读层级见[catalogue.json](catalogue.json)。

## 版本与字体的共同读法

A/B记录中的出版年与检查版本分开；C组保留首次预印本v1，年份不冒充最终出版年份。以下每条“锁定PDF”才是页码与测量所对应的版本。所有bbox使用PDF左上原点、单位bp；可见墨迹宽度不等于插图的页面框。

113幅图中18幅font_summary为空；其余也可能包含匿名Type3、轮廓字或局部栅格。已知正文家族不能填补图内未知字族；字体名称中的18pt也不是页面字号。字体事实与排版选择分开，详细证据见[group_a](group_a/FONT_FINDINGS.md)、[group_b](group_b/FONT_FINDINGS.md)、[group_c](group_c/FONT_FINDINGS.md)。

## 语言模型、检索、工具与智能体

<a id="a01"></a>

### A01 · Generative Agents

[Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442) · [锁定PDF](https://arxiv.org/pdf/2304.03442v2) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.7；Fig.5 / PDF p.8。

**索引：** 语义对象与任务场景 · 任务或能力群像 · 对象或符号状态变化 · 机制与架构。

城镇与放大框说明活动范围；同一角色按时间行动的图3才构成连续叙事。记忆检索机制另由图5解释。三图为整图栅格，不能从正文反推图内字体。

**可迁移：** 让场景、行为故事与内部机制分工；同一角色跨格保持身份，并显露行动结果。

<a id="a02"></a>

### A02 · Voyager

[Voyager: An Open-Ended Embodied Agent with Large Language Models](https://arxiv.org/abs/2305.16291) · [锁定PDF](https://arxiv.org/pdf/2305.16291v2) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.2。

**索引：** 结果与效率比较 · 机制与架构 · 数据与训练流程。

首图把物品里程碑放在发现曲线上，属于结果预告；图2以课程、程序改进、技能库组成闭环。技能积累来自成功后的写入，失败则回到改进过程。

**可迁移：** 将具体成就与进度位置对齐；区分技能检索、成功存储和失败反馈。

<a id="a03"></a>

### A03 · Toolformer

[Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/d842425e4bf79ba039352da0f658a906-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.2。

**索引：** 接口与工具交互 · 对象或符号状态变化 · 机制与架构 · 数据与训练流程。

工具调用直接插入同一文本，后续再展示采样、执行与筛选。有效和无效候选的差别让读者看到“外部信息何时真正有用”。

**可迁移：** 每一步保留同一个小样本；把过滤判据落实到可见的文本差异。

<a id="a04"></a>

### A04 · Tree of Thoughts

[Tree of Thoughts: Deliberate Problem Solving with Large Language Models](https://arxiv.org/abs/2305.10601) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/271db9922b8d1f4dd7aaef84ed5ac703-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 结构或条件对照 · 数学与计算结构。

四种相似起点的拓扑，对比直接输出、链式、多链投票与树搜索。节点和保留/剪枝关系已能表达贡献，无须额外人物。

**可迁移：** 让比较方法共享节点语义与入口，仅突出真实新增的搜索结构。

<a id="a05"></a>

### A05 · Graph of Thoughts

[Graph of Thoughts: Solving Elaborate Problems with Large Language Models](https://arxiv.org/abs/2308.09687) · [锁定PDF](https://arxiv.org/pdf/2308.09687v4) · 记录年 2024。

**已审图：** Fig.1 / PDF p.3；Fig.2 / PDF p.3。

**索引：** 机制与架构 · 结构或条件对照 · 数学与计算结构。

思维图的分叉、合并和反馈以拓扑解释新操作；具体任务让节点内容与抽象边的含义对应。所查为63页扩展版本，图页码不能套用会议短版。

**可迁移：** 同时交代“节点里是什么”与“边对它做什么”，合并操作应有可追踪的输入产物。

<a id="a06"></a>

### A06 · Reflexion

[Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/1b44b878bb782e6954cd888628510e90-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.4。

**索引：** 接口与工具交互 · 对象或符号状态变化 · 机制与架构。

轨迹和批注展示失败、反思及重试；架构图解释经验如何保留到下一次尝试。收益来自反馈改变后续行为，不能只画一句反思口号。

**可迁移：** 把被修正的具体内容与下一次行动对应起来，明确短期轨迹和长期经验。

<a id="a07"></a>

### A07 · Self-Refine

[Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/91edff07232fb1b55a505a9e9f6c0ff3-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.3。

**索引：** 机制与架构 · 对象或符号状态变化 · 接口与工具交互。

同一个模型承担生成、反馈与改写，但输出、反馈对象和新版本具有不同角色。示例文本中的局部改变比反复绘制模型框更能解释迭代。

**可迁移：** 固定任务与对象身份，逐轮显示意见落在哪个位置、产生什么修订。

<a id="a08"></a>

### A08 · Self-RAG

[Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection](https://arxiv.org/abs/2310.11511) · [锁定PDF](https://arxiv.org/pdf/2310.11511v1) · 记录年 2024。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 数据与训练流程。

检索并非始终发生；特殊评价信号控制取证、相关性和生成。输入条件与可见证据分支使“按需检索”成为可追踪行为。

**可迁移：** 把分支判据放在分支处，并保留证据来源与被采纳状态。

<a id="a09"></a>

### A09 · Corrective RAG

[Corrective Retrieval Augmented Generation](https://arxiv.org/abs/2401.15884) · [锁定PDF](https://arxiv.org/pdf/2401.15884v3) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4。

**索引：** 语义对象与任务场景 · 结构或条件对照 · 机制与架构 · 数据与训练流程。

任务示例先显示检索失败可能发生在哪里，再用质量评估引导保留、纠正或补充。评估结果决定路线，不能省成通用的检索→生成两框。

**可迁移：** 同一证据ID贯穿判断和处理；明确哪些内容被留下、改写或换源。

<a id="a10"></a>

### A10 · RAP

[Reasoning with Language Model is Planning with World Model](https://arxiv.org/abs/2305.14992) · [锁定PDF](https://arxiv.org/pdf/2305.14992v2) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.3。

**索引：** 机制与架构 · 数学与计算结构 · 语义对象与任务场景 · 对象或符号状态变化。

抽象规划树配具体积木状态，动作改变的是同一组物体的堆叠关系。世界模型预测、搜索和真实行动的职责需要分别标清。

**可迁移：** 用稳定颜色保持物体身份，让每条操作边对应一个可检查的前后状态。

<a id="a11"></a>

### A11 · LLM+P

[LLM+P: Empowering Large Language Models with Optimal Planning Proficiency](https://arxiv.org/abs/2304.11477) · [锁定PDF](https://arxiv.org/pdf/2304.11477v3) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.6。

**索引：** 机制与架构 · 接口与工具交互 · 语义对象与任务场景 · 对象或符号状态变化。

自然语言描述经PDDL送入经典规划器，再转回计划；机器人执行照片另展示行为顺序。最优规划职责属于明确的外部求解器。

**可迁移：** 角色与产物一一对应，保留语言表示、形式表示和执行接口之间的边界。

<a id="a12"></a>

### A12 · ReWOO

[ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323) · [锁定PDF](https://arxiv.org/pdf/2305.18323v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.3。

**索引：** 接口与工具交互 · 对象或符号状态变化 · 机制与架构 · 结构或条件对照 · 数据与训练流程。

证据编号把规划中的占位符、工具结果和最终求解连接起来；重复传递上下文的对照说明成本来源。解耦仍需保留真实依赖。

**可迁移：** 用固定证据ID追踪“待取得→已返回→被使用”，不要把依赖链画成任意并行。

<a id="a13"></a>

### A13 · HuggingGPT

[HuggingGPT: Solving AI Tasks with ChatGPT and its Friends in Hugging Face](https://arxiv.org/abs/2303.17580) · [锁定PDF](https://arxiv.org/pdf/2303.17580v4) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.3。

**索引：** 机制与架构 · 语义对象与任务场景 · 数据与训练流程 · 对象跨表示。

同一请求跨越照片、姿态、生成图与语音等产物，模型选择和执行有独立职责。任务对象让多模型协同有了具体可读的内容。

**可迁移：** 每个工具节点配实际输入输出，连线落在产物而非泛泛模块外框。

<a id="a14"></a>

### A14 · Chameleon

[Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models](https://arxiv.org/abs/2304.09842) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/871ed095b734818cfba48db6aeb25a62-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1。

**索引：** 机制与架构 · 接口与工具交互 · 语义对象与任务场景。

多个任务用短例子提出覆盖范围，一条详细路线展开工具选择与组合。图的作用是解释按条件编排，而不是要求每个任务经过同一流水线。

**可迁移：** 选择一条能触发关键分支的最小任务，标清条件及实际执行路线。

<a id="a15"></a>

### A15 · WebGPT

[WebGPT: Browser-assisted question-answering with human feedback](https://arxiv.org/abs/2112.09332) · [锁定PDF](https://arxiv.org/pdf/2112.09332v3) · 记录年 2021。

**已审图：** Fig.1 / PDF p.2。

**索引：** 接口与工具交互 · 结构或条件对照。

网页内容、引用和可用操作共同构成模型接口；图1是界面表示对照，并非模型内部架构。截图中的字不能由后续TeX统一替换。

**可迁移：** 接口贡献应展示模型真正看见什么、能发出哪些动作、得到怎样的观察。

<a id="a16"></a>

### A16 · WebArena

[WebArena: A Realistic Web Environment for Building Autonomous Agents](https://arxiv.org/abs/2307.13854) · [锁定PDF](https://arxiv.org/pdf/2307.13854v4) · 记录年 2024。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.3。

**索引：** 机制与架构 · 接口与工具交互 · 对象或符号状态变化。

环境总览交代站点与任务范围；具体网页操作序列才说明状态怎样被行动改变。不同站点概览不能直接连成同一个时间故事。

**可迁移：** 保留同一页面对象与任务目标，用关键界面状态解释操作顺序。

<a id="a17"></a>

### A17 · AgentBench

[AgentBench: Evaluating LLMs as Agents](https://arxiv.org/abs/2308.03688) · [锁定PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/e9df36b21ff4ee211a8b71ee8b7e9f57-Paper-Conference.pdf) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.2。

**索引：** 结果与效率比较 · 机制与架构 · 任务或能力群像。

首图先展示评测位置，后图再分解交互环境与任务组织。结果曲线和能力场景承担不同论证任务。

**可迁移：** 先说明待比较的能力，再让环境、动作与评测输出有明确对应。

<a id="a18"></a>

### A18 · SWE-agent

[SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering](https://arxiv.org/abs/2405.15793) · [锁定PDF](https://arxiv.org/pdf/2405.15793v3) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.2；Fig.3 / PDF p.4。

**索引：** 机制与架构 · 接口与工具交互 · 语义对象与任务场景 · 结构或条件对照 · 对象或符号状态变化。

开发者类比建立接口动机，真正贡献由搜索、定位和范围编辑等操作解释。未知Type3代码字体与已知子图字体必须分开记录。

**可迁移：** 围绕同一文件或错误展示定位与修改，接口标签应与真实命令一致。

<a id="a19"></a>

### A19 · AutoGen

[AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155) · [锁定PDF](https://arxiv.org/pdf/2308.08155v2) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4。

**索引：** 机制与架构 · 接口与工具交互 · 对象或符号状态变化。

对话中经历执行错误、依赖修复、目标变更与新图表，构成嵌入架构中的故事板。多个聊天角色本身不足以证明协作。

**可迁移：** 每次发言都应改变任务状态、产物或下一步责任，并让产物跨角色可追踪。

<a id="a20"></a>

### A20 · MetaGPT

[MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework](https://arxiv.org/abs/2308.00352) · [锁定PDF](https://arxiv.org/pdf/2308.00352v7) · 记录年 2024。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.4。

**索引：** 机制与架构 · 接口与工具交互 · 数据与训练流程。

角色专业化通过需求、设计、实现和检查等产物交接来表达。角色图标只有与明确的交付物和接收者配对才有信息。

**可迁移：** 画清“谁产出什么、谁使用它、反馈回到哪里”，避免角色头像围成空洞环。

## 视觉语言与表征学习

<a id="b01"></a>

### B01 · ALIGN

[Scaling Up Visual and Vision-Language Representation Learning With Noisy Text Supervision](https://proceedings.mlr.press/v139/jia21b.html) · [锁定PDF](https://proceedings.mlr.press/v139/jia21b/jia21b.pdf) · 记录年 2021。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 语义对象与任务场景 · 接口与工具交互。

训练区与检索应用区分开；埃菲尔铁塔加文字属性对应相关候选检索。保持的是查询语义，不能把结果误读成对原图像素的编辑。

**可迁移：** 用具体输入输出解释多模态接口，并在训练与应用之间保留清晰边界。

<a id="b02"></a>

### B02 · BLIP-2

[BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models](https://proceedings.mlr.press/v202/li23q.html) · [锁定PDF](https://proceedings.mlr.press/v202/li23q/li23q.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1。

**索引：** 机制与架构 · 语义对象与任务场景 · 数据与训练流程。

两阶段框架把可训练Q-Former置于冻结视觉模型与语言模型之间；雪花和重复查询方块保持训练角色。夕阳问答用于展示能力。

**可迁移：** 桥接模块的输入、输出和冻结状态比抽象“融合”标签更有解释力。

<a id="b03"></a>

### B03 · Flamingo

[Flamingo: a Visual Language Model for Few-Shot Learning](https://proceedings.neurips.cc/paper_files/paper/2022/hash/960a172bc7fbf0177ccccbb411a7d800-Abstract-Conference.html) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/960a172bc7fbf0177ccccbb411a7d800-Paper-Conference.pdf) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.4。

**索引：** 任务或能力群像 · 接口与工具交互 · 对象或符号状态变化 · 机制与架构 · 对象跨表示。

图1以任务示例和连续问答展示接口；图3以同一组猫狗图片贯穿视觉分支与交错图文序列。示例与架构分开后，各自职责清楚。

**可迁移：** 在每条模态路径保持实例身份，颜色持续区分训练状态或来源。

<a id="b04"></a>

### B04 · LLaVA

[Visual Instruction Tuning](https://proceedings.neurips.cc/paper/2023/hash/6dcf277ea32ce3288914faf369fe6de0-Abstract-Conference.html) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/6dcf277ea32ce3288914faf369fe6de0-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.4。

**索引：** 机制与架构。

极简架构仅用编码器、投影、语言模型和不同来源token表达机制。隐藏Courier乱码并不对应可见标签，文本提取量不能代表可编辑性。

**可迁移：** 模块少时保留真实计算拓扑即可；逐层确认可见文字，再决定字体替换。

<a id="b05"></a>

### B05 · InstructBLIP

[InstructBLIP: Towards General-purpose Vision-Language Models with Instruction Tuning](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9a6a435e75419a836fe47ab6793623e6-Abstract-Conference.html) · [锁定PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/9a6a435e75419a836fe47ab6793623e6-Paper-Conference.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.5。

**索引：** 任务或能力群像 · 接口与工具交互 · 机制与架构 · 语义对象与任务场景。

首图是能力问答集；方法图用披萨与烤箱的位置关系说明指令如何影响特征抽取。指令同时进入桥接模块与语言模型，双路径不能省略。

**可迁移：** 用可目视判断的对象关系承载条件，放大图解释条件作用的精确位置。

<a id="b06"></a>

### B06 · DINO

[Emerging Properties in Self-Supervised Vision Transformers](https://openaccess.thecvf.com/content/ICCV2021/html/Caron_Emerging_Properties_in_Self-Supervised_Vision_Transformers_ICCV_2021_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content/ICCV2021/papers/Caron_Emerging_Properties_in_Self-Supervised_Vision_Transformers_ICCV_2021_paper.pdf) · 记录年 2021。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.2。

**索引：** 结果与效率比较 · 结构或条件对照 · 机制与架构 · 数学与计算结构。

自然图与注意力图共享空间位置，提供可见证据；黑灰教师—学生架构则用对称结构和少数不对称操作解释方法。热图不等于人工分割真值。

**可迁移：** 用结构对称建立比较，再突出stop-gradient、centering和EMA等关键差别。

<a id="b07"></a>

### B07 · DINOv2

[DINOv2: Learning Robust Visual Features without Supervision](https://openreview.net/forum?id=a68SUt6zFt) · [锁定PDF](https://arxiv.org/pdf/2304.07193v2) · 记录年 2024。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.4。

**索引：** 结果与效率比较 · 结构或条件对照 · 对象跨表示 · 数据与训练流程 · 对象或符号状态变化。

首图展示跨姿态特征对应；数据图让同一缩略图经历去重、删除、保留和检索补充。最终数据组成可以追溯到之前的对象状态。

**可迁移：** 数据流程画出样本身份及处理结果，颜色坐标不得自动改称人工语义类别。

<a id="b08"></a>

### B08 · iBOT

[iBOT: Image BERT Pre-Training with Online Tokenizer](https://openreview.net/forum?id=ydopy-e6Dg) · [锁定PDF](https://arxiv.org/pdf/2111.07832v3) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.4。

**索引：** 结果与效率比较 · 机制与架构 · 对象或符号状态变化。

性能定位与token方法分图表达。方法图让两视图的颜色贯穿输入、token和损失，以斜线单独表示mask，区分CLS蒸馏与patch重建。

**可迁移：** 每种监督对象采用稳定的符号和路径，不让所有损失汇成无区别箭头。

<a id="b09"></a>

### B09 · SimCLR

[A Simple Framework for Contrastive Learning of Visual Representations](https://proceedings.mlr.press/v119/chen20j.html) · [锁定PDF](https://proceedings.mlr.press/v119/chen20j/chen20j.pdf) · 记录年 2020。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.2。

**索引：** 结果与效率比较 · 机制与架构 · 数学与计算结构。

结果图给出模型的性能位置；镜像的数学框架解释增强、编码和投影。训练后使用的是表征h，不能把投影头默认保留在应用路径。

**可迁移：** 数学关系清楚时可保持黑白和短符号，把训练目标与部署产物区分开。

<a id="b10"></a>

### B10 · MoCo

[Momentum Contrast for Unsupervised Visual Representation Learning](https://openaccess.thecvf.com/content_CVPR_2020/html/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content_CVPR_2020/papers/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.pdf) · 记录年 2020。

**已审图：** Fig.1 / PDF p.1。

**索引：** 机制与架构 · 数学与计算结构。

查询编码器、动量编码器和键队列说明静态概念结构。队列的实际入队、出队过程未在图1逐步展开，不能仅凭排列的键声称已有时间叙事。

**可迁移：** 需要讲更新时增加固定键身份的前后状态，而不是重复同一队列框。

## 三维图形、图像生成与视频

<a id="b11"></a>

### B11 · Instant-NGP

[Instant Neural Graphics Primitives with a Multiresolution Hash Encoding](https://nvlabs.github.io/instant-ngp/) · [锁定PDF](https://nvlabs.github.io/instant-ngp/assets/mueller2022instant.pdf) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.4。

**索引：** 结果与效率比较 · 结构或条件对照 · 对象跨表示 · 机制与架构 · 语义对象与任务场景。

同场景同ROI对照训练时间与参考；方法图把查询位置、不同分辨率角点、哈希表和插值对应起来。兔形轮廓是空间函数背景。

**可迁移：** 从可理解几何进入抽象编码时，固定查询点与角点身份，避免插画脱离计算。

<a id="b12"></a>

### B12 · 3D Gaussian Splatting

[3D Gaussian Splatting for Real-Time Radiance Field Rendering](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · [锁定PDF](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/3d_gaussian_splatting_low.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.5；Fig.4 / PDF p.6。

**索引：** 结果与效率比较 · 结构或条件对照 · 机制与架构 · 对象跨表示 · 对象或符号状态变化。

首图把质量、训练预算和渲染速度一起比较；密度控制图保持目标轮廓不变，让高斯团经过克隆、分裂和优化。箭头另分数据流与梯度。

**可迁移：** 状态示意固定目标，只改变算法真正更新的表示数量、范围和位置。

<a id="b13"></a>

### B13 · Mip-NeRF 360

[Mip-NeRF 360: Unbounded Anti-Aliased Neural Radiance Fields](https://openaccess.thecvf.com/content/CVPR2022/html/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.pdf) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4；Fig.3 / PDF p.4。

**索引：** 结果与效率比较 · 结构或条件对照 · 数学与计算结构 · 对象跨表示 · 机制与架构。

结果、坐标收缩与训练差异由三图分别承担。几何图沿同一射线维持映射对应；上下同构架构突出proposal与最终渲染职责。

**可迁移：** 对照布局保持共同底座，让新增模块及其监督端点成为唯一重点。

<a id="b14"></a>

### B14 · DreamFusion

[DreamFusion: Text-to-3D using 2D Diffusion](https://openreview.net/forum?id=FjNys5c7VyY) · [锁定PDF](https://arxiv.org/pdf/2209.14988v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.5。

**索引：** 任务或能力群像 · 结果与效率比较 · 对象跨表示 · 机制与架构 · 对象或符号状态变化。

输出gallery展示多视角结果；方法图让同一孔雀跨密度、法线、着色、渲染、加噪和残差。噪声与残差属于这条优化链。

**可迁移：** 对象跨表示时保持可辨认身份，精确区分冻结的二维模型与被更新的三维表示。

<a id="b15"></a>

### B15 · InstructPix2Pix

[InstructPix2Pix: Learning to Follow Image Editing Instructions](https://openaccess.thecvf.com/content/CVPR2023/html/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content/CVPR2023/papers/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.3。

**索引：** 结构或条件对照 · 对象或符号状态变化 · 数据与训练流程 · 机制与架构。

六对输入输出分别说明六项编辑，不能串成一个故事；数据生成与真实输入推理分区，避免把合成配对样本当成实际编辑测试。

**可迁移：** 前后对齐构图与局部变化，并明确每个例子是独立任务。

<a id="b16"></a>

### B16 · ControlNet

[Adding Conditional Control to Text-to-Image Diffusion Models](https://openaccess.thecvf.com/content/ICCV2023/html/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content/ICCV2023/papers/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.pdf) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.3。

**索引：** 任务或能力群像 · 结构或条件对照 · 机制与架构。

条件图保持轮廓或姿态，输出身份与风格可以变化；模块改造图在相同端口上突出可训练分支、冻结块和零卷积。

**可迁移：** 先说明保持哪种不变量，再用同构before/after解释新增路径。

<a id="b17"></a>

### B17 · Latent Diffusion Models

[High-Resolution Image Synthesis with Latent Diffusion Models](https://openaccess.thecvf.com/content/CVPR2022/html/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.html) · [锁定PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.pdf) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.4。

**索引：** 结果与效率比较 · 结构或条件对照 · 机制与架构 · 对象跨表示。

首图比较压缩重建质量；方法图以像素、潜空间、条件编码分区，Q/K/V、拼接和跳连各有图例。不同算子不能只靠同色箭头代替。

**可迁移：** 空间分区承担表征层级，连接类型承担运算语义，图注补充精确职责。

<a id="b18"></a>

### B18 · SAM 2

[SAM 2: Segment Anything in Images and Videos](https://proceedings.iclr.cc/paper_files/paper/2025/hash/45c1f6a8cbf2da59ebf2c802b4f742cd-Abstract-Conference.html) · [锁定PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/45c1f6a8cbf2da59ebf2c802b4f742cd-Paper-Conference.pdf) · 记录年 2025。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4；Fig.3 / PDF p.5。

**索引：** 语义对象与任务场景 · 机制与架构 · 任务或能力群像 · 对象或符号状态变化 · 接口与工具交互。

同一狗舌目标经历选中、传播丢失、补充点击与恢复，构成交互因果分镜；架构另解释记忆读写。图2/3可恢复字号，但匿名Type3家族仍未知。

**可迁移：** 固定视频、目标部位和帧位置，用独立箭头编码时间传播与人工介入。

<a id="b19"></a>

### B19 · XMem

[XMem: Long-Term Video Object Segmentation with an Atkinson-Shiffrin Memory Model](https://hkchengrex.com/XMem/) · [锁定PDF](https://arxiv.org/pdf/2207.07115v2) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.4。

**索引：** 结果与效率比较 · 机制与架构 · 对象或符号状态变化。

资源/质量比较先界定收益；方法图以连续舞者帧与目标掩码连接三类记忆。层级位置和连线来源稳定，更新频率仍由方法说明。

**可迁移：** 用连续对象解释“长期”，并明确不同记忆的更新、读取与压缩路径。

<a id="b20"></a>

### B20 · DragGAN

[Drag Your GAN: Interactive Point-based Manipulation on the Generative Image Manifold](https://vcai.mpi-inf.mpg.de/projects/DragGAN/) · [锁定PDF](https://arxiv.org/pdf/2305.10973v2) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4。

**索引：** 对象或符号状态变化 · 接口与工具交互 · 机制与架构。

同一狮子先张嘴再转头，handle、target和可变区域持续保留身份；方法图将变化放入latent更新、运动监督和点跟踪。其余案例独立。

**可迁移：** 每次操作显示明确目标与结果；跟踪点必须随对象变化，不能成为静止装饰。

## 图学习与消息传递

<a id="x02"></a>

### X02 · GAT

[Graph Attention Networks](https://openreview.net/forum?id=rJXMpikCZ) · [锁定PDF](https://arxiv.org/pdf/1710.10903v3) · 记录年 2018。

**已审图：** Fig.1 / PDF p.4。

**索引：** 机制与架构 · 数学与计算结构 · 对象或符号状态变化。

左侧计算逐边注意力，右侧聚合邻居与自身消息。颜色加线型表示独立头，不是权重大小或时间阶段；中心节点更新后仍是同一节点。

**可迁移：** 固定节点身份，明确邻域归一化、自身贡献以及拼接/平均的用途。

<a id="x03"></a>

### X03 · GraphSAGE

[Inductive Representation Learning on Large Graphs](https://proceedings.neurips.cc/paper_files/paper/2017/hash/5dd9db5e033da9c6fb5ba83c7a7ebea9-Abstract.html) · [锁定PDF](https://proceedings.neurips.cc/paper/2017/file/5dd9db5e033da9c6fb5ba83c7a7ebea9-Paper.pdf) · 记录年 2017。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 对象或符号状态变化。

采样、聚合、预测三格保持同一红色中心节点与邻域，逐层淡化未参与节点。箭头传递特征；蓝绿区分层级，不表示注意力。整图为栅格。

**可迁移：** 分镜中保留图拓扑与中心身份，只更新信息状态，避免用三张无关网络替代。

## 世界模型与机器人

<a id="c01"></a>

### C01 · DreamerV3

[Mastering Diverse Domains through World Models](https://arxiv.org/abs/2301.04104v1) · [锁定PDF](https://arxiv.org/pdf/2301.04104v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.3。

**索引：** 结果与效率比较 · 机制与架构。

物品里程碑属于结果图；方法图区分真实观察重建与想象状态上的actor–critic学习。想象分支只有初始观察，不能补画逐步真实图像。

**可迁移：** 让经验、潜变量和动作各有视觉角色，并将结果预告与训练机制分开索引。

<a id="c02"></a>

### C02 · MuZero

[Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model](https://arxiv.org/abs/1911.08265v1) · [锁定PDF](https://arxiv.org/pdf/1911.08265v1) · 记录年 2019。

**已审图：** Fig.1 / PDF p.3。

**索引：** 机制与架构。

同一状态经表示、动力学和预测网络进入规划与训练；搜索树是方法中的计算对象，并非真实环境分支。潜状态不要求还原成像素。

**可迁移：** 将环境观察、模型状态与搜索节点分层，明确每个输出供谁使用。

<a id="c03"></a>

### C03 · TD-MPC2

[TD-MPC2: Scalable, Robust World Models for Continuous Control](https://arxiv.org/abs/2310.16828v1) · [锁定PDF](https://arxiv.org/pdf/2310.16828v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.3 / PDF p.3。

**索引：** 结果与效率比较 · 机制与架构。

首图展示任务覆盖与模型规模，方法图再解释隐状态规划、价值和策略先验。规模曲线不承担模块解释。

**可迁移：** 用结果图提出优势，再在方法图中保留规划所需的状态、动作与评价路径。

<a id="c04"></a>

### C04 · Decision Transformer

[Decision Transformer: Reinforcement Learning via Sequence Modeling](https://arxiv.org/abs/2106.01345v1) · [锁定PDF](https://arxiv.org/pdf/2106.01345v1) · 记录年 2021。

**已审图：** Fig.1 / PDF p.1。

**索引：** 机制与架构。

回报、状态和动作在同一序列位置对应，模型据此前缀预测动作。裁图必须包含底部语义锚点，否则token条失去含义。

**可迁移：** 抽象序列的每类token都应映射到具体变量，并保留因果顺序。

<a id="c05"></a>

### C05 · ALOHA ACT

[Learning Fine-Grained Bimanual Manipulation with Low-Cost Hardware](https://arxiv.org/abs/2304.13705v1) · [锁定PDF](https://arxiv.org/pdf/2304.13705v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.4 / PDF p.4；Fig.5 / PDF p.4。

**索引：** 语义对象与任务场景 · 机制与架构 · 对象或符号状态变化。

硬件和操作场景说明示范来源；ACT结构说明动作块生成；时间聚合图显示多个块对同一未来时刻的预测怎样组合。三者职责互补。

**可迁移：** 保持未来时间坐标对齐，说明重叠动作来自不同预测时刻，不能画成随意平均。

<a id="c06"></a>

### C06 · SayCan

[Do As I Can, Not As I Say: Grounding Language in Robotic Affordances](https://arxiv.org/abs/2204.01691v1) · [锁定PDF](https://arxiv.org/pdf/2204.01691v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1；Fig.4 / PDF p.6。

**索引：** 对象或符号状态变化 · 结构或条件对照 · 机制与架构 · 语义对象与任务场景。

对照故事用同一任务揭示语言上合理但物理上不可行的选择；方法图把语言评分与可执行性评分组合，再将已完成动作写回上下文。

**可迁移：** 将失败条件落在场景中可检查的物体与能力限制，并画清两种评分的分工。

<a id="c07"></a>

### C07 · Code as Policies

[Code as Policies: Language Model Programs for Embodied Control](https://arxiv.org/abs/2209.07753v1) · [锁定PDF](https://arxiv.org/pdf/2209.07753v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.1。

**索引：** 语义对象与任务场景 · 机制与架构。

代码直接组织感知和控制接口，场景中的对象与变量对应。程序逻辑承载空间关系及循环，不能被简化成语言模型直接输出全部底层动作。

**可迁移：** 为代码变量保留可见对象，让控制调用的输入输出和场景状态一致。

<a id="c08"></a>

### C08 · VIMA

[VIMA: General Robot Manipulation with Multimodal Prompts](https://arxiv.org/abs/2210.03094v1) · [锁定PDF](https://arxiv.org/pdf/2210.03094v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.5。

**索引：** 语义对象与任务场景 · 对象或符号状态变化 · 机制与架构。

多模态提示把对象图像直接嵌入任务；有的示例含状态顺序，但任务群像并非一条完整剧情。方法图另展示提示编码与动作生成。

**可迁移：** 把提示中的指代和场景对象一一对应，保持目标、容器与顺序约束。

<a id="c09"></a>

### C09 · RT-1

[RT-1: Robotics Transformer for Real-World Control at Scale](https://arxiv.org/abs/2212.06817v1) · [锁定PDF](https://arxiv.org/pdf/2212.06817v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.3 / PDF p.6。

**索引：** 机制与架构 · 任务或能力群像。

首页整合训练任务与控制能力，方法图展开视觉、语言、TokenLearner与动作token。六帧历史是时间窗口，不是六种传感器。

**可迁移：** 压缩表示之后同步更新token数量，让工程参数只出现在解释设计的位置。

<a id="c10"></a>

### C10 · RT-2

[RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control](https://arxiv.org/abs/2307.15818v1) · [锁定PDF](https://arxiv.org/pdf/2307.15818v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 语义对象与任务场景。

数据格式、模型、部署三列将图文任务和机器人动作连接起来；输出动作token经过反token化进入物理控制。三个部署场景各自独立。

**可迁移：** 让训练表示、输出语法与部署接口共享同一转换链，避免暗藏未画出的翻译器。

<a id="c11"></a>

### C11 · PaLM-E

[PaLM-E: An Embodied Multimodal Language Model](https://arxiv.org/abs/2303.03378v1) · [锁定PDF](https://arxiv.org/pdf/2303.03378v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1。

**索引：** 语义对象与任务场景 · 机制与架构。

中心机制是连续观测与文本交错输入，周边场景说明语义落地。输出文本在机器人任务中仍由低层策略执行；蓝积木例子用遮挡解释规划。

**可迁移：** 保留控制接口，并以真实对象关系说明为什么必须执行这一步。

<a id="c12"></a>

### C12 · PerAct

[Perceiver-Actor: A Multi-Task Transformer for Robotic Manipulation](https://arxiv.org/abs/2209.05451v1) · [锁定PDF](https://arxiv.org/pdf/2209.05451v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.2 / PDF p.4。

**索引：** 语义对象与任务场景 · 任务或能力群像 · 机制与架构。

任务群像把“中间、右侧、短”等关系词落到可定位对象；机制图把抽屉场景体素化，并在同一空间预测动作。Q标签不等于在线奖励学习。

**可迁移：** 让输入与目标位置共享空间对象，并明确仿真、真机与机制图各自身份。

<a id="c13"></a>

### C13 · Octo

[Octo: An Open-Source Generalist Robot Policy](https://arxiv.org/abs/2405.12213v1) · [锁定PDF](https://arxiv.org/pdf/2405.12213v1) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.3。

**索引：** 语义对象与任务场景 · 机制与架构。

拼图形状表达输入输出接口的可替换性；方法图把比喻落到token与动作头。章鱼仅表示模型身份，不能代替结构证据。

**可迁移：** 每个视觉比喻都应在细图找到可核对的接口或运算对应。

<a id="c14"></a>

### C14 · OpenVLA

[OpenVLA: An Open-Source Vision-Language-Action Model](https://arxiv.org/abs/2406.09246v1) · [锁定PDF](https://arxiv.org/pdf/2406.09246v1) · 记录年 2024。

**已审图：** Fig.1 / PDF p.1；Fig.2 / PDF p.4。

**索引：** 机制与架构 · 语义对象与任务场景。

真实输入图像与指令沿两路在语言模型输入处合流，再转为七维动作。首页区分数据、模型、控制和开放资源；编号不是训练阶段。

**可迁移：** 保持图像目标、文字命令和动作空间一致，资源图标对应具体可获得内容。

## 高效训练、存储与推理

<a id="c15"></a>

### C15 · FlashAttention

[FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135v1) · [锁定PDF](https://arxiv.org/pdf/2205.14135v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2。

**索引：** 机制与架构 · 结果与效率比较。

存储层级、分块数据移动与时间收益相邻，构成约束—操作—结果论证。虚线大矩阵代表避免物化的中间量，精确注意力不等于稀疏近似。

**可迁移：** 让颜色编码循环角色，并保留计算、读写与输出的对应操作。

<a id="c16"></a>

### C16 · PagedAttention

[Efficient Memory Management for Large Language Model Serving with PagedAttention](https://arxiv.org/abs/2309.06180v1) · [锁定PDF](https://arxiv.org/pdf/2309.06180v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.1；Fig.5 / PDF p.5；Fig.6 / PDF p.6。

**索引：** 结果与效率比较 · 机制与架构 · 对象或符号状态变化。

显存占用连接到batch与吞吐；词块、块表和物理块对齐展示分配变化。逻辑顺序和物理位置必须分开，重排成一列会消除核心机制。

**可迁移：** 固定一条真实序列，用编号与新增状态让读者能手算一次地址映射。

<a id="c17"></a>

### C17 · LoRA

[LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685v1) · [锁定PDF](https://arxiv.org/pdf/2106.09685v1) · 记录年 2021。

**已审图：** Fig.1 / PDF p.1。

**索引：** 机制与架构。

同一输入并行进入原权重与低秩旁路，再在输出前相加。梯形宽度表达秩瓶颈，A随机、B零初始化固定初始增量。正文与图内字体不同。

**可迁移：** 形状尺寸对应真实维度关系，连线保持并联求和，数学符号保留专门排版。

<a id="c18"></a>

### C18 · QLoRA

[QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314v1) · [锁定PDF](https://arxiv.org/pdf/2305.14314v1) · 记录年 2023。

**已审图：** Fig.1 / PDF p.3。

**索引：** 结构或条件对照。

三列方法与三行组件对齐；更新、梯度流和CPU分页各用不同箭头。四位存储不能重画成四位计算，冻结权重也仍参与梯度传递。

**可迁移：** 比较图固定行列对应，并让每种箭头只承担一种机制。图1栅格字族保持未知。

<a id="c19"></a>

### C19 · Switch Transformers

[Switch Transformers: Scaling to Trillion Parameter Models with Simple and Efficient Sparsity](https://arxiv.org/abs/2101.03961v1) · [锁定PDF](https://arxiv.org/pdf/2101.03961v1) · 记录年 2021。

**已审图：** Fig.1 / PDF p.3；Fig.2 / PDF p.4。

**索引：** 结果与效率比较 · 机制与架构。

结果图先展示损失与规模；方法图在Transformer中定位改动，再展开两个token的top-1路由。虚线概率进入乘法节点，不是额外专家计算。

**可迁移：** 先定位局部改动，再用最小输入展示稀疏选择、未选路径和残差连接。

<a id="c20"></a>

### C20 · Speculative Decoding

[Fast Inference from Transformers via Speculative Decoding](https://arxiv.org/abs/2211.17192v1) · [锁定PDF](https://arxiv.org/pdf/2211.17192v1) · 记录年 2022。

**已审图：** Fig.1 / PDF p.2；Fig.5 / PDF p.6。

**索引：** 机制与架构 · 对象或符号状态变化 · 结果与效率比较。

重复前缀固定token身份，颜色与删除线区分接受、拒绝和纠正；独立时间图解释调用安排。首个拒绝之后不能继续沿用后续猜测。

**可迁移：** 状态图展示实际增量，时间图注明示意假设，不把色块长度当测量毫秒。
