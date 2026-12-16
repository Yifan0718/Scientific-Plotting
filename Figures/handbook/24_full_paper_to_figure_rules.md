# 24 · 全文研究怎样进入绘图

全文研究的作用是弄清作者要解释的科学关系，再把这些关系可靠地放进图和论文。每篇论文的研究问题、方法、实验及逐图逐表分析保存在[完整阅读索引](../research/full_paper_library/READING_INDEX.md)指向的独立记录中。本章把这些分析转成绘图时能执行的决定，并用实际案例说明决定如何落地。论文完成计数和复现终验计数分别维护；研究分析、开发预检和最终冻结后的三轮审读承担不同职责。

按科学任务选择表达策略时，可结合[全文研究综合：14类可迁移策略](../research/full_paper_library/SYNTHESIS_FOR_FIGURE_WORKFLOW.md)中的精确图表与分析锚点；完整书目及锁定源、分析哈希见[150篇文献表](../research/full_paper_library/LITERATURE_150.csv)。策略索引帮助选择组织方式，不另增阅读或复现计数。

## 1. 先固定作者的科学内容

开始构图时，取得作者已确定的主张、方法名称、输入输出、必要条件、数据和对应正文。绘图者负责忠实表达、查清对象对应、补齐作者要求的信息并解决可读性问题。内部核对记录独立保存；研究审稿不是绘图任务自动附带的权限。作者确认的结论不能在制作过程中被擅自改成试探、否定或自我削弱的句子。[作者主张与科学忠实性](../AUTHOR_CLAIM_FIDELITY.md)与[语言指导接口](13_language_guidance_integration.md)共同约束这一范围。

每幅图的工作记录至少应能回答下面的问题。这里是内容接口，不要求把记录文本印在图上。

| 要固定的内容 | 具体记录 | 它决定什么 |
|---|---|---|
| 作者的回答 | 主张原义、方法标准名、研究中的位置 | 标题、第一视觉焦点、图注结论 |
| 对象身份 | 实际变量、数据系列、样本、输入条件、模型组件 | 哪些对象须持续对应，哪些可以重排 |
| 操作与关系 | 变换、连接、时间顺序、比较方向、公式和单位 | 箭头、包含关系、坐标轴、面板顺序 |
| 完整范围 | 原图每个面板、图例、条件、指标、公式、输入提示 | 本次完整图必须保留什么 |
| 图文分工 | 图面需独立识别的关系；图注解码；正文推导 | 短标签、完整定义及必要说明的位置 |
| 来源身份 | 论文ID、版本、源文件SHA、页码、原图号 | 防止不同版本或相似题材被混用 |

例如，Decision Transformer 的返回值、状态和动作不是三个普通任务卡片，而是按时间交错进入同一因果序列的不同模态；动作预测位置与状态token对应。Octo 的“新观测”和“新动作空间”则是可变输入输出接口，不能只用一个“Finetuning”框代替。二者都用Transformer，却需要不同的图面组织。[Decision Transformer全文分析](../research/full_paper_library/papers/P046/analysis.md)、[Octo全文分析](../research/full_paper_library/papers/P055/analysis.md)

## 2. 完整阅读的边界必须清楚

选定论文后，正文、方法、实验、结论、附录以及作者/出版方实际提供的正式补充材料共同构成阅读对象。独立补充PDF和其中的科学图表须进入清单；正式视频若承载独有实验结果，实际查看完整内容并记录时间范围、场景和方法覆盖。项目网页的重复演示或宣传片可另列实际观看范围，不把链接存在、下载完成或生成抽帧记成已经观看。作者代码用于核对需要澄清的具体实现；读过一段代码与运行了完整实验分别登记。[完整阅读协议](../research/full_paper_library/READING_PROTOCOL.md)

读每张图时，先读它在全文中的职责，再看完整画面和图注，最后对小字或局部细节放大。表格同样需要理解数据集、比较对象、指标方向、聚合方式、设置和关键结果，不能只提取标题。自动OCR、标题列表和缩略总览只作导航。

实际看到的范围必须能够回查。页面或图像的哈希记录的是所见文件；仅生成图片、调用失败或工具结果被截断都不能产生“已看”事件。文本层次与视觉层次各有证据：可提取文字不证明版面清楚，页面像素也不能代替对方法定义的阅读。

