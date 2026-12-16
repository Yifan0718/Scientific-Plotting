# P056 · OpenVLA 全文、评分口径与逐图表分析

## 固定来源及覆盖

Moo Jin Kim、Karl Pertsch、Siddharth Karamcheti 等18位作者，*OpenVLA: An Open-Source Vision-Language-Action Model*，arXiv:2406.09246v1，2024-06-13。固定来源：https://arxiv.org/abs/2406.09246v1；官方项目：https://openvla.github.io/ 。PDF SHA256：`9d44351d8ca2aafc11b28949c99d9a99bd1403598fcf9cca042bbfda2dceb706`。

实际读完32页，包括主文、全部参考文献、附录A混合、B每个任务的评分/泛化条件/详细结果、C对RT-2-X的预处理与查询适配。逐页显示1、4、7、8、9、10、21、22、25、26、27、28、29、31页的11图和6表，完整图计一项。正式附录在主PDF；官方页给paper/code/models及演示，未列出另一份正式文字补充PDF。视频存在但未声明观看；网页的训练15天与本v1写14天不同，分析以固定PDF为准。

## 全文机制与实验边界

OpenVLA 从 Prismatic-7B VLM 出发：单图同时进入DINOv2与SigLIP，patch特征在通道维拼接，经两层MLP进入Llama2-7B embedding，与指令token共同驱动自回归动作token。单臂7维相对动作每维256 bins，范围用训练动作的1%–99%分位，覆盖tokenizer末尾256低频token；不是新添256个特殊token，也不是用语言描述再调用技能。损失只算动作token；detokenizer还原各维控制值。当前模型无多图/历史/proprioception/action chunk，不能把未来方向绘成已实现功能。

训练混合约970k轨迹，限制单臂末端控制与第三人称相机，依Octo权重筛选；DROID早期10%，后1/3删除并重分配。Bridge首条全零动作去除降低停滞；RT-2-X对照使用始终查询第二高概率动作的既有workaround，动态先一后二更差被归因延迟。这些数据和推理条件不能隐藏后将胜出全归架构。224²与384²的开发试验无性能差、后者3倍训练时间；最终27epoch、固定2e-5、batch2048、64A100约14天。视觉encoder微调在这组任务重要，与部分VLM冻结经验不同。

“open-source”指本文训练代码/数据配方/权重在依赖预训练组件之上可复现；基础SigLIP/DINOv2/Llama2完整原始训练流程并未全部开放，论文脚注已限定。out-of-box在两种预训练包含的机器人上做OOD：WidowX17任务×10=170、Google12×5=60；Franka新设置为微调。Google纯0/1，但Bridge部分任务0/0.5/1，因而所谓success rate部分是评分均值，不能用所有行都当成功个数的二项模型。A/B配对相同初态控制了评估起点，不等于各方法训练数据和传感/动作能力相同。

Franka六tabletop任务99rollouts，DROID30rollouts；DROID每次0/1/2、满分60。由表6和附录评分**反算**：F5总体OpenVLA63.8%、Diffusion43.4%吻合(66.5+35)/159与(48+21)/159，亦即按99+60总满分加权，而非每个129rollout归一后等权（后者约65.1%、45.3%）。20.4优势是前一口径的百分点差，不能改成相对百分比；论文图注仅提129rollouts，复现需要补清这种评分权重推断。

第5.3/5.4的LoRA与量化试验脚注明确使用较小数据混合和**SigLIP-only模型**，不是主F2融合encoder的完全同一checkpoint。LoRA rank32训练97.6M约1.4%参数，batch16仍59.7GB；不能据1.4%断言任意消费卡可用。int8精度本身并非唯一因素：A5000仅1.2Hz偏离训练5Hz非阻塞控制，int4约3Hz，离线token accuracy相近，这是时延影响闭环的证据。结果的泛化和基准最优均限定于2024此版本测试范围。

## F1 · 开放VLA总览（PDF 1）

左训练数据照片堆叠/970k，中间基座VLM和动作微调、右机器人闭环，底部三平台照片与data/weights/code图标构成“来源→训练→使用”地图。视觉易读，灰色长标签略淡；底部应区分WidowX/Google直接评估和Franka微调，不让照片并列暗示全都零样本。数字970k是episodes不是任务或frames，模型7B是近似名义规模。图注描述发布物，正文脚注限定基础组件开放范围；改图保留这层范围而不扩大“fully”的含义。

## F2 · 融合视觉与动作token（PDF 4）

