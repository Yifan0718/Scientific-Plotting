# C 组字体、TeX 与最终物理字号审计

## 结论

**保留现有字体切换能力，并把正文、普通图内标签、数学和代码分成可配置角色。** 这 20 篇并不支持“论文图一律用 Arial”或“一律强制正文同族”的规则。Decision Transformer 的图内文本确为 Lora-Bold，LoRA 图内是 Calibri 与 CambriaMath，Code as Policies 将 Inconsolata 用于代码。更稳定的规则是：先识别文字职责，再按目标论文的字体和最终放置尺寸选择一个一致的方案。下表记录的是所下载的 arXiv v1 PDF，不代表最终出版规范。

**能看清字不等于能确定字体。** MuZero、QLoRA 和 Speculative Decoding 的图1属于整张栅格图；ACT 图1及 SayCan 的主体标签也无法精确取族名。VIMA 的情况不同：其 Type3 字形可由底层 text trace 读出字符串和尺寸，字体内部仍未提供可识别族名。RT-1 图3的大多数文字已转成轮廓，不能把残留的 Georgia-Italic 当作全图字体。PagedAttention 的匿名 TrueType 子集缺少可恢复的 name 表，未知状态应保留。[各论文来源见逐项链接及 source_identity.json。]

## 测量方法和可复核边界

