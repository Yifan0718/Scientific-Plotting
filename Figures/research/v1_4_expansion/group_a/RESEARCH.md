# A组：语言模型、工具与智能体的科学图形研究

## 范围、完成情况与证据边界

本组新增 **20篇不同论文、38幅选定图、20幅Fig.1**。38幅图均在PDF渲染后，以单幅最终裁图单独显示并阅读；每篇另核对图注和相关方法段。视觉检查记录、版本与字节SHA见 `view_log.json`、`source_identity.json`；每个图框及字体摘要见 `papers.json`。`font_spans.json`保留真实PDF字体名、尺寸、样式标志和span坐标，以内容hash代替整段原文；`font_identity.json`补充字体资源与可读名称表。

这些记录研究的是明确版本的实际排版。正式会议或期刊归属与所检查的预印本版本分开登记；例如Voyager的TMLR 2024、AutoGen的COLM 2024均不能用来把2023预印本字体宣布为会议规则。CRAG限定于所检查的2024年v3，不混入检索时出现的2026年同名后续版本。WebGPT初稿年为2021，所检查v3修订于2022。

所有裁图坐标使用PyMuPDF页面左上原点；尺寸单位为PDF bp（1/72英寸），不直接等同TeX pt。图框排除主图注；保留图内子图标签。可见图框宽度不是作者原始绘图画布或includegraphics参数的逆向恢复。

## 最有根据的判断