编号1/2/3依次视觉、projector、LLM，黄色DINOv2、蓝色SigLIP、绿色语言、紫色动作，使并行输入和动作输出易追踪。图像到两个encoder是并行而非串联，特征沿channel融合再投影；tokenizer只接文本，detokenizer位于LLM之后。右侧Δx/Δθ/ΔGrip是7维分组，不是只输出3个自由度；紫色少量方块是示意而非真实token数量。虚线边框定义模型范围，箭头需要在缩放后清楚；图注列模块，正文解释quantiles、256bins、损失及动作归一化。

## F3 · WidowX五种能力与总体（PDF 7）

左灰底aggregate，随后visual/motion/physical/semantic/language五组四色柱，下方各配任务照片和OOD定义。总体70.6对50.6；semantic36.3低于RT-2-X38.8，不能只保留红柱领先的组。分类任务数5/2/3/4/3不同，总体不是五柱简单平均；部分奖励0.5，均值包含partial。图注StdErr和170rollouts需要保留，照片是代表任务不代表唯一任务。原图通栏但解释小字紧密，改进可将简短定义放图注并增加类别字号，保留全部语义与SEM定义。

## F4 · Google分布内/外（PDF 8）

同四色、灰aggregate与两个条件组，图像例示Coke和人物照片语义；OOD两VLA均82.9，in-distribution为88对72，总体85对78.3。60rollouts中5个ID任务、7个OOD任务，不能把ID/OOD简单等权。这里0/1评分与F3含partial不同，跨图合并需声明。小图嵌正文右栏导致图例和误差条偏细，适合扩为单独整宽双面板；误差条重叠不是正式显著性检验。

## F5 · 七个新设置任务的适配（PDF 9）

五方法柱、顶部Franka-Tabletop/DROID括号、底部single-instruction/multi-instruction/visual三类，照片与任务同列；蓝Diffusion在pour93.3领先，红OpenVLA在move/knock/wipe更强，Octo在cover91.7领先。主结论是整体取舍不是逐任务统治。DP full具有history/proprioception/chunk/absolute控制，matched才与OpenVLA单图单相对动作对齐；OpenVLA scratch仍有VLM预训练，仅无OpenX。每组数值和图例太小，改进应加宽/分面，不删这两重要对照。总体63.8/43.4的159最大评分分母推断见上，图注必须说明partial与DROID两点制。

## F6 · 六类GPU的推理吞吐（PDF 10）

1080Ti/2080Ti/A5000/A100/RTX4090/H100各有BF16、8bit、4bit柱；♠标跨两GPU分片，H100 int8是N/A不是0。纵轴actions/sec不能换成tokens/sec，单动作包含多个autoregressive token。BF16/4bit受带宽与算子实现影响，int8更低不等于量化总是加速。原图注把H100同列入Ada Lovelace，是事实性笔误：NVIDIA官方产品页明确H100为Hopper（https://www.nvidia.com/en-us/data-center/h100/，已核查）；再绘应加勘误而不是照搬架构名。小柱图够比较，但精确速度应取数据，不能从像素猜到两位小数。

## F7 · 全部WidowX任务及语言配对（PDF 22）

整页浅绿/红/蓝/黄/灰分五类，每任务start/end两照片；后三行同初态分别给两个对象指令，虽然出现六组物体示例，评价按三种paired task计。Easy与normal eggplant起点不同，carrot height变化、AAA尺寸、cup关系都必须在图中保留。终态只是成功示例，不代表所有试验成功；完整图不能拆40个小照片算40复现。类别侧写大字有导航价值，照片标签较密；可加start/end统一列标，部分成功评分留正文，不能从两帧自行认定partial标准。

## F8 · 原训练场景对照（PDF 25）

七张训练数据截图呈2×3+右侧单图，展示flip/carrot/cup/eggplant/knife/spoon/lever，夹爪通常一开始已在目标上方。与F7不同物体外观、视角和起点本身解释评估更难，不应为美观裁齐到遮掉末端位置。原布局不完全规则但内容完整，可用等宽网格并明确“training initial states”，空第八格保留而非新增虚构任务。图注承担起点差异及Easy例外，正文说明无法精确重建原环境；它不是训练/测试严格单变量控制。

## F9 · Google十二任务场景（PDF 27）

上五ID、下七OOD，中间横线，任务照片标题标新背景/新对象/新关系/Internet照片；Taylor Swift场景在右侧独立扩展。移动“near”和放“on/in”的关系区别是OOD定义，不能缩写成一律pick-place。正文逐条只写到第11项，表5和本图仍明确第12人物语义任务，阅读清单按完整图/表12项记录，不凭漏写创造缺失试验。照片面积不编码权重；整图可重排成5+7整齐卡片但必须保留分布分区和关系词。

## F10 · Franka-ID/OOD对照（PDF 29）

