# 23 · 依据真实论文选择字体，并与 TeX 共用配置

## 本包的直接使用入口

已有论文先以稿件的文字、数学和代码配置为权威。保持现有 `paper-serif`、`coordinated-sans`、Computer Modern、Latin Modern 四条可选路线；稿件继承是共享配置策略。在新增命令行中对应 `--font-profile manuscript --paper-fonts <文件>`，策略名 `manuscript-inherit` 不是另一个CLI选项。`mono-code` 是文字角色，也不是独立全图CLI开关。 新增`manuscript`入口缺省用`\normalfont`承接稿件的`\familydefault`；自定义字体前导中显式提供的`\FigureFontFamily`优先，数学配置独立保留。既有TikZ、PGF、SVG+TeX入口完整保留。

- [真实 BYOL 同图五配置与完整论文页](../examples/real_paper_reproductions/font_proofs/README.md)：同一科学结构、连线、标签、颜色和物理画布，分别构建 `paper-serif`、`coordinated-sans`、`computer-modern`、`latin-modern`、`manuscript`。独立图与正文页面均保留，字体变体仍只属于案例 M05。
- [五配置实际页面合订](../examples/real_paper_reproductions/font_proofs/BYOL_FIVE_FONT_PAGES.pdf)：每一配置占独立页面，没有为排成总览而缩小。
- [既有字体与空间规则](19_typography_and_space.md)：共享配置、光学间距、透明资产、端口、内外边界与原生尺寸验收。

旧版虚构程序流程的四配置样张作为工程历史保留。当前主要字体入口使用真实 BYOL 研究内容；它通过同一段图注和正文观察字宽、换行、数学与页面灰度。`manuscript` 使用明确传入的 font-only TeX 前导，普通字体可由 `\FigureFontFamily` 指定，数学来自同一前导。图中手绘或线稿的造型不要求换成手写字体。

这里比较完整配置：CM 与 LM 的数学及等宽资源可能不同；sans 配置改变普通图内标签，保留衬线正文与数学体系。每份输出记录实际嵌入资源。选定稿件后，以该稿件的配置重新测量并构建图；已经排好字的 PDF 在插入时不会自动继承正文字体。

## 1. 决策结论与证据范围

**保留全部既有字体切换、模式、别名与使用入口。字体按文字职责、目标稿件/venue要求和最终物理尺寸下的可读性选择，不按论文知名度、引用量或本次样本中的出现次数选择。** `paper-serif`、`coordinated-sans`、Computer Modern（CM）、Latin Modern（LM）、`manuscript-inherit`及等宽代码均有明确用途；它们不是互相替代的升级顺序。

本指南综合三组已经完成的逐图视觉检查和实际PDF字体记录。A组20篇/38幅图，B组核心20篇/39幅图与两篇图学习补充/2幅图，C组20篇/34幅图，共**62篇新增论文、113幅目标图**。CLIP等旧版本复访不在该分母内。输入文件、SHA256及精确计数保存在[研究扩展入口](../research/v1_4_expansion/README.md)链接的字体综合证据中。这是有目的选择的研究样本，不是对全部CS/AI论文的随机调查。

| 证据层级 | 本指南如何使用 | 不能据此声称什么 |
|---|---|---|
| 实测事实 | 指定PDF版本、页码、图区bbox中的字体资源名、有效bp字号、样式标志与图层状态 | 作者原始软件、源文件字号命令或全部出版版本都如此 |
| 视觉事实 | 已核看图中具体标签角色、层级、对象连续性与公式形态 | 仅凭外观确定字体文件或原始编辑性 |
| 设计推论 | 根据任务解释某种角色分工为何有帮助 | 某会议强制要求该字体、该字族普遍优于其他字族 |
| 实施建议 | 新图中采用的配置、尺寸、检验方法与对照实验 | 把建议写成论文作者结论或已完成的用户测试 |

结构化记录中，113幅目标图有18幅的`font_summary`数组为空：A组6/38，B组7/41，C组5/34。这个数只表示“该图没有可报告的字体摘要”，并不表示没有可见文字，也不包括全部匿名Type3/匿名TrueType家族。其他图还可能只提取出局部标签。不能把这些缺失项剔除后，声称某字族在62篇里占据多数。