完整库里的每篇分析保留不同的研究职责：理论图解释定义和推导，系统图解释资源和时序，认知实验图解释参与者任务，图像结果解释条件与输出，统计图解释观测与比较。只借用与当前研究任务匹配的组织方式，不能把这些对象一律改成网络模块。

## 3. 源版本和原图号一起确定对象

来源身份使用“论文—精确源文件—源内图号—完整范围”的组合。论文ID用于去重，PDF SHA用于锁定版本，源内图号用于定位；跨版本的同一科学对象另有明确映射。图号相同不保证内容相同，图号不同也可能指向同一对象。

| 实际情形 | 本包的处理 | 迁移规则 |
|---|---|---|
| LDM正式CVPR主文Fig.9与早期arXiv同号图不同 | 正式Fig.9的完整超分辨率比较映射到主分析F10；由精确源SHA和面板内容确认 | 不按裸图号去重、找图或选择分析 |
| XMem附图保留S5编号 | 锁定arXiv版本第22页对应canonical S5 | 不为统一命名而猜测S5应改叫SF5或F5 |
| 论文、补充材料、后续网页存在设置更新 | 每份来源单独记录；当前图读取所选版本的设置和数值 | 不把网站更新值回填到旧论文图中 |
| 不同版本新增/减少面板 | 保留版本差异及实际完整范围 | 新面板需要阅读；同一论文仍计一篇 |

具体映射见[LDM源图身份表](../research/full_paper_library/papers/P037/source_figure_identity_map.json)、[LDM全文分析](../research/full_paper_library/papers/P037/analysis.md)、[XMem全文分析](../research/full_paper_library/papers/P039/analysis.md)。SayCan的锁定论文与后续项目结果也分别处理，不能仅靠同名项目识别实验版本。[SayCan全文分析](../research/full_paper_library/papers/P048/analysis.md)

来源版本还会影响方法细节。使用LoRA的某个锁定版本时，图中的缩放表达应由该版本的方法定义决定，不能用记忆中的后续常见写法自动替换。[LoRA全文分析](../research/full_paper_library/papers/P059/analysis.md)

## 4. 完整图保留的不是只有图片数量

完整范围同时包含科学面板、变量、条件、方法身份、轴和图例、输入提示、关键公式及其对应关系。把六张图片放齐，却删掉行列条件或切掉轴标签，仍不算完整。保存原图参考时，先在完整PDF页上确认图边界，再做独立参考图；参考图的裁剪框应覆盖整幅图面，主图注可作为单独文本保存。

LIVE的完整Fig.1包含两个输入以及各自五个路径预算结果。第一排预算是8/16/32/64/128，第二排是32/64/128/256/512。原图参考若只截到图像底边，会丢掉第二排数字、方向箭头和分组标题。开发预检据原PDF补齐这些内容；科学输出资产本身保持原像素。[LIVE全文分析](../research/full_paper_library/papers/P102/analysis.md)、[案例V06](../examples/real_paper_reproductions/qualitative/cases/V06/scientific_brief.md)

多面板、字体变体、局部放大和同一图的不同尺寸都不额外增加完整图案例数。V03把Gooch论文的Fig.3–8完整组织为一个六条件比较，仍只占一个案例；它不是六个通过案例。V17的train细节、V18的depth细节属于已有完整图的ROI，不是新实验，也不增加案例数。[案例计数契约](../examples/real_paper_reproductions/CASE_CONTRACT.md)

同一论文的不同完整图可以承担不同任务。NeuralSVG的调色板、宽高比和笔画数分别是Fig.11、12、13，各自保留完整科学对象；其中调色板图的20格是一个案例，宽高比图的6个输出是一个案例，笔画图的8个输出也是一个案例。[NeuralSVG全文分析](../research/full_paper_library/papers/P111/analysis.md)

## 5. 输入提示、条件和核心公式保留原义

实验输入文字是科学条件。做短标签时先区分普通解释词与实际条件字串。`next to`、`holding`、颜色、数量、空间位置、动作对象、工具和语言本身都可能改变输入；不能因为栏宽有限就将它们压成“+”或几个主题名。