六行任务、两列ID与OOD，左括号前三单指令后三多指令，右任务标签定位。carrot→eggplant、背景桌布、换全新对象、加distractors、物体翻转分别是不同扰动；不能全称“新物体”。相同机器人和镜头帮助识别场景变化，长图的目标物很小，适合分两页或给局部框但不删场景。原图注“详细见Fig10”自指不能代替评分规则，正确证据在B.3.1；caption应讲配置，正文明确示范数50/50/10/150/70/45及partial。

## F11 · DROID擦桌任务（PDF 31）

两张完整场景图ID和distractors，刷子、三个棕色待扫物、dustpan是核心，绿色背景和桌面杂物保留环境真实性。图像是初态，不能按静态照片给成功评分。满分须三个物体全扫入，一或二个仅1/2分；用图注显式阐明能避免把35/60分误说35成功。两照片尺度近似、顶端标签清楚，是比复杂拼版更可复用的场景对照布局。

## T1 · PEFT性能、参数与内存（PDF 10）

六行策略、success±SEM、train params百万、VRAM(batch16)，LoRA32/64缩进成同组；粗体full69.7±7.2与LoRA68.2±7.5反映相近均值，不能称统计等价已证明。97.6M与195.2M对参数内存的变化不能忽略基座驻留。full163.3GB、frozen156.2GB标*跨2GPU，59.7GB是单卡LoRA此batch的报告口径。实验33rollouts、SigLIP-only较小模型脚注是必要信息；建议表内增加variant注，避免读者以为主模型全量量化实验。

## T2 · 量化与闭环成绩（PDF 10）

三行BF16/int8/int4，71.3±4.8/58.1±5.1/71.9±4.7与16.8/10.2/7.0GB直接对照。4bit优于8bit的均值不能作为数值量化误差更小的证明，控制频率改变已在正文给出机制解释。80rollouts/8Bridge任务不是17任务主测试；也不是最少7GB显存即可完成任何配置训练。简表布局可保留，补控制Hz及模型变体脚注会显著提升可解释性，而不改原成绩。

## T3 · 27源采样混合（PDF 21）

两列精确比例含Fractal/Kuka12.7、Bridge13.3、FMB7.1、DROID10.0及两个<0.1。比例是采样权重不是原轨迹数；DROID脚注说明后1/3删除重分配，使本表并非全程固定分布。长表紧凑但字号尚可，引用橙色与数值区分，保留所有小数据源及小于号。迁移时可分列注明训练阶段，不能为了总和100简单把末期权重代回早期表。

## T4 · WidowX完整17项（PDF 26）

category、task、trials与四方法分数，多位小数0.5是partial累计并非半次试验。10个trial每项，图3五类可从此聚合；RT-1-X purplegrapes6高于OpenVLA4、tape3高于1等局部优势须保留。最末灰底aggregate强化总体，粗体标每行最佳可同时有并列。表太密，复现宜增行高/换行长任务；标题“#Successes”最好解释为sum of success scores，不能把小数四舍五入后重算SEM。

## T5 · Google完整12项（PDF 28）

ID/OOD同结构但每项5次且二元成功，最后78.3±5.4和85±4.6共同粗体因误差条重叠，论文没有给p值。第12项moveCoke nearTaylorSwift为RT-2-X3、OpenVLA2，保留语义泛化局部弱点。一个试验变20pp，单项排名不能推稳定优势。可迁移灰底均值与列对齐，需与T4区分评分制度和分母，不能借相同表头默认为完全相同统计过程。

## T6 · 新平台逐条件结果（PDF 31）

FrankaTabletop5Hz与DROID15Hz分两块，每任务ID/OOD两行及试验数；五方法列保留DP full/matched、Octo、OpenVLA scratch/full。原图很小，复杂长标签与百分数拥挤，重排要首先增字号和留分组而非省OOD行。OpenVLA carrot OOD40低于50，正文“每task至少50”指合并ID/OOD后的任务均值，不是每个测试条件。DPpour90+、Octocover91.7、OpenVLAwipe58.3体现不同专长。DROID按2点制评分，最后总体使用何种权重应由上文反算明确；此表不是129二项成功事件的列表。

## 可迁移绘图规则

本篇用统一方法色、aggregate灰底、任务照片对齐柱组、附录逐项定义评分，形成从主结论到可核查细节的良好链条。可靠复现最关键的是保留partial credit、模型变体、ID/OOD定义、输入/动作不匹配、数据清洗/RT-2-X查询策略和控制频率。没有这些信息，外观相近的柱图仍会传递错误实验结论。可改善小字、宽表和脚注埋藏问题，尤其把SigLIP-only及总评分权重提升到图注，不应删去语义泛化或精细单任务的反例。
