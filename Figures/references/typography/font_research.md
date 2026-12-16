# v1.3 字体调研：真实论文中图、数学与正文的搭配

## 结论与本轮建议

**当前包优先采用“图内普通文字跟随论文正文衬线家族”的方案。** 直接参照是 Segment Anything 的 ICCV 官方版：Fig.1 与 Fig.4 的主体文字和正文都属于 Times 系，Fig.4 图标签约 8.07 PDF pt、正文约 9.96 PDF pt。图、图注与正文在同一页上视觉连续，正文级别的加粗保留给真正的层级。

另保留“协调的无衬线图标签”作为明确的可选配置。Restormer、DiT、AlphaFold 3、Coscientist 和 Transformer 原论文都展示了无衬线图标签与衬线正文的搭配。它们说明可采用两条成熟路线，具体应在目标论文页中比较字族、字重、视觉字面大小和数学搭配。

本轮主线保持已有论文的 Times 字体栈，只改变图内家族和角色比例。新建论文可在模板允许时考虑 newtx；已完成的论文由原文档类和字体配置继续决定正文与数学。

## 检查方法

- 实际读取六篇一手论文PDF，其中三篇新增下载自CVF/NeurIPS官方发布入口；旧三篇按原记录校验PDF身份。
- 逐张实际打开八张144dpi论文整页，包含图、图注和正文。对每页分别指定图体、caption和正文矩形，提取PDF字体名、放置后的字号、span数和字符数。
- 尺寸以PDF points计，72pt=1inch；它与TeX point存在约0.4%的差异。这里记录发表样本的实际数值，不将小字号直接推广为本包的门槛。
- `font_evidence.json`保存精确来源、PDF与页面预览SHA256、测量区域和字体分布。原文正文不写入证据文件。
- Transformer Fig.1的文字位于一张1520×2239像素的嵌入图中，PDF没有该区域的文本span。视觉上可判断细无衬线字形，但不据外观冒认具体字体名。

## 逐例观察

| 原论文与图位 | 图内实际字体证据 | 图注与正文 | 可迁移的处理 |
|---|---|---|---|
| **Segment Anything，ICCV 2023，Fig.1，PDF p1** | 主体 `NimbusRomNo9L-Reg`：普通标签约6.48pt，面板说明约8.25pt；同系加粗少量用于关键词。四个`ArialMT`span均为项目符号“•”，不是主体标签。 | 图注与正文以`NimbusRomNo9L-Regu`约9.96pt为主。 | 图与正文保持同一Times风格；面板说明可放在下方；普通对象标签保持regular，重点由结构、颜色与少量加粗共同建立。 |
| **Segment Anything，Fig.4，PDF p5** | 图内主体`NimbusRomNo9L-Reg`约8.07pt，少量局部字符约7.12pt。 | 图注/正文Times系约9.96pt。 | 这是当前8pt复杂图最直接的字体参照：普通模块文字、输入输出和正文呈现同一书写气质，不需要依靠大幅粗体标题。 |
| **Restormer，CVPR 2022，Fig.2，PDF p3** | 主要图标签为`FreeSans`，约5.27、6.02、6.78pt；变量和数学记号另有数学/衬线字形。 | 图注Times系约8.97pt，正文约9.96pt。 | sans标签可以与Times正文共存；整图层级由模块、色块、路由和局部展开承担。部分标签较小，本包按实际可读性定字号，不照抄这些最小值。 |
| **AlphaFold 3，Nature 2024，Fig.2，PDF p3** | 主体`HelveticaNeueLTStd-Roman`约6pt；少量italic、下标和8pt面板字母。 | 图注`HardingText`约7pt，正文约8.25pt。 | 图内sans统一且以regular为主；粗体集中在面板身份。正文/图注的专业衬线字体与图内sans构成明确分工。其生产规范属于Nature，不自动变成本包的顶会规则。 |
| **Coscientist，Nature 2023，Fig.1，PDF p2** | `HelveticaNeueLTStd-Roman`及内部编码变体约7pt；少量同系bold。 | 图注`HardingText`约7pt，正文约8.25pt。 | 同一图内图例、流程和照片引线使用同一个sans家族，模块文本regular，重点由模块位置与颜色承担。无须把每类标签变为粗体。 |
| **DiT，ICCV 2023，Fig.3，PDF p3** | 图内存在`Helvetica`、`ArialMT`、`Avenir-Book`与`CambriaMath`；细模块文字多约5.38pt，主要模块约8.37pt。 | 图注/正文Times系约9.96pt，正文数学中有Computer Modern。 | 它的优势是模块主次与结构对照。字体多路混用和较小细标签不作为本包的复制目标；本包可以用统一TeX数学进一步收敛。 |
| **Attention Is All You Need，NeurIPS 2017，Fig.1/2，PDF p3/4** | Fig.1内部文字嵌入位图，视觉为细无衬线；Fig.2上方标题是可提取的Times系约9.96pt，内部方块文字仍来自图像。 | 图注/正文Times系约10pt。 | 轻字重图标签与衬线论文可协调；图块短标签没有全部加粗。当前工程继续使用可编辑TeX字层，提高符号一致性和后期可改性。 |

## 对当前v1.2的精确诊断