| 来源中的信息 | 图面/图文应怎样保留 | 已落地的案例 |
|---|---|---|
| VectorFusion的8个原提示，包括“next to a red car”“in the shape of an avocado”“holding a long sword”和日文“自転車 (bicycle)” | 保留原字符串，调整换行与顶栏高度，外语字形由明确字体资源承载 | [V09](../examples/real_paper_reproductions/qualitative/cases/V09/scientific_brief.md) |
| CLIPDraw的六个猫提示，包含Unreal Engine、Japanese woodblock和one cat | 每个输出下保留完整输入，不用泛化风格名替换 | [V15](../examples/real_paper_reproductions/qualitative/cases/V15/scientific_brief.md) |
| ControlNet两个同提示样本、默认提示及自定义长提示 | 共享组标签表达同一条件的多样本；完整自定义提示在图中，默认串在图注中定义 | [V19](../examples/real_paper_reproductions/qualitative/cases/V19/scientific_brief.md) |
| Gooch六种照明的参数和“approximately constant luminance” | 图面保留准确条件名；参数组合在对应图注中解码 | [V03](../examples/real_paper_reproductions/qualitative/cases/V03/scientific_brief.md) |


图、图注、正文协同不等于可以任意把原图中的核心机制移出画面。例如用“Reconstruct u”替代原图的平方误差，会删去图上已定义的学习目标；正文仍有公式也不能自动抵消这个完整性缺口。较长的推导、实现超参数和已有短标签的完整解释可以交给正文，原图独有的操作、关键等式和对比条件仍须容易定位。

作者的结论措辞同样保持对应。CLIPDraw原作者明确说明增加笔画数使其示例更细致、更有真实感；复现图文应直接表达该主张及其条件。不要擅自插入“不能说明每次增加都会更好”等另一个研究评估问题。[CLIPDraw全文分析](../research/full_paper_library/papers/P117/analysis.md)

## 6. 机制图按真实关系布线

框和箭头的语义先于造型。每条线确定来源对象、目标对象、端口、传递的量和方向，再决定路由。实线、虚线、颜色和端口可区分数据流、更新、梯度、控制和时间，但同一种画法在同图中保持同一职责。

**残差连接必须从正确的输入分支。** Transformer的post-norm结构与ViT的pre-norm结构不同。多个跳连如果共用一条连续侧边线，会看起来把几个不同阶段的信号短接。给每个残差支路明确分叉点与独立回路，既保留源结构，也让回路不会被主干误读为公共总线。[Transformer分析](../research/full_paper_library/papers/P118/analysis.md)、[ViT分析](../research/full_paper_library/papers/P119/analysis.md)、[M01](../examples/real_paper_reproductions/methods/M01_transformer/scientific_brief.md)、[M02](../examples/real_paper_reproductions/methods/M02_vit/scientific_brief.md)

**更新和前向计算分开表达。** BYOL、MoCo、DINO的教师/动量分支与在线路径各有职责；预测器、队列和温度也不能互换。DINO要看清楚的是缩放logits再softmax，以及教师分布的停梯度；写成含糊的“Softmax / temperature”会引入不同的数学读法。MoCo的队列还涉及当前正例、入队和出队顺序。[BYOL分析](../research/full_paper_library/papers/P122/analysis.md)、[MoCo分析](../research/full_paper_library/papers/P030/analysis.md)、[DINO分析](../research/full_paper_library/papers/P026/analysis.md)

**模块形状不能掩盖维度关系。** U-Net的完整架构含空间缩减、通道数、crop-and-copy、上采样和输出尺寸；文字移位可以解决遮挡，不能顺手改成另一个padding或尺寸方案。PagedAttention需要保留逻辑块到物理块的真实映射和块内填充；Speculative Decoding需要保留每个提议/验证阶段的对应关系。[U-Net分析](../research/full_paper_library/papers/P124/analysis.md)、[PagedAttention分析](../research/full_paper_library/papers/P058/analysis.md)、[Speculative Decoding分析](../research/full_paper_library/papers/P062/analysis.md)

**资源编号不能替代空间语义。** PDF中的图像对象编号是内部资源标识。PerAct的五个输入patch按xref顺序排会与原图空间顺序不同；应结合源图的实际位置确认，再与五个输出patch及各自编码流程对应。Octo则应把位置编码施加于完整token组，不能让一条箭头只落到中间某个token而暗示不同操作。[PerAct分析](../research/full_paper_library/papers/P054/analysis.md)、[Octo分析](../research/full_paper_library/papers/P055/analysis.md)

## 7. 定性结果保留科学像素与对照结构

已有科学输出优先从作者的精确来源中提取。原生图像、alpha、裁剪位置、PDF矢量区域的渲染比例及字节/像素哈希各自记录。图片的内容、颜色、形状、细节和结果顺序保持源对应；解释文字、组间空白、面板框及ROI框可独立排版。生成式重绘不用于替代论文的实验结果。