**语义叙事依靠对象、动作和状态变化。** A01 Generative Agents图1的城镇与放大框是有意义的场景群像；图3才把同一角色的晨间行动按时间组织起来。A19 AutoGen图1中的对话有失败、修复、目标修改与新产物，是结构图中嵌入的真正对话故事板。A11 LLM+P图2和A16 WebArena图2分别以照片和网页界面构成动作故事，均不依赖手绘风格。[A01](https://arxiv.org/abs/2304.03442v2) [A19](https://arxiv.org/abs/2308.08155v2) [A11](https://arxiv.org/abs/2304.11477v3) [A16](https://arxiv.org/abs/2307.13854v4)

**有语义的对象流程也很有解释力。** A10 RAP保持同一组彩色积木，动作改变堆叠关系；A12 ReWOO保持证据编号从占位符到工具返回值；A13 HuggingGPT让同一任务跨照片、姿态、生成图与语音资源。这些图的价值是读者能跟随变换，不必都命名为漫画。A03 Toolformer和A06 Reflexion则以精确文本差异承担同样的解释任务。[A10](https://arxiv.org/abs/2305.14992v2) [A12](https://arxiv.org/abs/2305.18323v1) [A13](https://arxiv.org/abs/2303.17580v4) [A03](https://arxiv.org/abs/2302.04761) [A06](https://arxiv.org/abs/2303.11366)

**Fig.1的职责必须按论文论点决定。** A02 Voyager与A17 AgentBench先给结果，A15 WebGPT先解释输入界面，A04 Tree of Thoughts先用拓扑对照，A14 Chameleon用一条展开路线解释自适应工具组合。不能把首图统一成四个机器人加四个模块，也不能要求所有图先讲完整架构。[A02](https://arxiv.org/abs/2305.16291v2) [A17](https://arxiv.org/abs/2308.03688) [A15](https://arxiv.org/abs/2112.09332v3) [A04](https://arxiv.org/abs/2305.10601) [A14](https://arxiv.org/abs/2304.09842)

## 可直接迁移到新图的组织方式

| 信息任务 | 最适合的组织方式 | 本组证据 | 必须保留的关系 |
|---|---|---|---|
| 行动带来环境变化 | 同一角色的时间故事板 | A01图3、A11图2、A16图2 | 主体身份、动作、前后状态、可验证终态 |
| 系统能处理中间失败 | 目标—失败—诊断—修复—产物 | A19图1、A06图1 | 被改变的具体对象或文本片段；反馈影响下一步 |
| 条件改变处理路线 | 多个短输入，一条详细展开路线 | A08图1、A14图1 | 输入条件、分支判据、不同执行路径 |
| 新操作改变抽象表示 | 抽象图与具体对象并列 | A05图2、A10图2 | 节点所代表的实际内容、对应输入和输出 |
| 外部工具承担关键能力 | 产生物与责任边界对齐 | A11图1、A13图2 | 哪部分由LLM、工具、人或给定数据提供 |
| 质量筛选决定后续生成 | 同一证据ID贯穿评估和保留 | A03图2、A08图1、A09图2 | 来源身份、判据、被保留/丢弃的状态 |
| 重复上下文造成成本 | 显示相同内容的重复传递 | A12图2 | 重复载荷与工具依赖；解耦不是任意并行 |
| 接口设计是贡献 | 同一状态的表示对照，加实际命令 | A15图1、A18图3 | 模型看见的内容、动作语法及返回观察 |
| 角色专业化是贡献 | 角色—产物—接收者的交接 | A20图1/2 | 每个角色产生什么，谁使用它，如何反馈 |

## 叙事与架构配对的具体设计规则

先用一句话定义图想证明的优势，再选一个能触发这项优势的最小任务。物体与场景应携带这个任务的条件：空位、遮挡、已占用容器、缺失文件、错误行、重复样本或被拒证据都比无约束的机器人站姿更有信息。优先选择读者能目视判断的变化，例如瓶子被暂放以释放夹爪，代码中恰好一处条件被修正，文档编号从候选变成已采用引用。上述规则是对A11、A18、A03和A08的跨例推断，并非对这些论文提出额外机制主张。

用稳定的颜色、编号或轮廓保持对象身份。颜色可表示角色、状态、来源或方法，但同一图里应区分这些通道：同一角色的颜色不因成功而改变；成功状态可用勾、边框、短词或产物变化另行编码。对照组保持共同目标与初始条件，差异落在新方法实际作用的位置。多任务gallery中的各行不接时间箭头。示例结果不是实验统计，箭头与曲线不得暗示未经测量的幅度。

机制图负责图示故事所不能证明的内部计算。A01图3说明行为连续性，图5解释记忆检索；A06的下一次成功轨迹需要图2的长时经验记忆；A18的开发者类比需要图3的实际范围编辑。设计中可使用主图与局部放大、故事上排与机制下排、或概览与第二张方法图三种组织法。每条解释线应落在明确对象、端口或产物上，避免悬空指向大区域。

图注先交代图的职责和核心优势，再说明对象身份、不变量、动作与状态编码。正文承担算法定义、适用条件与细节。若图是示例、示意、真实截图或测量结果，应直接说明；不在图注里悄悄补出图中看不见的关键动作。数学和精确关系使用TeX或确定性布局，插画层只承载实际对象和场景，所有字体模式继续保留。

## 分类统计与未解决事项

38幅图按主要职责分类为：过程/架构示意23、带批注文本例子5、语义对象场景3、结果预告2、动作故事板2、连续叙事漫画1、接口对照1、架构与对话故事板混合1。分类数量不是质量排名；同一图可有辅助成分，主分类用于防止“任何插画都算漫画”。

六幅图是整图栅格，不能抽取内部字体：A01图1/3/5、A02图1、A20图1/2。五幅主要文字可抽取但家族无法辨认：A02图2、A04图1、A06图1、A18图1/2。A18图3还存在“代码Type3未知、子图说明Nimbus已知”的混合情形。A10数学小图、A13模型卡和A15/A16截图等也包含不可提取的局部文字。以上是明确记录的不确定性，未用正文家族或视觉相似性补猜。

## 逐篇观察

### A01 · Generative Agents: Interactive Simulacra of Human Behavior

年/venue：2023，UIST 2023。检查版本：arXiv:2304.03442v2。作者 arXiv v2；首页刊载 UIST 2023 与 DOI。

[来源](https://arxiv.org/abs/2304.03442) · [实际PDF](https://arxiv.org/pdf/2304.03442v2) · [出版归属证据](https://doi.org/10.1145/3586183.3606763)

检查：Fig.1（PDF p.1，原生可见宽504.4 bp）、Fig.3（PDF p.7，原生可见宽479.2 bp）、Fig.5（PDF p.8，原生可见宽443.9 bp）。

图1以城镇地图为底，用五个局部放大框展示不同生活场景；指示线定位空间，并不表示时间。图3以同一 John Lin 的晨间行动和底部时间轴形成真正的连续叙事。图5另用记忆、检索、计划与反思闭环解释机制。角色身份贯穿刷牙、淋浴、早餐、与家人交谈和出门；状态差异由地点、姿态、时间共同表达。先让读者看到可信行为，再解释经验如何进入记忆并影响后续行动。

**字体与TeX：** 三张图均为完整栅格，图内家族及字号 not extractable；正文实测 LinLibertineT 约9 bp。TeX负责正文、图注与后加标注；不能改变栅格中已经烧录的字。

**可迁移规则：** 概览场景、时间叙事、机制架构可分工；时间图保留同一对象和可见行动结果。

**具体避免：** 不要把地图连线误读为因果顺序，也不要只放记忆图标却省掉写回与检索。

**方法阅读：** PDF p.8 §4 / §4.1：自然语言经验组成记忆流；检索相关经验，计划与反思产生新的记忆，感知和历史共同影响行动。PDF p.7 §3.4 与 Fig.3：观察角色日程、交谈与协调，区分行为例证和机制声明。

### A02 · Voyager: An Open-Ended Embodied Agent with Large Language Models

年/venue：2024，Transactions on Machine Learning Research。检查版本：arXiv:2305.16291v2。实际检查 arXiv v2；TMLR 2024 由 OpenReview 正式 PDF 首页确认，未把该预印本字体当作 TMLR 规则。

[来源](https://arxiv.org/abs/2305.16291) · [实际PDF](https://arxiv.org/pdf/2305.16291v2) · [出版归属证据](https://openreview.net/forum?id=ehfRiF0R3a)

检查：Fig.1（PDF p.1，原生可见宽376.2 bp）、Fig.2（PDF p.2，原生可见宽378.0 bp）。

图1把物品图标贴在累计发现曲线的里程碑附近，并以技术树小窗解释发展阶段；它是结果预告。图2的课程、程序改进、技能库三列通过任务、反馈和技能检索相连。矿物、工具、代码和环境截图各自承担成果、可执行技能或反馈状态的角色。成功程序进入技能库，技能检索帮助新任务，积累而非单次演示是重点。

**字体与TeX：** 图1文字全栅格；图2标签可抽取为 Unnamed-T3，约4.82–6.20 bp，家族仍 not extractable；正文约10 bp。重新制作时由可配置文字层负责标签和代码，数学与图注交给TeX；不能由Type3猜原始家族。

**可迁移规则：** 把结果图中的具体成就与横轴进度对齐，机制图明确成功写入和失败返回两条路。

**具体避免：** 不要把工具图标当装饰散放，也不能将截图内的代码当可编辑文本。

**方法阅读：** PDF p.2 Introduction 与 Fig.2：自动课程、迭代提示及技能库组成探索闭环。PDF p.4 §2.2 Skill Library：技能作为可执行程序存储，并按新任务相关性检索。

### A03 · Toolformer: Language Models Can Teach Themselves to Use Tools

年/venue：2023，NeurIPS 2023。检查版本：official conference PDF。正式 NeurIPS 2023 PDF。

[来源](https://arxiv.org/abs/2302.04761) · [实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/d842425e4bf79ba039352da0f658a906-Paper-Conference.pdf) · [出版归属证据](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html)

检查：Fig.1（PDF p.2，原生可见宽396.0 bp）、Fig.2（PDF p.2，原生可见宽396.0 bp）。

图1用四种工具调用直接嵌入句子的例子说明介入位置。图2压缩为采样调用、执行、按损失筛选、回填数据四步，并把有效与无效候选并排。同一文本序列先产生API占位，执行后获得返回值；绿色与红色比较显示何种信息改善后续预测。优势由可保留的工具结果展示，过滤准则与最终训练序列形成可追踪关系。

**字体与TeX：** 正文Nimbus约10 bp；图内Roboto Light/Medium约6.6–7.04 bp，公式另含RobotoSerif和4.4 bp下标。文字可选无衬线；损失、下标、概率等应由数学排版统一，避免手工缩小拼字。

**可迁移规则：** 流程的每一步都展示同一小样本的变化，让抽象筛选落在可见差异上。

**具体避免：** 只画工具箱和箭头会遗漏调用何时进入原文以及何种调用被保留。

**方法阅读：** PDF p.2 §2 Approach：采样API调用并执行，将返回结果插入文本。PDF p.3 Sampling / Executing / Filtering API calls：比较含与不含返回值的预测损失，过滤无帮助的调用。

### A04 · Tree of Thoughts: Deliberate Problem Solving with Large Language Models

年/venue：2023，NeurIPS 2023。检查版本：official conference PDF。正式 NeurIPS 2023 PDF。

[来源](https://arxiv.org/abs/2305.10601) · [实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/271db9922b8d1f4dd7aaef84ed5ac703-Paper-Conference.pdf) · [出版归属证据](https://proceedings.neurips.cc/paper_files/paper/2023/hash/271db9922b8d1f4dd7aaef84ed5ac703-Abstract-Conference.html)

检查：Fig.1（PDF p.2，原生可见宽316.0 bp）。

图1以四种拓扑横向比较直接输出、链式、投票式多链和思维树；基线为灰色，树中绿色与红色标示评估结果。节点代表中间思维状态，分叉、保留和剪枝比拟人图标更直接地解释搜索。新意落在可比较的结构差异与状态评估，不依赖具体任务故事。

**字体与TeX：** 图中文字可提取，内部名font000000002a144e18不能还原家族；字号约5.41–7.57 bp且存在bold标志；正文约10 bp。节点短标签可由可切换文本系统排版；数学状态符号由TeX定义，勿把内部字体名当配置项。

**可迁移规则：** 多方法对照使用相同起点和节点语义，让唯一新增连接方式成为视觉重点。

**具体避免：** 勿仅凭绿色分支声称展示了回溯；原图子图字母有重复，也不应照抄。

**方法阅读：** PDF p.3 §3 Tree of Thoughts：思维分解、生成、状态评估与搜索共同构成框架；思维粒度须匹配任务。

### A05 · Graph of Thoughts: Solving Elaborate Problems with Large Language Models

年/venue：2024，AAAI 2024。检查版本：arXiv:2308.09687v4。检查 63 页 arXiv v4 扩展报告；AAAI 正式 PDF 首页确认会议与 DOI，未混用两版图页码。

[来源](https://arxiv.org/abs/2308.09687) · [实际PDF](https://arxiv.org/pdf/2308.09687v4) · [出版归属证据](https://ojs.aaai.org/index.php/AAAI/article/download/29720/31236)

检查：Fig.1（PDF p.3，原生可见宽504.0 bp）、Fig.2（PDF p.3，原生可见宽239.0 bp）。

图1扩展到五种推理拓扑，用状态色、虚线回溯和汇合边展示差异。图2用两行三列把聚合/生成分别映射到抽象图、数组和文章对象。数组片段与文章页使节点不再只是圆点；汇合操作有多个输入与一个新的产物。重点是组合多个已有思维与循环改进，而不只是增加分支数量。

**字体与TeX：** 图内真实PDF名为LiberationSerif，常见约5.24–7.42 bp，粗体用于层级；正文Nimbus约9.96 bp。正文同类衬线与图中衬线可以并存；保留字体选择，用TeX统一公式和下标。

**可迁移规则：** 抽象操作旁给一个最小具体对象例子，读者才能理解边传递什么。

**具体避免：** 不要照搬过小的黄色说明块；颜色状态需配图例和连接语义。

**方法阅读：** PDF p.3 §3.1 / §3.2：思维为顶点，边为输入依赖；图变换支持聚合和改进。

### A06 · Reflexion: Language Agents with Verbal Reinforcement Learning

年/venue：2023，NeurIPS 2023。检查版本：official conference PDF。正式 NeurIPS 2023 PDF。

[来源](https://arxiv.org/abs/2303.11366) · [实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/1b44b878bb782e6954cd888628510e90-Paper-Conference.pdf) · [出版归属证据](https://proceedings.neurips.cc/paper_files/paper/2023/hash/1b44b878bb782e6954cd888628510e90-Abstract-Conference.html)

检查：Fig.1（PDF p.2，原生可见宽396.0 bp）、Fig.2（PDF p.4，原生可见宽396.0 bp）。

图1按任务、轨迹、评估、反思、下一轮轨迹纵向对齐三个任务，红色失败片段与绿色修正互相对应。图2左侧机制图、右侧算法共享同一试次概念。错误炉位、括号顺序和作者职业是具体差异；长时经验记忆把批评传入下一次行动。反馈必须变成可复用的语言经验，并改变后续尝试。

**字体与TeX：** 图1内部字体名无法识别家族，主体约5.17 bp；图2示意标签Arial约5.27–6.71 bp，算法保留Nimbus与CMMI。算法、变量、下标交由TeX；结构标签可以采用独立字体角色。

**可迁移规则：** 失败、诊断和下一次改动三者在同一视觉列中对齐。

**具体避免：** 只有返回箭头或一句反馈不能表达跨试次记忆，也不要将文本轨迹表格称为漫画。

**方法阅读：** PDF p.3 §3 Reflexion：Actor、Evaluator与Self-Reflection配合，用语言反思改进下一次试验。PDF p.4 §3 Evaluator / Self-Reflection / Memory：区分当前轨迹的短时上下文与保存反思的长时经验记忆。

### A07 · Self-Refine: Iterative Refinement with Self-Feedback

年/venue：2023，NeurIPS 2023。检查版本：official conference PDF。正式 NeurIPS 2023 PDF。

[来源](https://arxiv.org/abs/2303.17651) · [实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/91edff07232fb1b55a505a9e9f6c0ff3-Paper-Conference.pdf) · [出版归属证据](https://proceedings.neurips.cc/paper_files/paper/2023/hash/91edff07232fb1b55a505a9e9f6c0ff3-Abstract-Conference.html)

检查：Fig.1（PDF p.2，原生可见宽356.0 bp）、Fig.2（PDF p.3，原生可见宽396.0 bp）。

图1以同一个模型M为中心，用编号弧线区分初稿、反馈与改写。图2把对话和代码两例排成初稿—反馈—修订三列。批评指出具体缺陷，修订文本或代码直接回应；求和循环变成闭式表达是可见的状态变化。同一模型承担多个角色，过程收益通过前后样本展示。

**字体与TeX：** 图1Times-Roman有8.31/12.46/18.28 bp层级，M另用AppleChancery；图2代码SFTT约8.97 bp，正文Nimbus约10 bp。模型符号与数学应统一定义；代码和普通说明保留独立字体角色，不把全部文本强改为正文家族。

**可迁移规则：** 短循环概览配一组可读的前后对照，可同时说明结构与实际变化。

**具体避免：** 脑形图标本身没有解释力；不能用无限环图代替停止条件和修订证据。

**方法阅读：** PDF p.2 §2 Self-Refine：同一模型先生成，再反馈，再根据反馈改写。PDF p.3 Feedback / Refine：迭代接收任务、已有输出与反馈，直到停止准则成立。

### A08 · Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection

年/venue：2024，ICLR 2024。检查版本：arXiv:2310.11511v1。检查标明 Preprint 的 arXiv v1；ICLR 2024 另由正式 proceedings 确认。

[来源](https://arxiv.org/abs/2310.11511) · [实际PDF](https://arxiv.org/pdf/2310.11511v1) · [出版归属证据](https://proceedings.iclr.cc/paper_files/paper/2024/hash/25f7be9694d7b32d5cc670927b8091e1-Abstract-Conference.html)

检查：Fig.1（PDF p.2，原生可见宽396.0 bp）。

图1把普通RAG与Self-RAG并排，保持同一提问与来源编号；右侧按段生成、判断相关性及支持性，再排序。底部另给无需检索的创作任务。文档1/2/3贯穿检索、候选回答和批评标记；状态变化通过同一证据的去留表达。是否检索与如何选择可靠生成都由具体分支说明，而非仅增加一个检索模块。

**字体与TeX：** 图内HelveticaNeue系列与AmericanTypewriter约5.16 bp，控制标记更小；正文Nimbus约9.96 bp。反思token是离散标签，可在可切换文本层设专门角色；数学定义与图注由TeX管理。

**可迁移规则：** 保留证据ID，并给一个触发检索和一个不触发的对照任务。

**具体避免：** 密集小标签在放大时可读，不等于最终版面合格；颜色芯片也不能代替标记语义。

**方法阅读：** PDF p.3 §3 / §3.1：模型生成检索与反思控制token，按片段评估证据相关性、支持性及输出质量。PDF p.2 Introduction末段：学习反思token并在推理时决定何时检索。

### A09 · Corrective Retrieval Augmented Generation

年/venue：2024，arXiv preprint。检查版本：arXiv:2401.15884v3。本记录限定 2024 年 arXiv v3；检索出现同名 2026 年 Findings 版本，未检查新版，不能替换本记录的图、方法或字体结论。

[来源](https://arxiv.org/abs/2401.15884) · [实际PDF](https://arxiv.org/pdf/2401.15884v3) · [出版归属证据](https://arxiv.org/abs/2401.15884v3)

检查：Fig.1（PDF p.1，原生可见宽214.0 bp）、Fig.2（PDF p.4，原生可见宽449.0 bp）。

图1用两组具体问答展示正确证据与误检证据导致不同答案，是因果语义场景。图2分为检索、知识修正、生成三个带状区域。正确、模糊、错误三种评估状态分别触发片段提炼、两路组合或网页补充，文档到知识片段的变化有可追踪编号。修正动作由检索质量决定，模糊状态同时保留内外两路。

**字体与TeX：** 图1TimesNewRoman约8.60 bp与Calibri粗体；图2Calibri/Arial/TNR混用；正文Nimbus约11 bp。分支标签可用可配置说明字体；集合、下标与三种知识输入公式由TeX保持一致。

**可迁移规则：** 先展示一个真实类型的失败，再逐一把判定状态映射到纠正动作。

**具体避免：** 机器人气泡不是时间漫画；不能让三个评估状态都流向同一个未区分的处理框。

**方法阅读：** PDF p.3 §4.1 / §4.2：检索评估给出三类置信状态，并通过分解、过滤和重组或外部搜索修正知识。PDF p.4 Fig.2及对应正文：三种评估状态决定内部、外部或组合知识的生成输入。

### A10 · Reasoning with Language Model is Planning with World Model

年/venue：2023，EMNLP 2023。检查版本：arXiv:2305.14992v2。检查 arXiv v2；EMNLP 2023 由 ACL Anthology 确认。

[来源](https://arxiv.org/abs/2305.14992) · [实际PDF](https://arxiv.org/pdf/2305.14992v2) · [出版归属证据](https://aclanthology.org/2023.emnlp-main.507/)

检查：Fig.1（PDF p.2，原生可见宽363.0 bp）、Fig.2（PDF p.3，原生可见宽451.0 bp）。

图1上方单条CoT与下方世界模型/推理智能体循环形成对照；图2将积木、数学、逻辑任务按状态—动作—新状态对齐。彩色积木身份保持不变而堆叠关系改变；选中路径、备选路径与奖励回传承担不同语义。预测动作后果与搜索路径回报形成规划，而不是只增加一棵树。

**字体与TeX：** 图1Comfortaa/Arial粗体约7.06 bp；图2Arial/Comfortaa约4.09–4.41 bp；多处数学标签是独立栅格，原家族不可抽取。新图应把状态、动作和奖励符号交由可编辑数学层，避免把公式截成小图。

**可迁移规则：** 动作放在两状态之间，保留同一对象，具体布局变化解释状态转移。

**具体避免：** 地球或大脑图标不能替代世界状态定义；灰色树枝须明确是未选路径。

**方法阅读：** PDF p.2 Introduction与Fig.1：同一LLM分别承担推理智能体和世界模型，使用搜索评估未来状态与奖励。PDF p.3 §3 / §3.1：定义自然语言状态、动作及世界模型的状态转移。

### A11 · LLM+P: Empowering Large Language Models with Optimal Planning Proficiency

年/venue：2023，arXiv preprint。检查版本：arXiv:2304.11477v3。以已检查的 arXiv v3 为准；不推断会议归属。

[来源](https://arxiv.org/abs/2304.11477) · [实际PDF](https://arxiv.org/pdf/2304.11477v3) · [出版归属证据](https://arxiv.org/abs/2304.11477v3)

检查：Fig.1（PDF p.2，原生可见宽404.0 bp）、Fig.2（PDF p.6，原生可见宽475.0 bp）。

图1以两种直接语言规划基线对照下方翻译—经典规划器—翻译路径，并用填色区分模块、生成文本与预先提供文本。图2用六张机器人照片组成动作故事板。黄色瓶子先被暂放以腾出夹爪，处理罐头后再取回放入目标位置；对象身份使中间绕行具有解释力。长程可行计划来自外部规划器，语言模型负责接口转换。

**字体与TeX：** 图1PDF名LiSungLight约9.83 bp，不按外观改称Times；图2标签Nimbus约8.97 bp，照片内文字不可抽取。PDDL与动作语句保留代码/说明角色；数学与图注由TeX控制，图片本身不受正文换字体影响。

**可迁移规则：** 区分外部给定与模型生成的产物；动作故事必须展示中间状态的必要性。

**具体避免：** 不可暗示模型自动获得人工给定的domain PDDL，也不能只选终点照片。

**方法阅读：** PDF p.3 §III.A–C：人工给定域描述；LLM转译问题，外部规划器求解，再转译计划。PDF p.6 Robot demonstration与Fig.2：实体机器人执行含暂放和取回物体的长程计划。

### A12 · ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models

年/venue：2023，arXiv preprint。检查版本：arXiv:2305.18323v1。以已检查的 arXiv v1 为准；不推断会议归属。

[来源](https://arxiv.org/abs/2305.18323) · [实际PDF](https://arxiv.org/pdf/2305.18323v1) · [出版归属证据](https://arxiv.org/abs/2305.18323v1)

检查：Fig.1（PDF p.2，原生可见宽371.0 bp）、Fig.2（PDF p.3，原生可见宽387.0 bp）。

图1将规划与工具结果置于上方、求解置于下方，蓝色证据占位符贯穿尚未执行的计划和返回内容。图2比较反复交错的调用与解耦后的依赖图。同一#E编号从引用变成具体证据，计划、证据和上下文各有稳定颜色。减少重复携带上下文，同时保留工具之间的必要依赖。

**字体与TeX：** 例子采用Consolas/CourierNew约4.75–5.89 bp；结构标签Calibri粗体；正文Nimbus约10 bp。证据占位符与代码可独立设等宽字体；令牌成本公式交给TeX，字体切换不能破坏编号对应。

**可迁移规则：** 显示一份内容被重复传送几次，比只减少方框更能解释效率来源。

**具体避免：** 解耦不等于所有工具并行；不能为简化版式删除依赖边。

**方法阅读：** PDF p.3 §2.1：Planner预先生成带证据引用的推理和工具计划。PDF p.4 §2.2：Worker执行有依赖的调用，Solver合并证据；重复上下文影响令牌成本。

### A13 · HuggingGPT: Solving AI Tasks with ChatGPT and its Friends in Hugging Face

年/venue：2023，NeurIPS 2023。检查版本：arXiv:2303.17580v4。检查 arXiv v4；NeurIPS 2023 由作者机构 Microsoft Research 出版记录确认。

[来源](https://arxiv.org/abs/2303.17580) · [实际PDF](https://arxiv.org/pdf/2303.17580v4) · [出版归属证据](https://www.microsoft.com/en-us/research/publication/hugginggpt-solving-ai-tasks-with-chatgpt-and-its-friends-in-hugging-face/)

检查：Fig.1（PDF p.2，原生可见宽391.0 bp）、Fig.2（PDF p.3，原生可见宽393.0 bp）。

图1把用户动物照片及检测结果放在控制器四阶段旁边。图2展开同一请求的任务规划、模型选择、执行和汇总，底部串起照片、姿态、新图、检测和语音产物。T1等任务ID与资源依赖贯穿不同阶段，让每个模态转换的输入输出可见。模型调度依据任务需求，并由真实中间产物证明路由作用。

**字体与TeX：** 主体Calibri约5.83–6.82 bp，图2含更大阶段标题；模型卡截图中字体不能抽取；正文Nimbus约10 bp。图内说明、代码及数学分角色设定；TeX不会替换模型卡截图内字形。

**可迁移规则：** 选一个贯穿全图的多模态任务，把路线与输出物一一对应。

**具体避免：** 只堆模型logo不能解释组合能力；不要用不可读的整段回复挤占关键依赖。

**方法阅读：** PDF p.2 四阶段概述：任务规划、模型选择、任务执行与响应生成分别承担不同职责。PDF p.4 §3 / §3.1：任务依赖和资源引用将多模型执行串联。

### A14 · Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models

年/venue：2023，NeurIPS 2023。检查版本：official conference PDF。正式 NeurIPS 2023 PDF。

[来源](https://arxiv.org/abs/2304.09842) · [实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/871ed095b734818cfba48db6aeb25a62-Paper-Conference.pdf) · [出版归属证据](https://proceedings.neurips.cc/paper_files/paper/2023/hash/871ed095b734818cfba48db6aeb25a62-Abstract-Conference.html)

检查：Fig.1（PDF p.1，原生可见宽394.0 bp）。

图1左侧三种问题用不同颜色路线连接不同工具链；只展开中间广告题的OCR、知识、推理和答案，另外两路保持概要。广告图像转成文字坐标、相关知识，再形成修辞判断；编号使模块调用顺序可追踪。任务改变时计划随之改变，中央变色龙仅标识系统身份。

**字体与TeX：** Arial regular/bold/bold-italic约5.35 bp，部分标签4.75 bp；正文Nimbus约10 bp。工具名、正文、代码分别配置；数学部分由TeX处理，不以开启usetex代替字体选择。

**可迁移规则：** 多条路线展示适应性，单条展开路线展示因果细节。

**具体避免：** 不要把三路全部展开成细小文字墙，也不能让所有任务走相同链而仍声称自适应。

**方法阅读：** PDF p.4 §3：工具库存、LLM规划及工具调用约束组成可组合推理系统。

### A15 · WebGPT: Browser-assisted question-answering with human feedback

年/venue：2021，arXiv preprint。检查版本：arXiv:2112.09332v3。初始论文年 2021；实际检查的 v3 修订日期为 2022-06-01。

[来源](https://arxiv.org/abs/2112.09332) · [实际PDF](https://arxiv.org/pdf/2112.09332v3) · [出版归属证据](https://arxiv.org/abs/2112.09332v3)

检查：Fig.1（PDF p.2，原生可见宽425.0 bp）。

图1并排同一浏览状态的人类GUI和模型文本观察，属于接口对照。右侧依次显示问题、引用、历史动作、页面、滚动状态和下一动作。同一网页以两种表示呈现；关键变化是信息编码形式，并无连续叙事时间。让读者理解语言模型实际收到什么以及可操作什么。

**字体与TeX：** 右侧SFTT0800约4.98 bp，子图说明Nimbus约8.97 bp；左侧截图原字体不可提取。纯文本观察可用等宽字体保持字段与动作对齐；TeX负责图注及数学，不能改变截图文字。

**可迁移规则：** 接口研究应展示实际观察与动作契约，必要时只放大关键字段。

**具体避免：** 不要用浏览器截图冒充模型输入；图1不是训练架构，方法依据须补读命令表和训练章节。

**方法阅读：** PDF p.3 §2 与 Table1：浏览命令改变网页状态，引用保存文本和来源，结束浏览后生成带引用的回答。PDF p.4 §3.2：行为克隆、奖励建模、强化学习与拒绝采样用于训练和选择。

### A16 · WebArena: A Realistic Web Environment for Building Autonomous Agents

年/venue：2024，ICLR 2024。检查版本：arXiv:2307.13854v4。arXiv v4 首页明确标示 ICLR 2024 conference paper。

[来源](https://arxiv.org/abs/2307.13854) · [实际PDF](https://arxiv.org/pdf/2307.13854v4) · [出版归属证据](https://arxiv.org/abs/2307.13854v4)

检查：Fig.1（PDF p.2，原生可见宽396.0 bp）、Fig.2（PDF p.3，原生可见宽396.0 bp）。

图1以网站、工具、智能体和功能验证器呈现任务环境。图2从博物馆信息检索、地图路线到README提交构成网页操作故事板。用户目标始终不变，页面内容和提交产物逐步改变；成功由仓库状态与答案检查判定。评测依据可验证的任务完成状态，而不仅是一串相似点击。

**字体与TeX：** 图1Palatino约7.19 bp，验证器TNR更小；图2TNR约8.45 bp，网页截图文字是栅格；正文约10 bp。衬线说明完全可行；链接、任务句和数学各有角色，图注及符号由TeX统一。

**可迁移规则：** 界面故事的最后一格展示可验证的产物或状态。

**具体避免：** 网站logo只能表范围，不能单独解释操作能力；不要以聊天回答替代真正提交物。

**方法阅读：** PDF p.3 §2.1 / §2.2：任务建模为部分可观测交互过程，使用真实环境状态检查成功，并提供多个独立网站与工具。

### A17 · AgentBench: Evaluating LLMs as Agents

年/venue：2024，ICLR 2024。检查版本：official conference PDF。正式 ICLR 2024 PDF。

[来源](https://arxiv.org/abs/2308.03688) · [实际PDF](https://proceedings.iclr.cc/paper_files/paper/2024/file/e9df36b21ff4ee211a8b71ee8b7e9f57-Paper-Conference.pdf) · [出版归属证据](https://proceedings.iclr.cc/paper_files/paper/2024/hash/e9df36b21ff4ee211a8b71ee8b7e9f57-Abstract-Conference.html)

检查：Fig.1（PDF p.1，原生可见宽376.0 bp）、Fig.2（PDF p.2，原生可见宽352.0 bp）。

图1用雷达图比较能力分布，用排序条形图比较总分，并以分区颜色标识模型组。图2另列交互挑战、智能体与八种环境。数据库、卡牌、家务和网页对象解释任务覆盖；图1仅报告聚合结果，没有动作时间线。环境多样性与模型表现差距分别由概览和结果图承担。

**字体与TeX：** 结果图DejaVuSans约4.49–7.42 bp；环境图OpenSans/HelveticaNeue混用；正文Nimbus约10 bp。坐标轴和图例归绘图字体配置，任务说明可另设角色；数学和论文图注归TeX。

**可迁移规则：** 基准介绍将任务覆盖与测量结果分开，并给清晰分组图例。

**具体避免：** 不能把雷达面积当作独立定义的总能力；小字很多的图仍须按最终版面检查。

**方法阅读：** PDF p.3 §2：采用多轮环境交互评估，记录结束原因与任务成功，并为模型定义统一交互策略。

### A18 · SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering

年/venue：2024，NeurIPS 2024。检查版本：arXiv:2405.15793v3。检查 arXiv v3；PDF 首页标示 NeurIPS 2024。

[来源](https://arxiv.org/abs/2405.15793) · [实际PDF](https://arxiv.org/pdf/2405.15793v3) · [出版归属证据](https://arxiv.org/abs/2405.15793v3)

检查：Fig.1（PDF p.1，原生可见宽267.0 bp）、Fig.2（PDF p.2，原生可见宽360.0 bp）、Fig.3（PDF p.4，原生可见宽396.0 bp）。

图1紧凑表达模型经ACI操作计算机并接收反馈；图2以人使用IDE类比模型使用ACI；图3再展示真实文件视图、思考与精确行范围编辑。文件、行号、命令和返回内容形成操作契约；语义类比由具体代码例子补足。贡献在代理与计算机的接口设计，而不是换一个语言模型。

**字体与TeX：** 前三图主体是Unnamed-T3，可抽取文字和字号但家族not extractable；图3子图说明另有Nimbus，不能据此把代码也归Nimbus。新图中的代码保留等宽可编辑层；行范围、变量和图注有统一排版责任。

**可迁移规则：** 一个接口概念图后紧跟一个输入—动作—反馈的最小真实例子。

**具体避免：** IDE类比不是流程证据；抽出的Type3文字也不证明原始绘图源文件可编辑。

**方法阅读：** PDF p.2 §2：定义Agent-Computer Interface作为LLM动作与计算机环境之间的交互层。PDF p.3 §2原则 / §3：导航、搜索、文件查看和编辑接口减少代理交互负担。PDF p.4 文件查看与编辑、上下文管理：以紧凑观察、范围编辑和错误反馈支持修复任务。

### A19 · AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation

年/venue：2024，COLM 2024。检查版本：arXiv:2308.08155v2。图文与字体来自 arXiv v2（2023）；COLM 2024 由作者机构出版记录确认，未声称检查了正式 COLM 排版。

[来源](https://arxiv.org/abs/2308.08155) · [实际PDF](https://arxiv.org/pdf/2308.08155v2) · [出版归属证据](https://www.microsoft.com/en-us/research/publication/autogen-enabling-next-gen-llm-applications-via-multi-agent-conversation-framework/)

检查：Fig.1（PDF p.1，原生可见宽396.0 bp）、Fig.2（PDF p.4，原生可见宽371.0 bp）。

图1左侧组件、中央会话拓扑、右侧对话故事板层层具体化。右侧连续经历绘图、缺包、安装、得到图、用户改成百分比、生成新图。图2再连接配置代码与运行时会话。稳定的角色颜色与消息归属让失败和修复可追踪，最终图形随用户目标改变。多代理对话同时承载计算与控制流，人也能在中间改变任务。

**字体与TeX：** 图1消息Chalkboard约4.80 bp，标题Arial/Calibri约6.37 bp；图2Monaco代码约4.85–6.44 bp。对话、代码、结构标题可独立切换字体；数学与图注统一，保留不同角色的视觉层级。

**可迁移规则：** 对话故事板应让每轮消息造成可见的新动作或产物。

**具体避免：** 只有头像和气泡不能算语义漫画；示例折线图也不能冒充论文实验数据。

**方法阅读：** PDF p.3 §2.1：可会话代理结合LLM、人类输入与工具能力。PDF p.4 §2.2：开发者指定回复行为，会话执行时承担计算与控制流。

### A20 · MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework

年/venue：2024，ICLR 2024。检查版本：arXiv:2308.00352v7。检查 arXiv v7；PDF 首页明确标示 ICLR 2024 conference paper。

[来源](https://arxiv.org/abs/2308.00352) · [实际PDF](https://arxiv.org/pdf/2308.00352v7) · [出版归属证据](https://arxiv.org/abs/2308.00352v7)

检查：Fig.1（PDF p.2，原生可见宽392.0 bp）、Fig.2（PDF p.4，原生可见宽396.0 bp）。

图1以人类SOP映射多个代理角色，需求、设计、任务和代码沿流程交接；右侧游戏请求与验收是结果场景。图2将共享消息池与工程师的记忆、执行、调试闭环并置。每个角色对应明确产物和接收者，测试反馈返回代码修改，而不只是角色之间聊天。标准流程约束任务分工，产物和消息控制后续行动。

**字体与TeX：** 两张完整图均为栅格，图内字体家族、字号及粗斜体not extractable；正文Nimbus约9.96 bp。新图应将角色标签、产物和代码重建为可切换文字层；TeX只能控制外部正文和新叠加的文本。

**可迁移规则：** 角色图必须标明各自产物和下一接收者，放大一个具体调试环即可。

**具体避免：** 角色emoji、验收对话或金币不能代替代码质量证据，也不能把整个SOP称为漫画。

**方法阅读：** PDF p.4 §3 / §3.1：角色专业化与SOP组织协作，产物通过共享消息机制传递，并在执行反馈中修正。