当前`paper_fonts.tex`加载`times,mathptmx,helvet`，图和论文确实经过同一TeX系统排版。但是：

1. `FigLabelFont`与`FigSmallFont`明确选择`\sffamily`，普通图文字因此落到Helvetica系；正文的`\rmfamily`仍是Times系。**共享字体配置文件本身并不会使两个家族看起来相同。**
2. `FigPanelFont`使用9pt sans bold，部分重点标签也同时加粗、上色或放大。字族、较大的x-height和重复的粗体层级叠加，使图中文字的视觉重量更明显。
3. 数学层继承TeX数学，而普通模块标签是sans，数学较密集的图更容易产生两种书写风格交替的观感。改成论文roman可直接改善这类图的连续性。
4. 手绘资产、线稿轮廓与文字可以分别承担风格。字体跟随论文后，手绘风格仍由科学物件、轮廓和布局保留，不需要再把数学或所有标签换成手写字体。

## 可执行的字体方案

### 默认：paper-serif

- 保留论文自己的正文与数学配置。
- 普通图标签、图例、坐标、刻度数字采用正文roman家族；变量继续使用同一TeX数学配置与宏。
- 普通标签先以7.8–8.2 TeX pt附近做真实尺寸试排；这只是当前174mm/83mm母版的起点，最终按具体版式检查。
- 面板身份与面板描述分层：面板字母/必要主标题可以适度加粗；普通模块保持regular；Ours与直接收益保留适度强调。
- Math-heavy机制图优先评估该方案。更换字体后重新计算字宽、行高、换行和连接端口净空，不用机械缩小字号填进原框。

### 可选：coordinated-sans

- 当目标出版规范或图的视觉语言采用sans时，选择一个一致的sans家族。
- 以regular为主体，面板字母、Ours和少数关键收益使用同家族bold；通过层级和空间组织突出重点。
- 用同一TeX数学配置处理公式。对sans和数学的视觉尺寸做整页比较，检查x-height、括号、下标和基线。
- Nature明确要求的字体和字号由Nature目标配置承担；不将其5–7pt约束套到CVPR/NeurIPS/ICLR所有图上。

### 数学栈与工程边界

- PDF中允许出现多个数学字库名。CTAN说明`mathptmx`本身会组合Times、Symbol、Chancery和Computer Modern字形。字体列表里出现CMR/CMSY，不能直接判为字体不一致。
- 应核验的是同一角色的字体与符号配置：图的文字家族、图/正文的数学栈和命名宏，以及测量时与最终TeX编译时的一致性。
- PGF的测量preamble和论文的最终preamble一致，`pgf.rcfonts=False`让共享TeX配置承担字体选择，Matplotlib文字族与选定roman/sans策略相配。
- CTAN将`mathptmx`列为旧方案并推荐`newtx`。新建论文且目标模板允许时，可选`newtxtext`/`newtxmath`作为Times风格的新方案；当前任务先保留已有正文，避免更换整篇论文的字体和数学度量。

## 这轮如何验收字体修改

1. 用同一机制、同一数据、同一尺寸对比旧版与候选，先隔离字体变化。
2. 在单图、100%论文页和单栏小图中分别看：整体协调、普通标签可读性、上下标与数学、Ours焦点、图例与caption衔接。
3. 检查字体变化导致的字宽、换行、框内净空、轴标签/收益标注碰撞；这些是此次需要重新检查的实际风险。
4. 对SVG文字、TikZ和PGF三条路径核对同一字体契约。已有正文不被图的宏包静默改写。
5. 形成具体选择结论，保留可切换的sans方案；正文家族改变时重新构建，不沿用旧字体度量生成的图。

## 一手来源

- SAM官方论文：<https://openaccess.thecvf.com/content/ICCV2023/papers/Kirillov_Segment_Anything_ICCV_2023_paper.pdf>。
- DiT官方论文：<https://openaccess.thecvf.com/content/ICCV2023/papers/Peebles_Scalable_Diffusion_Models_with_Transformers_ICCV_2023_paper.pdf>。
- Transformer官方论文：<https://proceedings.neurips.cc/paper/2017/file/3f5ee243547dee91fbd053c1c4a845aa-Paper.pdf>。
- Restormer官方论文：<https://openaccess.thecvf.com/content/CVPR2022/papers/Zamir_Restormer_Efficient_Transformer_for_High-Resolution_Image_Restoration_CVPR_2022_paper.pdf>。
- AlphaFold 3出版社PDF：<https://www.nature.com/articles/s41586-024-07487-w.pdf>。
- Coscientist出版社PDF：<https://www.nature.com/articles/s41586-023-06792-0.pdf>。
- Nature官方figure规范：<https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/>。这里的Arial/Helvetica、正文标签5–7pt及面板8pt规范只用于Nature目标。
- CTAN mathptmx：<https://ctan.org/pkg/mathptmx>。
- CTAN newtx：<https://ctan.org/pkg/newtx>。
- Matplotlib官方PGF说明：<https://matplotlib.org/stable/users/explain/text/pgf.html>。

本报告的字体与字号观察直接来自上述PDF字节；起始参数与默认方案属于本轮针对现有工程的设计建议。
