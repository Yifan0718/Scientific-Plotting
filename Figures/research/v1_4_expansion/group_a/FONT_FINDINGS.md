# A组字体实测、TeX职责与可切换排版规则

## 结论

**保留既有全部字体切换模式，并按文字角色配置。** 本组实际PDF包含衬线说明、无衬线标签、等宽代码、装饰性模型符号和独立数学字体。Toolformer使用Roboto搭配正文Nimbus；Graph of Thoughts使用LiberationSerif；Self-Refine用Times与代码字体；WebArena使用Palatino；AutoGen分别用Chalkboard表示会话、Monaco表示代码。它们支持多条合法设计路线，不支持“一律用同一字体”的规则。具体记录是该PDF版本的事实，不是会议字体政策。[A03](https://arxiv.org/abs/2302.04761) [A05](https://arxiv.org/abs/2308.09687v4) [A07](https://arxiv.org/abs/2303.17651) [A16](https://arxiv.org/abs/2307.13854v4) [A19](https://arxiv.org/abs/2308.08155v2)

**字号要以最终放置尺寸判断。** 本组不少标签在原论文页面上仅4–6 PDF bp；这是实测事实，不是推荐下限。相同名义尺寸的字体有不同x-height、字宽和笔画密度；更换字体后必须重新检查换行、碰撞、数学上下标和视觉层级。fontspec提供按实际字体特征及尺寸协调的能力，但配置不能代替成品审阅。[fontspec](https://mirrors.ctan.org/macros/unicodetex/latex/fontspec/fontspec.pdf)

**PDF文字可提取、PDF文字家族可识别和源文件可编辑是三件事。** Voyager与SWE-agent的Type3文字可由text trace提取，但家族名缺失；Tree of Thoughts的内部font000…名字也不能转换为字体家族。完整栅格图没有PDF文字span，矢量轮廓也可能没有文字span。A18图3里能抽到Nimbus子图说明，并不意味着邻近代码也使用Nimbus。审计按具体区域和角色记录，不以页面font list替代图内证据。[PyMuPDF TextPage](https://pymupdf.readthedocs.io/en/latest/textpage.html)

## 测量方法与可以支持的结论

1. 对每幅已看的图手工确定边界，排除主图注，读取该区域内的文字span；以中心点归属避免仅碰到框线的外部正文被算入。
2. 记录PDF字体名称、size、bbox与bold/italic标志，并对Type3补用text trace。font000…与Unnamed-T3保留未知家族；未读取到明确名称表时不依据外形猜测。
3. 图所在页面另选正文区域，独立记录正文家族、字号与单/双栏背景。图的字体不是从正文反推的。
4. 字体资源hash及TrueType名称表见`font_identity.json`；逐span位置与属性见`font_spans.json`。
5. PDF标志是提取器对字体资源的报告：Roboto-Medium可能没有bold位，匿名Type3的False也不能证明设计者选择了regular。准确陈述是“有此名称/标志”，不是保证完整恢复原始字体声明。

坐标采用PyMuPDF左上原点，单位point为1/72英寸，本报告记作PDF bp。TeX pt为1/72.27英寸；所以10 TeX pt在未额外缩放时约9.9626 PDF bp。TeX源码与graphics实现均明确区分单位。PDF size还可能受到图形变换影响，表内小幅差异不被擅自还原为作者原始字号命令。[PyMuPDF坐标](https://pymupdf.readthedocs.io/en/latest/grounding.html) [TeX源码](https://cs.stanford.edu/content/contacting-donald-knuth/programs/tex.web) [graphics源码说明](https://mirrors.ctan.org/macros/latex/required/graphics/graphics.pdf)

## 实测表

“主要span”按可提取字符量列出，不能代表截图或未提取的局部；数值均为PDF bp。图宽为手工框定的可见图区域宽，主图注不计。粗斜体完整标志保存在JSON。

| 论文 | 图/页面 | 可见图宽bp | 主要可提取字体与字号bp | 图层情况 |
|---|---:|---:|---|---|
| A01 | 1 / 1 | 504.4 | not extractable | not extractable |
| A01 | 3 / 7 | 479.2 | not extractable | not extractable |
| A01 | 5 / 8 | 443.9 | not extractable | not extractable |
| A02 | 1 / 1 | 376.2 | not extractable | not extractable |
| A02 | 2 / 2 | 378.0 | Unnamed-T3 5.163；Unnamed-T3 6.195；Unnamed-T3 4.819 | 文字与尺寸可提取；家族未知 |
| A03 | 1 / 2 | 396.0 | Roboto-Medium 7.040；Roboto-Light 7.040；ArialMT 7.040 | 有可识别文字；局部图片另核对 |
| A03 | 2 / 2 | 396.0 | Roboto-Light 6.600；Roboto-Light 7.040；Roboto-LightItalic 7.040 italic | 有可识别文字；局部图片另核对 |
| A04 | 1 / 2 | 316.0 | font000000002a144e18 7.033；font000000002a144e18 7.574；font000000002a144e18 7.033 bold | 文字与尺寸可提取；家族未知 |
| A05 | 1 / 3 | 504.0 | LiberationSerif 5.243；LiberationSerif 5.789；LiberationSerif 5.656 | 有可识别文字；局部图片另核对 |
| A05 | 2 / 3 | 239.0 | LiberationSerif 5.899；LiberationSerif-Bold 7.424 bold；LiberationSerif-Bold 6.598 bold | 有可识别文字；局部图片另核对 |
| A06 | 1 / 2 | 396.0 | font000000002a1566ab 5.172；font000000002a1566ab 5.172 bold；font000000002a1566ab 4.232 | 文字与尺寸可提取；家族未知 |
| A06 | 2 / 4 | 396.0 | NimbusRomNo9L-Regu 9.963；ArialMT 6.710；CMMI10 9.963 italic | 有可识别文字；局部图片另核对 |
| A07 | 1 / 2 | 356.0 | Times-Roman 8.307；Times-Roman 18.275；Times-Bold 8.307 bold | 有可识别文字；局部图片另核对 |
| A07 | 2 / 3 | 396.0 | SFTT0900 8.966；NimbusRomNo9L-Medi 7.173 bold；NimbusRomNo9L-Medi 8.966 bold | 有可识别文字；局部图片另核对 |
| A08 | 1 / 2 | 396.0 | HelveticaNeue-Light 5.162；HelveticaNeue-Bold 5.162 bold；AmericanTypewriter 5.162 | 有可识别文字；局部图片另核对 |
| A09 | 1 / 1 | 214.0 | TimesNewRomanPSMT 8.603；Calibri-Bold 9.558 bold；TimesNewRomanPS-BoldMT 8.603 bold | 有可识别文字；局部图片另核对 |
| A09 | 2 / 4 | 449.0 | Calibri 11.539；TimesNewRomanPSMT 8.654；Calibri-Bold 8.654 bold | 有可识别文字；局部图片另核对 |
| A10 | 1 / 2 | 363.0 | Comfortaa-Bold 7.055 bold；Arial-BoldMT 7.055 bold | 有可识别文字；局部图片另核对 |
| A10 | 2 / 3 | 451.0 | ArialMT 4.409；ArialMT 4.095；Comfortaa-Medium 4.409 | 有可识别文字；局部图片另核对 |
| A11 | 1 / 2 | 404.0 | LiSungLight 9.835 | 有可识别文字；局部图片另核对 |
| A11 | 2 / 6 | 475.0 | NimbusRomNo9L-Regu 8.966 | 有可识别文字；局部图片另核对 |
| A12 | 1 / 2 | 371.0 | Consolas 5.886；Consolas 5.319；Consolas 5.333 | 有可识别文字；局部图片另核对 |
| A12 | 2 / 3 | 387.0 | Calibri-Bold 6.771 bold；Calibri-Bold 7.697 bold；Calibri-Bold 5.092 bold | 有可识别文字；局部图片另核对 |
| A13 | 1 / 2 | 391.0 | Calibri 5.826；Calibri-Bold 5.826 bold；Calibri-BoldItalic 5.826 bold italic | 有可识别文字；局部图片另核对 |
| A13 | 2 / 3 | 393.0 | Calibri 6.598；Calibri 5.962；Calibri-Bold 6.598 bold | 有可识别文字；局部图片另核对 |
| A14 | 1 / 1 | 394.0 | ArialMT 5.347；Arial-BoldMT 5.347 bold；Arial-BoldItalicMT 5.347 bold italic | 有可识别文字；局部图片另核对 |
| A15 | 1 / 2 | 425.0 | SFTT0800 4.981；NimbusRomNo9L-Regu 8.966；IGFCTT1-u26 2.989 | 有可识别文字；局部图片另核对 |
| A16 | 1 / 2 | 396.0 | Palatino-Italic 7.188 italic；Palatino-Roman 7.188；TimesNewRomanPSMT 4.792 | 有可识别文字；局部图片另核对 |
| A16 | 2 / 3 | 396.0 | TimesNewRomanPSMT 8.446；TimesNewRomanPSMT 5.490；HelveticaNeue-Bold 8.446 bold | 有可识别文字；局部图片另核对 |
| A17 | 1 / 1 | 376.0 | DejaVuSans 5.566；DejaVuSans 5.611；DejaVuSans 4.489 | 有可识别文字；局部图片另核对 |
| A17 | 2 / 2 | 352.0 | HelveticaNeue-Italic 4.752 italic；OpenSans-Italic 4.752 italic；OpenSans-Regular 4.526 | 有可识别文字；局部图片另核对 |
| A18 | 1 / 1 | 267.0 | Unnamed-T3 5.878；Unnamed-T3 5.225；Unnamed-T3 6.270 | 文字与尺寸可提取；家族未知 |
| A18 | 2 / 2 | 360.0 | Unnamed-T3 5.762；Unnamed-T3 8.643；Unnamed-T3 10.088 | 文字与尺寸可提取；家族未知 |
| A18 | 3 / 4 | 396.0 | Unnamed-T3 5.908；Unnamed-T3 7.096；Unnamed-T3 7.603 | 代码Type3未知；子图说明已知 |
| A19 | 1 / 1 | 396.0 | Chalkboard 4.803；Arial-BoldMT 6.365 bold；Calibri 6.365 | 有可识别文字；局部图片另核对 |
| A19 | 2 / 4 | 371.0 | Monaco 4.854；Arial-BoldMT 6.443 bold；Chalkboard 6.443 | 有可识别文字；局部图片另核对 |
| A20 | 1 / 2 | 392.0 | not extractable | not extractable |
| A20 | 2 / 4 | 396.0 | not extractable | not extractable |

### 正文参照与重要局部

本组A01正文主要为LinLibertineT约9 bp，其余所选正文区主要为NimbusRomNo9L-Regu，通常约10 bp；A09和A10约11 bp。这里只说明抽样的正文上下文，不把抽取到的一种正文家族视为整篇所有元素的统一家族。逐区域范围与尺寸分布见`papers.json`的`body_context`。

- **A01、A02图1、A20：** 整图栅格文字的家族、PDF字号与粗斜体均为not extractable。新图可参照层级和任务表达，但应重新建立文字层，不能声称继承其精确字体。
- **A02图2、A04图1、A06图1、A18图1/2：** 文字和size可读，真实家族不可识别。可以利用尺寸和相对层级，不把内部名当作字体配置。
- **A10：** Comfortaa/Arial标签有文字对象，多处数学符号却为小栅格图。新实现应将状态、动作、奖励重排为数学文本。
- **A11：** 图1实际PDF名称为LiSungLight，不因看起来接近某种衬线而登记为Times；名称表只支持该PostScript名称。
- **A15、A16：** 外部任务标签可提取，网页截图内字不能由这些标签的家族推断。
- **A19：** 消息与代码使用不同家族是可观察的角色分工；保留这种分工不意味着必须默认手写体，用户仍可选严谨衬线、无衬线或其他既有模式。

## 一张图中的文字角色

| 角色 | 排版目标 | 推荐实现责任 | 字体切换应保留什么 |
|---|---|---|---|
| 场景内短标签/动作词 | 低阅读负担、贴近操作对象 | 可编辑label层，避免嵌入生成像素 | 衬线/无衬线/已有展示字体均可；检查小尺寸字面 |
| 角色对话/任务指令 | 明确说话者与指代、保持短句 | dialogue/prompt层与气泡几何分离 | 字体可变，角色身份不只靠字体区分 |
| 数据坐标轴/单位/图例 | 数值一致、负号与小数可读 | 绘图库或TeX文字层 | 数字、普通标签、数学变量可分别匹配 |
| 代码/API/路径 | 缩进、字符、引号、行号可检验 | 可编辑等宽代码层 | 保留mono角色，允许不同等宽家族 |
| 数学/状态下标 | 与正文符号、运算关系一致 | TeX或等价数学引擎 | 数学家族独立配置，保留斜体、直立算子和符号 |
| 主图注/交叉引用 | 论文叙述和编号一致 | 论文TeX | 由论文类/样式控制，不烧进图像 |
| 照片、场景、热图像素 | 真实数据或明确示意对象 | 独立图像/矢量层 | 换字体时不重绘科学数据或改变对象身份 |

这里的角色是工作流职责，不是强制新增某种公开API名称。实现应把当前已经存在的所有字体模式映射到这些职责，保留原模式、别名和使用入口；不删掉衬线路线，也不将某个新默认值变成唯一合法值。

## TeX负责什么，什么时候需要它

**普通PDF/SVG输出路线。** 绘图程序负责图内文本的字体与排版，论文TeX负责包含尺寸、图注和正文引用。插入已经包含文字的PDF后，仅修改论文正文家族不会重排该PDF内部字形；栅格图更不会随之改变。需要完全匹配时，应在生成图的阶段使用一致字体，或把图内文字移到TeX覆盖层。`graphicx`处理包含、边界、缩放和裁切，不是已有图中文字的重新排版器。[graphics](https://mirrors.ctan.org/macros/latex/required/graphics/graphics.pdf)

**Matplotlib usetex路线。** 适合需要LaTeX数学与其支持字体组合的文本，但要明确引擎和可支持的家族；它不是任意系统字体通用开关。Matplotlib官方文档列出了PSNFSS家族和相应数学配套，选择sans普通文本也不会自然保证所有数学符号采用同一sans。源码中的反斜杠、下划线和宏还要符合所用文本模式。[usetex](https://matplotlib.org/stable/users/explain/text/usetex.html)

**PGF + XeLaTeX/LuaLaTeX路线。** 需要与论文中fontspec、unicode-math或系统OpenType字体精确协作时，可统一TeX引擎与preamble。若preamble拥有字体配置权，应清楚决定`pgf.rcfonts`的开关，避免Matplotlib和TeX重复设置。导出图与论文编译应使用同一配置来源，不能一个阶段使用默认字体、另一个阶段才补改名称。[PGF](https://matplotlib.org/stable/users/explain/text/pgf.html) [fontspec](https://mirrors.ctan.org/macros/unicodetex/latex/fontspec/fontspec.pdf)

**直接TeX/TikZ或文字覆盖层路线。** 适合符号密集的结构图和需要与正文保持严格数学语义的标签。图像、场景对象及柔边效果可保持独立，文字由TeX排版。不是所有短标签都需要进入数学模式；普通词、变量、单位和代码应分别处理。来源中不同图的字体事实说明多角色方案有效，不能倒推为“所有元素一律TeX”或“一律不用TeX”。

**SVG文本与路径的选择。** SVG把字转路径时能固定字形，但不再保持同样的文本语义；保留文字时需要观看端有相应字体。PDF字体嵌入、子集与Type3/TrueType同样有不同实现性质。最终审阅要检查实际输出，不只检查脚本中的font.family字符串。[Matplotlib字体文档](https://matplotlib.org/stable/users/explain/fonts.html)

## 最终尺寸的计算和验收

图像在论文中等比例放置时，字面与所有几何一起缩放。若导出成品宽度为W_export、最终放置宽为W_final，则同一单位下：

`s_final = s_export × W_final / W_export`

这是等比例缩放的几何关系。这里W_export必须使用实际导出画布/页面宽，不可用本报告手工可见bbox宽替代；带留白、trim或clip时应先明确实际使用边界。若字体输入为TeX pt，先按72/72.27转换成PDF bp，再与实际PDF抽取对照。避免把论文原图4 bp下标、18 bp省略号或大标题混入“普通标签推荐字号”。[TeX源码](https://cs.stanford.edu/content/contacting-donald-knuth/programs/tex.web) [graphics](https://mirrors.ctan.org/macros/latex/required/graphics/graphics.pdf)

验收围绕成品进行：在最终单栏/双栏宽度阅读主标签；确认数字和代码标点；检查变量上下标、希腊字母、负号和单位；核对换字体后的边界、箭头端口、换行和遮挡；从最终PDF抽取一组已知标签并确认对应字体资源。文字转曲或栅格应明确登记，不能把“看得见”写成“可编辑”。字体模式切换应只改变排版角色，不改变对象、数据、路径或方法含义。

## 官方排版与抽取文档

- [T01 Matplotlib: Text rendering with LaTeX](https://matplotlib.org/stable/users/explain/text/usetex.html)：usetex使用LaTeX，支持的标准字体家族和数学配套有明确限制；通用sans选择不等于所有数学自动转为sans。
- [T02 Matplotlib: Text rendering with XeLaTeX/LuaLaTeX via the pgf backend](https://matplotlib.org/stable/users/explain/text/pgf.html)：PGF后端可指定TeX引擎和preamble；pgf.rcfonts决定是否由rcParams生成字体设置。
- [T03 Matplotlib: Fonts in Matplotlib](https://matplotlib.org/stable/users/explain/fonts.html)：PDF字体嵌入及SVG文本/轮廓输出有不同属性；SVG文字依赖观看端字体，路径则失去原文本表示。
- [T04 fontspec package manual](https://mirrors.ctan.org/macros/unicodetex/latex/fontspec/fontspec.pdf)：XeTeX/LuaTeX下分别设置main/sans/mono，并可通过字体特征、字体文件和Scale协调实际字面尺寸。
- [T05 PyMuPDF: Grounding and coordinates](https://pymupdf.readthedocs.io/en/latest/grounding.html)：坐标与字体测量使用1/72英寸的point，PyMuPDF原点为页面左上；不可不加转换当作TeX pt。
- [T06 Donald Knuth: TeX source (tex.web)](https://cs.stanford.edu/content/contacting-donald-knuth/programs/tex.web)：TeX point为1/72.27英寸，源码明确inch及bp的换算。
- [T07 LaTeX Project: graphics package source documentation](https://mirrors.ctan.org/macros/latex/required/graphics/graphics.pdf)：图形边界单位bp、缩放与图形包含由graphics实现；单位换算与尺寸计算独立于图内既有字形。
- [T08 PyMuPDF: TextPage span properties](https://pymupdf.readthedocs.io/en/latest/textpage.html)：span暴露font、size和样式flags；字体bbox不等于可见墨迹，提取器字体标志不是源设计文件。