完整逐篇依据见[62篇研究索引](../research/v1_4_expansion/README.md)中的A、B、C组记录和字体报告，B组补充见对应的extras记录。以下均以论文ID标识证据；精确PDF版本和SHA256以这些记录为准，C组锁定的arXiv v1字体不代表最终camera-ready的模板要求。

## 2. 能直接改变字体选择的实测例子

下表选取的是不同决策情形，不是字体排行榜。所有字号均为实际PDF bp；“常见”只指表中具体图的主要标签，范围内的上下标、标题和特殊符号另作说明。

| 实测证据 | 图内与正文的区别 | 可以支持的选择 |
|---|---|---|
| [A05 Graph of Thoughts](https://arxiv.org/abs/2308.09687v4)，Fig.1/2 | 图内LiberationSerif，普通标签约5.24–7.42 bp；正文Nimbus Roman约9.96 bp | 衬线图标签是有效路线；“同为衬线”不等于同字体 |
| [A16 WebArena](https://arxiv.org/abs/2307.13854v4)，Fig.1 | Palatino常规/斜体/粗体约7.188 bp，正文Nimbus Roman约10 bp | 任务句可以用衬线；强调、引用和变量需分角色 |
| [C04 Decision Transformer](https://arxiv.org/abs/2106.01345v1)，Fig.1 | Lora-Bold 10.874–24.467 bp，正文Nimbus Roman约10 bp | 概念首图可以有大字号衬线层级，不能把整图机械归为“8pt标签” |
| [B01 ALIGN](https://proceedings.mlr.press/v139/jia21b.html)，Fig.1 | Arial/Arial-Bold 5.6–8.0 bp，正文Nimbus Roman约10 bp | 正文衬线与图内无衬线可以协调，而非必须完全同族 |
| [B11 Instant-NGP](https://nvlabs.github.io/instant-ngp/)，Fig.1/3；[B12 3DGS](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)，Fig.1/2/4 | 正文LinLibertineT约9.06 bp；图中LinBiolinum标签、Libertine相关文字/数学约7–9 bp | 选择与稿件气质协调的sans，同时保留数学字族 |
| [B09 SimCLR](https://proceedings.mlr.press/v119/chen20j.html)，Fig.2；[X02 GAT](https://arxiv.org/abs/1710.10903v3)，Fig.1 | Nimbus Roman与CM数学；GAT主数学约9.963 bp、下标约6.974 bp | 数学密集机制图适合保留CM及严谨的上下标/矩阵层级 |
| [B07 DINOv2](https://arxiv.org/abs/2304.07193v2)，正文与Fig.3 | 正文LMRoman10约9.963 bp，图内STIXTwoText 8 bp | LM是实际存在的稿件上下文；正文用LM不意味着该图也用LM |
| [A12 ReWOO](https://arxiv.org/abs/2305.18323)，Fig.1/2 | 例子Consolas/CourierNew，架构Calibri-Bold | 代码/证据标识和结构标签可以有不同排版职责 |
| [C07 Code as Policies](https://arxiv.org/abs/2209.07753v1)，Fig.1 | 代码Inconsolata-Medium/Bold约5.899 bp，普通标签HelveticaNeue | 真正的代码保留等宽、缩进和标点；无需全图等宽 |
| [B03 Flamingo](https://proceedings.neurips.cc/paper_files/paper/2022/hash/960a172bc7fbf0177ccccbb411a7d800-Abstract-Conference.html)，Fig.1/3 | 对话样例Nimbus Roman；架构RobotoMono约6.667–7.333 bp | 同一论文可以按图的角色选择字体；mono也可用作有意识的风格配置 |
| [C17 LoRA](https://arxiv.org/abs/2106.09685v1)，Fig.1 | 普通字Calibri约8.91 bp，数学CambriaMath约5.049–8.922 bp | 普通标签与数学必须独立配置，不能把数学统一成普通UI字 |
| [C13 Octo](https://arxiv.org/abs/2405.12213v1)，Fig.2 | HelveticaNeue与STIX/CM符号共存 | 字族协调靠角色、字面与字重；不要求删除数学字体 |
| [C11 PaLM-E](https://arxiv.org/abs/2303.03378v1)，Fig.1 | PDF名字GoogleSans18pt，实际字号5.748–7.390 bp | 字体名字里的数字不是页面字号；必须测最终span |
| [A18 SWE-agent](https://arxiv.org/abs/2405.15793v3)，Fig.3；[C08 VIMA](https://arxiv.org/abs/2210.03094v1)，Fig.1/3 | Type3可提取文字/尺寸，真实家族未知；SWE-agent部分子图说明另有Nimbus | 不能从已知子图说明推断匿名代码主体的字体 |
| [B13 Mip-NeRF360](https://openaccess.thecvf.com/content/CVPR2022/html/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.html)，Fig.2；[X03 GraphSAGE](https://proceedings.neurips.cc/paper_files/paper/2017/hash/5dd9db5e033da9c6fb5ba83c7a7ebea9-Abstract.html)，Fig.1 | 前者可见文字为矢量轮廓，后者文字烘焙在整张栅格图中 | “矢量图”“高分辨率图”都不能自动证明字体可识别或文字可编辑 |

### 2.1 全文阅读后补充的字体与版面判断

下列判断来自完整主文、附录、逐图逐表阅读和 PDF 字体资源检查。字号报告仍区分普通标签、数学和下标。

| 论文与内部证据 | 观察 | 对当前流程的约束 |
|---|---|---|
| [BERT，P126](../research/full_paper_library/papers/P126/analysis.md) | 正文 Nimbus Roman 约 10.91 bp，图注约 9.96 bp；方法图存在 Arial，嵌入相加示意也出现 Verdana；部分图内小字明显低于新图的目标阅读尺寸 | 接受正文衬线与图内 sans 的职责分工；保留嵌入相加、预训练/微调等真实结构，不照搬原图极小字号 |
| [ResNet，P127](../research/full_paper_library/papers/P127/analysis.md) | 正文 Nimbus Roman 约 9.96 bp，图注约 8.97 bp；图中文字含 Times/Helvetica 及身份未知资源；多网络对齐的空白与下采样层级有关 | 不把未知字体猜成 Arial；先保留分辨率层级的纵向对应，再局部优化间隙，不能整图压紧到破坏跨网络比较 |
| [Swin，P128](../research/full_paper_library/papers/P128/analysis.md) | 主体说明、局部块结构与窗口区域字母分工明确；某些小灰字在最终尺寸较弱 | 复现时把标签提到清楚可读的字级/对比度，同时保留窗口、patch 与区域身份；不把全部层级改成相同粗字 |

这些观察用于解释可执行的选择，不以某个字体出现次数替代视觉验收。更多论文的可用证据以研究库逐篇实际完成的记录为准；摘要索引、候选 PDF 或单图查看不标记为全文精读。

## 3. 六种保留路线的具体选择标准

### 3.1 先决定字体承担什么，再选配置

一张图至少区分普通标签、面板/阶段标题、数学、代码四种职责；有自然语言提示或对话时再保留相应角色。角色不要求新增公开API，也不要求每个角色都用不同字族。它要求同类文字的规则明确，切换字体时不破坏变量、代码、状态编号和对象身份。

| 保留路线 | 适合的条件与优先选择 | 数学/代码如何处理 | 不能简化成什么 |
|---|---|---|---|
| `paper-serif` | 图中解释句、论证或符号较多；希望与正文阅读节奏相近；目标模板采用相应衬线体系。先取稿件已允许的衬线候选，再看最终字号和字重 | 数学沿用或匹配稿件数学体系；真实代码仍可等宽 | 不能把所有serif都登记为Times，也不要求图与正文的字号完全一致 |
| `coordinated-sans` | 模块/动作短标签多，照片或对象标注多；需要与衬线正文形成清楚但温和的层级。选择字面、粗细和数字形态合适的sans | 普通词用sans；数学保留专用字形，必要时选经验证的sans math体系；代码独立 | 不是“所有论文图都用Arial”；也不是把希腊字母和上下标改成普通文本 |
| Computer Modern（CM） | 稿件本身使用CM；数学机制/理论图需要熟悉的CM符号；需要复现既有CM配置与版面 | 沿用匹配的数学配置；向量、矩阵、算子及上下标按TeX语义表达 | 不是“开了TeX就一定是CM”，也不把CMU、LM与传统CM自动合并 |
| Latin Modern（LM） | 希望保持CM风格，同时使用LM提供的扩展字符和Type1/OpenType路线；稿件已经是LM时优先保持一致 | 明确文本LM与实际数学包/字体；使用Unicode数学时记录对应数学字体 | 不是CM的无条件替代别名，不能假设两者所有字宽、字重与输出资源完全一致 |
| `manuscript-inherit` | 已有目标论文类、引擎、preamble与数学宏；交付要直接进入这份稿件 | 图与稿件共享一份文字/数学/代码角色配置，测量和终稿编译使用同一字体链 | 它是继承策略，不是第七种字族；把现成PDF插入稿件不会重排其内部文字 |
| `mono-code` | 可执行代码、API、标识符、路径、日志、需要保留列对齐的token或语法序列 | 保留真实等宽、缩进、引号、括号、下划线与大小写；周围普通说明可用serif/sans | 不把自然语言全部当代码；也不为了等宽外观在数学变量之间插空格 |

LM基于CM并提供扩展字符及不同字体格式，这是字体项目本身的说明；本指南对它的使用条件是实施建议，不是62篇的“多数票”。参见[Latin Modern项目在CTAN的作者README](https://ctan.org/texarchive/fonts/lm)。CM与LM保留独立的可选入口；若历史模式有兼容别名，保留别名并记录实际解析结果。

**实际决策顺序：**先取目标venue当年的官方模板与用户稿件配置；再按标签/数学/代码职责选保留模式；确定最终单栏或跨栏宽度；最后用同一张图比较字面、字重与拥挤程度。若未指定稿件，选择一个明确的候选配置并记录假设，而不是凭名气把某篇论文的字族升格为默认规范。本文没有从任何论文反推会议政策。

## 4. 光学尺寸、字面与字重：需要分开的三个量

**实测事实：**B08 iBOT的`CMR12`在Fig.1中实际约6.778 bp；C11 PaLM-E名字中的`18pt`也不是实际页面字号。字体资源名、设计尺寸和被缩放后的物理字号属于不同信息。来源证据支持“必须测最终输出”，不支持从名字还原作者的源设置。

**排版事实：**具备光学尺寸设计的字体可为小字调整笔画与细节，不能用“先排很大，再整体缩小”视为等价替代。fontspec的`OpticalSize`/`SizeFeatures`处理受支持字体的光学尺寸，`Scale=MatchLowercase`等处理字面匹配；两者职责不同。应分别记录最终物理尺寸、所用字体/光学实例以及任何额外Scale。参见[fontspec手册§6.2与§6.6](https://ctan.mirror.norbert-ruehl.de/macros/unicodetex/latex/fontspec/fontspec.pdf)。

**新图建议：**

- 先用同一最终bp字号比较，再观察x-height、字腔开口、数字、标点和笔画。相同“8”不保证看起来同样大，也不保证相同字宽。
- 常规标签以能清楚阅读的真实regular/medium字重为起点；阶段标题可用同族粗体。小字号若显得太细，先比较真实可用的medium/semibold与适当增大字号，不能默认以描边伪粗解决。
- 数学粗体应有科学含义，例如矩阵/向量，与仅为了强调标题的粗体分开。下标虽然小，也必须能辨认索引和层号；上标、强调符号、大省略号不混入主标签字号统计。
- 若长句过密，先缩短句子、换行、加宽区域或拆分细节；需要窄体时选真实窄体字形。B15 InstructPix2Pix使用OpenSansCondensed/SemiCondensed提供一个实际例子；非等比压扁会扭曲文字，[graphics guide §4.3](https://mirrors.ctan.org/macros/latex/required/graphics/grfguide.pdf)明确区分横纵缩放。
- 字体混用后检查同一行的基线、数字高度、括号、标点和视觉灰度。协调不是把普通标签、数学和代码统一成同一个文件名。fontspec可按字面比例调整，但该调整后仍需重新布局。

这些建议不规定“衬线一定更严肃”“无衬线一定更清楚”或“粗体一定更可读”。验收对象是指定论文尺寸中的实际字形与信息结构。

## 5. TeX文字、数学和图像层各负责什么

### 5.1 文本选择与数学选择分别配置

LaTeX的文字选择包含family、series、shape、size等维度，数学有自己的字体与尺寸规则；参见[LaTeX Project字体选择指南§2–3](https://latex-project.org/help/documentation/fntguide.pdf)。普通操作词、完整句子、单位与数学变量不能因为都出现在图内就全部进入数学模式。反之，变量下标、矩阵粗体、负号、分式或算子不应靠普通字符串和人工移位模拟。

pdfLaTeX分支保留与稿件兼容的传统字体/数学配置。XeLaTeX或LuaLaTeX可以用fontspec设置main/sans/mono；需要Unicode数学时使用实际支持的OpenType数学字体与unicode-math配置。设置普通文本族并不能证明全部数学已匹配。相关能力见[fontspec项目](https://ctan.org/pkg/fontspec)及[unicode-math项目](https://ctan.org/pkg/unicode-math)。本指南不要求为了字体切换改变用户已有编译引擎。

独立插图PDF内已有的字形不会因主文档后来换字体而重新排版。真正的`manuscript-inherit`需要在图生成阶段共享配置，或把标签作为TeX/PGF命令在稿件中排版。Matplotlib PGF支持指定`pgf.texsystem`与`pgf.preamble`；若preamble拥有字体配置权，明确使用`pgf.rcfonts=False`避免另一处配置覆盖。测量与终稿必须使用同一配置来源。参见[Matplotlib PGF官方文档](https://matplotlib.org/stable/users/explain/text/pgf.html)。

### 5.2 严格TeX路线保留语义图的自由度

严格文字路线可以让标签、公式、图例和面板字母由TeX排版，同时使用照片、掩码、热图、柔边高斯或原创场景资产作为独立底层。B12 3DGS表明柔边图像和可提取标签能够并存；B20 DragGAN则需要照片中的同一对象连续变化。把这些科学对象强行改成纯几何框，并不会使文字更严谨。

对于语义分镜，先保持对象身份和状态变化，再决定文字风格。X03 GraphSAGE支持固定中心节点跨采样、聚合、预测三个阶段；X02 GAT支持中心节点从输入特征到多头加权输出。新图可以采用任何保留字体模式，但算法角色、节点身份与权重语义保持不变。不要让换字体触发重新生成对象图像或改变箭头所指。

## 6. 1:1放置、嵌入缩放与单位

### 6.1 先在目标物理宽度构图

“1:1”指图的最终物理宽度与设计时声明的宽度一致。它不是“PNG在屏幕上看起来差不多大”，也不等于阅读器显示100%时未经校准的屏幕长度。记录目标栏宽、源输出页面/裁剪框、最终插入宽度以及实际缩放因子；优先令缩放因子接近1，使源文字尺寸可直接核验。

若最终稿件以统一比例缩放已包含文字的图形，使用同一物理单位时：

$$k = W_{\mathrm{placed}}/W_{\mathrm{included}},\qquad s_{\mathrm{final}} = k\,s_{\mathrm{export}}.$$

这里的$W_{\mathrm{included}}$必须是`includegraphics`实际采用的页面/裁剪框宽度，包含它实际保留的白边。研究表中的“可见墨迹宽度”或手工裁剪bbox是分析范围，不能直接替换该分母。使用`trim`、`viewport`或外层`resizebox`后要按实际变换链计算。图形与TeX标签分层时，两层也可能有不同缩放，需要分别核验。

例如170 mm的完整源图含8 bp主标签，等比例放入85 mm宽度后主标签就是4 bp。若直接在85 mm目标宽度上以8 bp排版，则应重新安排图中的信息，而不是期望同一密度自动保持可读。该算式是几何事实；8 bp仅为算例，不是研究得到的最低标准。[graphics guide§4.3–4.4](https://mirrors.ctan.org/macros/latex/required/graphics/grfguide.pdf)

### 6.2 bp与TeX pt显式转换

PDF bp是1/72英寸；TeX pt是1/72.27英寸。两者转换为：

$$s_{\mathrm{bp}}=s_{\mathrm{TeX\,pt}}\frac{72}{72.27},\qquad s_{\mathrm{TeX\,pt}}=s_{\mathrm{bp}}\frac{72.27}{72}.$$

| 声明或测量 | 对应值 | 正确理解 |
|---|---:|---|
| 10 TeX pt，未额外缩放 | 9.96264 bp | 正常单位差异，不等于意外缩小 |
| 8 TeX pt，未额外缩放 | 7.97011 bp | 与论文中的约7.970 bp可相容，但不能只凭结果逆推出源命令 |
| 最终8 bp | 8.03 TeX pt | 比较或设置时写清单位 |
| 8 bp字随图缩小一半 | 4 bp | 与字体是不是CM/LM无关 |

单位定义见[TUG/CTAN维护的LaTeX2e参考手册§14.1](https://tug.ctan.org/info/latex2e-help-texinfo/latex2e.html#Units-of-length)；该手册自称unofficial reference manual。实际PDF span的`size`、span框高和可见字面高也不是同一个量，见[PyMuPDF TextPage官方文档](https://pymupdf.readthedocs.io/en/latest/textpage.html)。

本研究中B19 XMem Fig.1约4.328 bp、B17 LDM Fig.1指标约4.891 bp、A10规划树部分标签约4.09–4.41 bp是来源现象，不能转化成新图允许继续缩小字号的标准。若目标venue没有明确尺寸规则，先选择一个可读的主标签设置，在最终稿件宽度验证；失败时减少信息或改布局。

## 7. 只有成品PDF时，字体审计如何防止过度推断

| PDF中实际状态 | 可以记录的事实 | 必须保持未知的内容 | 对应证据 |
|---|---|---|---|
| 图内有可识别字体的文字span | 资源名、有效size、位置、样式标志、文本映射质量 | 原作者源文件、具体绘图软件和源中名义字号 | B05 InstructBLIP、C17 LoRA |
| 有Type3/匿名字体文字，家族缺失 | 提取成功时的字串、位置与尺寸；匿名资源名 | 真实字体家族；不能将匿名名当用户可选字体 | A02 Fig.2、A18、B18 SAM2 Fig.2/3、C08 VIMA、C16 PagedAttention |
| 主要文字为矢量轮廓 | 可见字形和路径；没有可还原文字的范围 | 原家族与精确字体size；路径高度不是font-size | B13 Fig.2、C09 RT-1 Fig.3 |
| 整图或局部栅格含文字 | 像素尺寸、嵌入范围、目标尺寸下的视觉层级 | 字族、PDF文本size、源中的粗斜体声明 | A01、A20、C02、C18、X03 |
| 文字可提取但映射错误/隐藏 | 相关span/资源与异常；经视觉核对的实际内容 | 不能把乱码直接当公式，不能把隐藏span当可读文字 | B04 LLaVA与B14 DreamFusion的0 bp隐藏串、B08部分数学编码 |

几个审计约束应贯穿全部模式：

1. 先看完整图、分开图内标签与主图注/正文，再取bbox内证据。页面字体资源清单不证明每个资源都在目标图中使用。
2. 普通提取为空时检查图像、路径及适用的底层trace；C08与B18 SAM2 Fig.2/3说明“普通span为空”不能直接判为栅格；后两图分别恢复6/10条匿名Type3标签及约7.881、6.553/7.489 bp尺寸。无法识别时保留unknown。
3. 字体名、bold/italic flags和目视字重分别保留。PyMuPDF明确提示字体标志可能不完整或不正确；不要仅凭bold bit为false就判为regular。[TextPage flags说明](https://pymupdf.readthedocs.io/en/latest/textpage.html)
4. 只报告可见文字的字号；去掉0 bp、完全隐藏或不可见编码。标题、正文式说明、主标签、数学下标和省略号分别统计。
5. 图内可提取文字不保证原始图源可编辑；文字转轮廓也不等于仍有可搜索、可重排的标签。SVG/PDF/TeX源的编辑性另行报告。

在制作新图时，unknown不是自动替换字体的理由。先按任务选一个明确的现有配置，并说明这是重绘选择；如确需fallback，记录实际加载的字体及受影响角色。不能静默把用户选定的CM改成LM，或把缺失的Arial改成另一个sans后仍报告为Arial。

## 8. 同一真实原图的五配置受控比较

### 8.1 比什么

对同一个已经确定科学内容的真实案例，保留下面四种预设，再加入 `manuscript` 对目标稿件实际配置的检查：

| 配置 | 普通标签 | 数学 | 用途 |
|---|---|---|---|
| CM | 当前保留的CM文字配置 | 与之匹配的实际数学配置 | 检查经典数学排版与目标稿件协调 |
| LM | 当前保留的LM文字配置 | 明确记录的LM/稿件数学配置 | 检查CM风格下字面、字符覆盖和实现差异 |
| paper-serif | 从当前保留候选中选定的论文衬线 | 对应或稿件数学配置 | 检查正文式阅读与变量密集图的协调 |
| coordinated-sans | 与当前稿件协调的保留sans | 与paper-serif试样相同的数学配置，除非明确比较sans math | 隔离普通标签风格变化，检查短标签识别与视觉灰度 |

`manuscript` 是第五个可执行入口，落实 `manuscript-inherit` 的配置继承策略。若稿件已经是CM或LM，相关配置可能等价，应如实标注；可以另加当前已有serif候选进行比较，但不能为了凑四种而改写用户原模式。真正代码保留同一明确的mono角色；若本图无代码，不为展示字体强加无关代码块。

### 8.2 控制什么

第一轮固定科学对象、数据、连接、箭头、颜色、面板顺序、画布物理宽度、锚点、角色字号和文字内容。字体改变造成的字宽、换行或溢出正是要观察的结果，不能为某一配置偷偷缩小字号或删词。使用统一主标签bp值，例如8 bp，只是对照实验的工程设置，不能称为62篇推导的推荐下限。数学上下标仍由所选数学系统按同一规则生成。

先输出五份独立 PDF 和五份等比例检查图，再做带真实正文样本的目标单栏/跨栏嵌入页。并排总览适合比较风格，但若为了把五份塞进一页而每份缩小，不能用这张总览判断最终可读性。每个配置都要保留一份目标尺寸的单独视图。

必要时第二轮按相近x-height进行光学协调，明确记录Scale与重新排版结果。第二轮不再宣称“只有family发生变化”；它是实际生产候选的优化比较。这样可以区分字族本身的差别与仅因名义字号相同而产生的视觉大小差别。

### 8.3 用什么标准判断

| 判断项 | 在最终尺寸要看什么 | 可记录结果 |
|---|---|---|
| 科学不变量 | 节点/对象身份、数值、变量、箭头端点、状态次序完全对应 | 内容与结构一致性通过/失败 |
| 主标签识别 | 不放大也能读出操作词、长标签、面板标题；视线容易找到下一步 | 需放大的标签位置、主标签最终bp |
| 字形区分 | `0/O`、`1/l/I`、负号/连字符、小数点、引号、括号、希腊字母 | 具体容易混淆的字符，避免只写“漂亮” |
| 数学结构 | 变量斜体、矩阵/向量粗体、直立算子、上下标、层号清楚 | 缺字、层级混淆、符号基线问题 |
| 代码语义 | 若有代码，缩进、引号、下划线、等宽列对齐保持 | 行溢出、断行与标点识别问题 |
| 几何与层级 | 行宽、面板留白、边界距离、箭头遮挡；标题与正文式说明有清楚层级 | 碰撞位置、换行变化、最小间隙 |
| 与正文协调 | 字面大小、笔画灰度、数字和数学风格融入稿件 | 固定正文背景下的相对观察 |
| 可复现输出 | 实际字体资源与所选配置一致，缺字/替代被记录 | 引擎/字体解析记录、PDF span抽查、异常清单 |

选择时先排除科学错误、缺字、替代未记录和严重溢出的配置；在可用方案中依据稿件要求、角色清晰度与用户审美选择。无需制造一个总分掩盖取舍，也不把“用了某顶会常见字体”当通过理由。

## 9. 最小配置与导出记录

对现有实现增加可验证记录，保留现有切换能力。一次输出至少记下：所选模式及实际解析的text/math/mono家族；regular/bold/italic实际字形；TeX引擎和共享preamble标识；源输出边界与最终放置宽度；角色名义尺寸及单位；最终PDF中的有效尺寸；可识别文字、匿名文字、轮廓和栅格标签的状态；缺字、fallback、碰撞与最终大小检查结果。

字体切换后重新测量文字与数学盒，不沿用上一种字体的标签宽度。语义对象、图像数据、连接关系和公式含义保持固定；仅重新安排必要的文字几何。单独的高分辨率PNG不能代替PDF字体审计，PDF文字可提取也不能代替实际尺寸的视觉检查。

## 10. 技术文档与研究证据索引

- [LaTeX Project：LaTeX2e font selection](https://latex-project.org/help/documentation/fntguide.pdf)：文字与数学的选择维度、系列、形状与尺寸职责。
- [fontspec作者手册](https://ctan.mirror.norbert-ruehl.de/macros/unicodetex/latex/fontspec/fontspec.pdf)：字体角色、Scale、光学尺寸和真实字形选择；本次浏览版本为2026/08/11 v2.9h。
- [Latin Modern作者README/CTAN](https://ctan.org/texarchive/fonts/lm)：CM基础、扩展字符、Type1/OpenType格式与LM项目身份。
- [unicode-math官方项目页](https://ctan.org/pkg/unicode-math)：Xe/Lua下Unicode数学与OpenType数学字体职责。
- [LaTeX Project：graphics bundle guide](https://mirrors.ctan.org/macros/latex/required/graphics/grfguide.pdf)：缩放、包含边界、裁剪与非等比变形。
- [Matplotlib：PGF后端官方文档](https://matplotlib.org/stable/users/explain/text/pgf.html)：测量配置、引擎、preamble、rcfonts和主稿件协作。
- [PyMuPDF：TextPage官方文档](https://pymupdf.readthedocs.io/en/latest/textpage.html)：font/size/bbox/flags与资源清单的证据边界。
- [TUG/CTAN：LaTeX2e参考手册单位章节](https://tug.ctan.org/info/latex2e-help-texinfo/latex2e.html#Units-of-length)：pt、bp、x-height；手册明确标注为unofficial。
- A组`FONT_FINDINGS.md`与`papers.json`；B组`FONT_FINDINGS.md`、`papers.json`、`extras.json`；C组`FONT_FINDINGS.md`与`papers.json`：本文每个论文ID的图号、bbox、字体资源、实际字号、源PDF与视觉证据。

全部技术文档在2026-12-08核查。本指南给出可执行的选择和验收原则；不将所检查论文的字体事实改写为投稿规范，不通过删减既有模式获得表面一致。

## 11. 字体切换之后，检查完整图注和真实分栏

字体检查延伸到图注与相邻正文。同一句图注在五种配置下可能产生不同尾行；孤词、残余短尾和过大的词间空白需要逐份检查。优先压实共享表述、改善断行或调整真实版式，保持科学含义、图注职责与字号。五配置对照继续共用同一份图注；需要改文案时，五套一起重新编译并查看，保留同一内容的比较条件。

短示例页可以将定义、关键公式和直接解释放在同一阅读单元中。核对两栏段首段尾、公式间距和跨栏衔接。可用 [BYOL 五种字体示例](../examples/real_paper_reproductions/font_proofs/BYOL_FIVE_FONT_PAGES.pdf) 比较整页效果。