1. 先逐张看完整目标图，再确定包含全部标签、箭头、对象和内部子图说明的裁剪框；主图注排除在外。图1为结果预告时另查方法图。34 张新增目标均已单独清晰显示，日志不把首次不完整裁剪算作通过。
2. 原生图框采用人工视觉包围框内的非白色像素边界细化，阈值为任一 RGB 通道小于 250。所报宽度是**可见图形的原生宽度估计**，不是作者源文件的 artboard、PDF 图像资源矩形或页面列宽；边界精度受 180–288 dpi 渲染的单像素步长限制，约 0.25–0.4 bp。包含图内子图说明，排除主图注。JSON 同时保留人工裁剪框与细化框。
3. 常规字体来自目标框内的 `get_text('dict')` span；VIMA 使用明确标注的 `get_texttrace` Type3 回退。字体族只按 PDF 内嵌名报告，不按肉眼相似度补全。坐标为 MuPDF 左上角原点，字号单位为 PDF bp，即 1/72 英寸；字体 size 与 span 的矩形高度是不同量。定义与 API 字段见 [PyMuPDF TextPage 官方文档](https://pymupdf.readthedocs.io/en/latest/textpage.html) 和 [坐标说明](https://pymupdf.readthedocs.io/en/latest/app3.html)。
4. 正文样本来自已读方法页的一段实际正文，其位置、字体、字符加权字号分布和哈希单独记录。表中的正文尺寸是该样本主字体的字符加权众数，不是对整篇模板字号的猜测。少量微小尺寸差异保留在 JSON，不把数学下标、页脚或段落标题混作正文字号。
5. 粗体/斜体同时保留 PDF flags 和字体名的显式标记，不把其中一个当作绝对真值。PyMuPDF 文档说明字体 flags 可能不完整或错误。因此“字族名字含 Bold”与“bold bit 已设置”分栏保存；视觉层级在逐篇观察中另述。匿名字体不据此猜具体族名。
6. RT-1 图1两段内部 (a)/(b) 说明保留在图框宽度内，但从普通图内标签的字体统计中分离。页级字体资源清单仅用于追踪对象，不能代替图区 span 证据。完整文字只留在私人核查目录，分发 JSON 使用文本 SHA-256、字符数和位置。

## 20 篇的实际字体与原生尺度

所有尺寸均为 PDF bp。范围覆盖提取到的非空文本，包括标题、变量和附属符号，**不是普通标签建议范围**。例如 RT-1 图1的 0.67 bp 是图中很小的运算符；PagedAttention 图6的微小字段字和 FlashAttention 的上标不应推广为可读性标准。`未知` 表示没有精确证据。

| 论文与原始版本 | 正文样本主字体 / 众数字号 | 图号、原生可见宽度 | 图内实际字体与字号范围 |
|---|---|---|---|
| [C01 DreamerV3](https://arxiv.org/abs/2301.04104v1) | NimbusRomNo9L-Regu / 12.07 | F1 ≈478.0；F3 ≈470.0 | F1: NimbusSanL-Regu, DejaVuSans / 7.39–10.61；F3: HelveticaNeue-Bold, NimbusRomNo9L-Regu, Arial-BoldMT, NimbusRomNo9L-Medi / 5.21–10.91 |
| [C02 MuZero](https://arxiv.org/abs/1911.08265v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈424.0 | F1: 栅格标签，族名/字号未知 |
| [C03 TD-MPC2](https://arxiv.org/abs/2310.16828v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈389.2；F3 ≈166.4 | F1: DejaVuSans, DejaVuSans-Bold, NimbusSanL-Bold / 6.16–9.96；F3: HelveticaNeue-Bold / 5.81–8.94 |
| [C04 Decision_Transformer](https://arxiv.org/abs/2106.01345v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈383.2 | F1: Lora-Bold / 10.87–24.47 |
| [C05 ALOHA_ACT](https://arxiv.org/abs/2304.13705v1) | NimbusRomNo9L-Regu / 9.86 | F1 ≈513.7；F4 ≈455.3；F5 ≈153.3 | F1: 栅格标签，族名/字号未知；F4: Nunito-Regular, ArialMT / 4.18–9.76；F5: Nunito-Italic, Nunito-Regular, ArialMT / 5.83–7.29 |
| [C06 SayCan](https://arxiv.org/abs/2204.01691v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈390.7；F4 ≈371.0 | F1: NimbusRomNo9L-Regu / 8.97–8.97（仅子图标题）；F4: 栅格标签，族名/字号未知 |
| [C07 Code_as_Policies](https://arxiv.org/abs/2209.07753v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈242.0 | F1: Inconsolata-Medium, Inconsolata-Bold, HelveticaNeue-Bold, HelveticaNeue / 4.92–8.85 |
| [C08 VIMA](https://arxiv.org/abs/2210.03094v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈451.3；F3 ≈410.3 | F1: Unnamed-T3 / 4.86–11.68（Type3，族名未知）；F3: Unnamed-T3 / 4.55–6.07（Type3，族名未知） |
| [C09 RT-1](https://arxiv.org/abs/2212.06817v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈396.0；F3 ≈230.0 | F1: HelveticaNeue-Light, Georgia-Italic, HelveticaNeue-Bold, ArialMT / 0.67–9.35；F3: Georgia-Italic / 5.22–5.22（仅残留数学字；主体为轮廓） |
| [C10 RT-2](https://arxiv.org/abs/2307.15818v1) | XCharter-Roman / 11.02 | F1 ≈464.3 | F1: HelveticaNeue, HelveticaNeue-Bold, STIXGeneral-Regular / 4.59–11.16 |
| [C11 PaLM-E](https://arxiv.org/abs/2303.03378v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈473.7 | F1: GoogleSans18pt-Regular, GoogleSans18pt-Bold, NotoColorEmoji / 5.75–7.39 |
| [C12 PerAct](https://arxiv.org/abs/2209.05451v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈466.3；F2 ≈497.7 | F1: MyriadPro-Regular / 6.08–6.08；F2: MyriadPro-Regular, Lato-Regular, Lato-Italic, LucidaFax-Italic / 3.78–9.71 |
| [C13 Octo](https://arxiv.org/abs/2405.12213v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈511.0；F2 ≈512.3 | F1: HelveticaNeue, HelveticaNeue-Bold / 6.69–13.37；F2: HelveticaNeue, STIXGeneral-Italic, CMSY10, CMMI7 / 5.98–13.09 |
| [C14 OpenVLA](https://arxiv.org/abs/2406.09246v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈395.0；F2 ≈393.7 | F1: HelveticaNeue, HelveticaNeue-Bold, STIXGeneral-Regular, STIXGeneral-Italic / 6.17–15.32；F2: HelveticaNeue, HelveticaNeue-Medium, STIXGeneral-Regular, STIXGeneral-Italic / 6.33–12.66 |
| [C15 FlashAttention](https://arxiv.org/abs/2205.14135v1) | SFRM1000 / 9.86 | F1 ≈395.3 | F1: MyriadPro-Semibold, MyriadPro-Regular, MyriadPro-It, MyriadPro-SemiboldIt / 3.50–8.00 |
| [C16 PagedAttention](https://arxiv.org/abs/2309.06180v1) | LinLibertineT / 9.86 | F1 ≈219.5；F5 ≈188.8；F6 ≈236.8 | F1: DejaVuSans, font000000002a9d5cfe / 4.17–7.32；F5: font000000002a9d5cfe / 4.91–5.73；F6: font000000002a9d5cfe, font000000002a9d5d4a / 2.54–4.35 |
| [C17 LoRA](https://arxiv.org/abs/2106.09685v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈116.5 | F1: CambriaMath, Calibri / 5.05–8.92 |
| [C18 QLoRA](https://arxiv.org/abs/2305.14314v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈385.2 | F1: 栅格标签，族名/字号未知 |
| [C19 Switch_Transformers](https://arxiv.org/abs/2101.03961v1) | NimbusRomNo9L-Regu / 9.96 | F1 ≈363.2；F2 ≈354.2 | F1: HelveticaNeue-Light / 3.77–6.74；F2: Helvetica, Tahoma, Helvetica-Bold / 3.81–5.98 |
| [C20 Speculative_Decoding](https://arxiv.org/abs/2211.17192v1) | NimbusRomNo9L-Regu / 10.06 | F1 ≈474.5；F5 ≈477.2 | F1: 栅格标签，族名/字号未知；F5: DejaVuSans, DejaVuSans-Oblique / 4.20–6.86 |

### 这张表能支持的判断

**普通说明、数学、代码需要不同的字形职责。** Code as Policies 中，等宽代码与普通说明并存；LoRA 使用数学字体保留矩阵、秩和初始化符号；Octo 与 OpenVLA 的数学符号由 STIX/Computer Modern 等承担。字体切换应覆盖这些角色之间的协调，不应把代码缩进或数学语法简单替换成常规文本。

**字族名称不能替代字号。** PaLM-E 的内嵌名字是 `GoogleSans18pt-Regular/Bold`，图内实际字号约 5.75–7.39 bp。字符串中的 `18pt` 不是页面字号。Decision Transformer 的 `Lora-Bold` 也不意味着 LoRA 低秩适配方法；它是该图的字体名字。这两种名称歧义应在审计和字体映射时显式处理。

**整页资源清单不能证明某图用了某字体。** MuZero 图1没有可提取的图内字体；QLoRA 图1也是栅格图。Speculative Decoding 页面别处出现的 `TeXGyreCursor-Bold` 不能据此归给其栅格图1。对 RT-1 图3，仅有少量 Georgia-Italic span，同样不足以说明其余轮廓标签的族名。对应图像与方法观察见 [MuZero](https://arxiv.org/abs/1911.08265v1)、[QLoRA](https://arxiv.org/abs/2305.14314v1)、[Speculative Decoding](https://arxiv.org/abs/2211.17192v1)、[RT-1](https://arxiv.org/abs/2212.06817v1)。

**图1的任务不同，字号层级也不同。** 结果预告的坐标、刻度、图例和强调方法名是一组职责；方法图中的接口、变量和模块名是另一组职责；语义场景中的对话、对象身份、动作词和状态结果又是一组职责。DreamerV3/TD-MPC2/Switch 的结果图，不宜被当作 SayCan/VIMA 式叙事图的排版模板。此处属于基于样本的设计归纳，并非会议规定。

## 最终排版尺度：从原生宽度到可读字号

以相同单位表示原生图宽 $W_n$ 和最终放置宽度 $W_f$，统一缩放时有：

$$s_f = s_n\frac{W_f}{W_n}.$$

例如某源图可见宽度为 480 bp，原生普通标签为 8 bp，若按同一可见框缩放到 240 bp，标签实际成为 4 bp。该计算是几何缩放关系，不是可读性推荐。若插入的是带白边的完整 PDF，应使用真正被 `includegraphics` 缩放的页面/裁剪框宽度作为分母；不能拿可见墨迹宽度去替代带白边的插入宽度。若图形与标签分别排版，或发生非等比缩放，应分别检查实际转换后的结果。

TeX 的 `pt` 与 PDF 的 `bp` 也需区分：1 TeX pt = 1/72.27 英寸；1 bp = 1/72 英寸。因此 10 TeX pt 导出的尺寸约为 9.963 PDF bp，不能把这当作字体被意外缩小。该定义见 CTAN 托管的 [LaTeX2e 参考手册，长度单位](https://tug.ctan.org/info/latex2e-help-texinfo/latex2e.html#Units-of-length)（手册本身标注为 unofficial reference manual）。

实用流程是先给出目标论文的单栏/跨栏放置宽度，再确定正文标签、标题、代码和数学下标的角色尺寸；导出后读**实际嵌入最终论文 PDF**中的尺寸并检查物理大小。不能仅以浏览器 200% 放大时清楚作为通过依据，也不能只看源文件中的 `font-size`。没有目标期刊规范时，应把普通标签的阅读质量设为目标而非从文献最小值反推固定下限。

## TeX 字体链如何保留现有切换能力

### 1. 保留入口，明确角色

保留已有的字体族选择、正文/无衬线切换和数学渲染入口。增加或维护四个明确角色：普通文字、可选强调文字、数学、代码。正文同族可以作为一个配置，清晰的图内无衬线也可以作为一个配置；两者都应受目标模板与实际输出约束。若当前例图只用一种字体，仍保留这些角色映射，避免下一张含代码或公式时重写整个管线。

切换后需同时重新测量字符串宽度、换行、标签框和数学盒尺寸。字体字面相似并不保证字宽相同；将 family 名替换而沿用旧包围框，会造成溢出和对齐错误。这是版面几何推论，不是对任一特定字体的评价。

### 2. 根据 TeX 引擎配置文字和数学

`fontspec` 为 XeLaTeX 与 LuaLaTeX 提供 OpenType/AAT 字体选择；`unicode-math` 在这些引擎下提供 Unicode 数学与 OpenType 数学字体支持。它们承担不同职责，选择正文族不会自动证明所有数学符号均已匹配。保持目标论文相同的引擎和 preamble；pdfLaTeX 分支继续使用与目标模板兼容的传统字体/数学配置，不把 Xe/Lua 专用配置无条件放入所有引擎。来源：[fontspec 官方包页](https://ctan.org/pkg/fontspec)、[unicode-math 官方包页](https://ctan.org/pkg/unicode-math)。

数学语义继续由 TeX 或可靠的数学排版器处理，保留上下标、粗体向量、矩阵、分式、负号和希腊字母的职责。不能以普通字符串外观近似替代可检查的数学结构。正文衬线、图内无衬线、数学斜体并存时，需通过权重、字号和色彩建立协调，而不是删除数学字形。

### 3. 让测量与最终排版使用同一套字体

Matplotlib PGF 官方文档允许通过 `pgf.texsystem` 选择 TeX 引擎，并以 `pgf.preamble` 和 `pgf.rcfonts` 控制字体配置；布局测量依赖实际字体配置。若论文采用 PGF，应让图和主文档使用一致的引擎、字体定义与相关宏，避免先用系统替代字体计算标签框，最后才交给另一套 TeX 字体渲染。来源：[Matplotlib PGF backend 官方文档](https://matplotlib.org/stable/users/explain/text/pgf.html)。

SVG/PDF 与 TeX 标签混合时也采用同样原则：图形坐标与 TeX 文本的缩放矩阵要明确，字号以最终 PDF 为准。可编辑文字保留字体嵌入证据；轮廓文字保留矢量质量但不能再声称有可恢复的字体/字号；栅格标签需要在目标物理尺寸下检查分辨率。三种输出状态应写入导出报告，而不是统一写成“字体已验证”。

### 4. 输出应报告什么

一次字体切换后的最小报告应包含：所选角色配置与引擎；最终插图宽度；正文和普通标签的实际 PDF 字号；数学/代码是否保留语义；嵌入族名或明确的未知/轮廓/栅格状态；最终大小下的溢出、字符缺失、负号和上下标检查结果。它不应把源文件声明值当作成品证据，也不应替换掉现有的字体切换界面。

## 证据文件和范围

`papers.json` 保存每一目标图与正文的 bbox、实际 span 字体、尺寸、flags、字形名中的粗斜体信息、字符数与文本哈希；`source_identity.json` 保存版本和 PDF SHA-256；`view_log.json` 保存逐张查看结果、图片 SHA-256 与裁剪修正历史。所有路径相对 `research_c`，方便映射。

本报告不做期刊合规声明。锁定 v1 是为了研究首次公开的图形叙事与实现；如果最终任务是对齐具体会议的 camera-ready，应重新取得其对应版本和当年官方模板，不能把本表直接当作投稿规范。