定性比较先确定各行各列的科学职责，再选择排列。V08把CLIPascene的五个场景对与完整3×3抽象控制矩阵同时保留；所选房屋示例对应中央单元，不能因为重新排版就连到另一个设置。V12保留1:1与4:1的原生几何比例，因为宽高比本身正是实验变量。V18的RGB、depth和相同区域的细节共同解释畸变损失；深度色彩沿用作者可视化，不自行添加没有来源的标尺或误差值。[CLIPascene分析](../research/full_paper_library/papers/P105/analysis.md)、[NeuralSVG分析](../research/full_paper_library/papers/P111/analysis.md)、[Mip-NeRF 360分析](../research/full_paper_library/papers/P033/analysis.md)

原图中若存在位置、版本或条件上的疑点，先保留原字节和对应位置，核对作者的一手文字/代码。已能确证的客观排版错误可按作者意图修正并留内部记录；不能在没有依据时猜测重排，也不能把内部记录自动变成对作者结论的批评句。

## 8. 手绘与语义场景让科学对象真正行动

手绘风格应由对象、操作和空间关系承担解释。给一个普通框图贴机器人图标不会增加机制信息。GraphSAGE的同一节点可以跨采样、聚合和预测阶段持续出现；GAT的邻居、特征和注意力权重可以构成局部到聚合的对应。对象身份与操作稳定以后，再决定是否使用手绘轮廓或具象资产。[GraphSAGE分析](../research/full_paper_library/papers/P042/analysis.md)、[GAT分析](../research/full_paper_library/papers/P041/analysis.md)

M26 的sketcher、viewer和思想泡则承担实验角色：目标标记只给sketcher，双方对象身份相同但位置不同，close/far改变干扰对象，32对象识别是独立任务。重画人物可以改善解释，实验线条和刺激对象须保留源对应。[视觉沟通实验分析](../research/full_paper_library/papers/P082/analysis.md)

## 9. 字体与实际论文页面共同决定可读性

本章的科学规则不收缩任何既有字体路线。普通文字、数学、代码、原作者的语言输入各自有明确角色；`paper-serif`、`coordinated-sans`、`computer-modern`、`latin-modern`和`manuscript`继续保留。图中文字与论文的配置在生成阶段共享，既有PDF不会在插入后自动换字体。[字体决策](23_font_decisions_from_literature.md)、[字体与空间](19_typography_and_space.md)、[TeX协作](16_tex_collaboration.md)

字宽变化会改变换行、端口附近的空白和公式边界。因此换字体后须重建实际独立图与论文页；不能只拿一个改过字体名称的预览代替。外语输入要保留原字符串及可追踪字体资源，不用英语主题名或图片转绘代替内容。科学输出内部原有的图像文字与我们新排的说明文字分别登记，避免宣称所有栅格里的原文都能随主文字体切换。

字体资源名、可提取文本、实际嵌入、可编辑源和读者能否在最终尺寸读清，是不同检查。历史62篇/113图的字体测量仍按其原样本范围使用；不能因为全文库扩大，就把历史测量统计写成覆盖当前所有论文的新统计。

## 10. 从研究记录走到可交付图件

工作先形成作者主张与完整范围，再形成三种有实质差别的构图候选。选定方案后，图形、原生文字、源数据/资产、图注和正文共同迭代。每个已解决的问题记录改动位置、原因和实际修后画面；程序核验与人工观察各自保留证据。

开发预检先依次核对完整源页、完整原图、实际候选、实际论文页。若只看过其中一部分，明确写出范围，不把尚未看过的页面或字体变体补成完成。文件哈希让观察跟随正确版本：修改了内容或生成链，旧输出的判断就不能直接赋给新输出。

最终验收在统一冻结之后进行。全量案例从冻结输入重新构建，三轮独立审读对同一批最终输出及其哈希依次执行。开发阶段的修复复看、同一上下文复述、历史自审和编译成功均不充当这三轮；只在真实完成后登记通过。各平台的抽样与全量结果分别报告。[工作流](01_workflow.md)、[质量验收](09_quality_acceptance.md)、[完整案例契约](../examples/real_paper_reproductions/CASE_CONTRACT.md)

完成一次迁移后，回到逐篇分析补充可复用的具体知识：适用研究任务、被保留的科学不变量、产生改进的排版决定和实际核验位置。这样，下一张图可以从经过核对的关系出发，而不是重复套用上一张图的外观。
