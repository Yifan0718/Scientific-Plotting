# v1.4 新增20篇：字体与TeX取证结论

## 最有根据的判断

本组证据不支持把高质量CS/AI论文图统一为单一无衬线风格，也不支持把图内字体强制设为正文同族。论文使用的字体随图的职责变化：Flamingo方法图使用RobotoMono，LLaVA使用Abadi配CM数学，DINO方法图使用Baskerville，DINOv2数据流程使用STIXTwoText，InstructPix2Pix使用OpenSans窄体，ControlNet使用LinLibertine，ACM图形学论文常将LinBiolinum标签与LinLibertine正文配合。**所有既有字体切换功能都应保留**；改进应是更精确的配置、可验证的导出与最终栏宽检查，而不是删掉风格选项。

这些是所选版本的直接PDF测量，不是对作者原始绘图软件的猜测。每条记录与源PDF SHA256、页面、手工图bbox绑定，详见papers.json/source_identity.json。

## 方法、单位和不能混淆的四件事

1. **只统计实际图区。** 手工依据完整可读图像核定bbox，排除caption、页眉、作者信息与正文；再提取bbox内text spans。全文字体清单不能代表某张图用什么字体。
2. **图内与正文分别测。** 正文在独立、非标题/非caption段落中取样，记录页码和bbox。表中是实际PDF span的有效字号，字符间/行内轻微缩放会使数值在9.86–10.06等附近变化，不能倒推出作者源文件恰好设置了多少TeX pt。
3. **PDF bp不等于TeX pt。** PDF/桌面排版的bp为1/72英寸，TeX pt为1/72.27英寸。因此 `size_tex_pt = size_pdf_bp × 72.27/72`；9.9626 bp在无额外变换时约等于10 TeX pt。这里报告的bbox、宽度与字号一律明确写bp。[TUG长度单位文档](https://tug.org/docs/latex/latex2e-help-texinfo/latex2e.pdf#page=150)
4. **字体、字形、文字语义、源可编辑性不同。** PDF text span提供字体资源和字形位置；Unicode可能缺失/映射错误；文字可能已转为轮廓或整体raster；PDF文字能提取也不能证明原始TikZ/SVG/绘图源可编辑。字族名称中的Bold/Medi/Italic与PDF flags需交叉核对，数学字体的flags不总是完整。

39幅最终图中，8幅普通get_text(dict)没有图内文字span；对全部39幅补查texttrace，SAM2 Fig.2/3分别恢复6/10条匿名Type3标签，剩余6幅仍无可提取文字：整体raster的DINO Fig.1、DINOv2 Fig.1、SimCLR Fig.1、Mip-NeRF360 Fig.3，纯矢量轮廓的Mip-NeRF360 Fig.2，以及SAM2 Fig.1。Type3的实际尺寸可测而家族仍unknown；未恢复的字族和字号均不以正文补猜。LLaVA Fig.1与DreamFusion Fig.3各有2个0 bp/退化隐藏文本span，已经从可见字号统计中排除。

## Fig.1实际尺寸与字族

“宽度”是最终PDF中手工视觉裁剪的原生范围，含少量检查留白；不是源素材MediaBox。下面“字号范围”包含可提取的辅助符号/上标等，不是推荐字号区间；各角色与真实方法图分析见后续条目。

| 论文 | 正文取样：主字族/有效bp | Fig.1原生范围 | Fig.1可测字族 | Fig.1有效bp范围 |
|---|---|---|---|---|
| B01 ALIGN | NimbusRomNo9L-Regu 10.062 | 490.0 bp / 172.9 mm | ArialMT / Arial-BoldMT | 5.600–8.000 |
| B02 BLIP-2 | NimbusRomNo9L-Regu 10.062 | 238.0 bp / 84.0 mm | Helvetica-Bold / HelveticaNeue / Helvetica | 2.814–6.433 |
| B03 Flamingo | NimbusRomNo9L-Regu 10.062 | 398.0 bp / 140.4 mm | NimbusRomNo9L-Regu / NimbusRomNo9L-Medi / CMSY10 | 5.375–9.963 |
| B04 LLaVA | NimbusRomNo9L-Regu 9.933 | 282.0 bp / 99.5 mm | Abadi / CMBX10 / CMTT8 / CMMI10 | 7.302–11.575 |
| B05 InstructBLIP | NimbusRomNo9L-Regu 10.062 | 403.0 bp / 142.2 mm | TimesNewRomanPSMT | 7.524–7.784 |
| B06 DINO | NimbusRomNo9L-Regu 10.062 | 496.0 bp / 175.0 mm | 未知：无可提取图内文字 | 不可测 |
| B07 DINOv2 | LMRoman10-Regular 9.963 | 468.0 bp / 165.1 mm | 未知：无可提取图内文字 | 不可测 |
| B08 iBOT | NimbusRomNo9L-Regu 9.963 | 208.0 bp / 73.4 mm | CMR12 / CMTT12 | 6.778 |
| B09 SimCLR | NimbusRomNo9L-Regu 9.867 | 237.0 bp / 83.6 mm | 未知：无可提取图内文字 | 不可测 |
| B10 MoCo | NimbusRomNo9L-Regu 9.963 | 240.0 bp / 84.7 mm | ArialMT / CMR8 / CMMI12 | 5.850–11.657 |
| B11 Instant-NGP | LinLibertineT 9.056 | 524.0 bp / 184.9 mm | LinBiolinumT / LinLibertineT | 7.970 |
| B12 3D Gaussian Splatting | LinLibertineT 9.055 | 511.0 bp / 180.3 mm | LinBiolinum / LinBiolinumB | 6.041–9.123 |
| B13 Mip-NeRF 360 | NimbusRomNo9L-Regu 9.963 | 238.0 bp / 84.0 mm | NimbusRomNo9L-Regu | 6.974 |
| B14 DreamFusion | NimbusRomNo9L-Regu 10.062 | 563.0 bp / 198.6 mm | NimbusRomNo9L-Regu / CMSY5 | 4.981–6.974 |
| B15 InstructPix2Pix | NimbusRomNo9L-Regu 9.963 | 499.0 bp / 176.0 mm | OpenSans-Italic | 7.341 |
| B16 ControlNet | NimbusRomNo9L-Regu 10.062 | 497.0 bp / 175.3 mm | LinLibertine | 7.388–8.395 |
| B17 Latent Diffusion Models | NimbusRomNo9L-Regu 9.963 | 238.0 bp / 84.0 mm | NimbusRomNo9L-Regu / NimbusRomNo9L-Medi / CMR17 / CMMI12 | 4.891–5.868 |
| B18 SAM 2 | NimbusRomNo9L-Regu 10.062 | 398.0 bp / 140.4 mm | 未知：无可提取图内文字 | 不可测 |
| B19 XMem | CMR10 9.963 | 347.0 bp / 122.4 mm | CMR9 / CMSY9 | 4.328 |
| B20 DragGAN | LinLibertineT 9.056 | 511.0 bp / 180.3 mm | ArialMT | 4.234–6.476 |

## 特别有价值的字体反例与实现含义

### 同一论文可以有合理的角色字体差别

- **Flamingo（B03）**：Fig.1对话样例主要为NimbusRom 5.4–6.0 bp；Fig.3架构主要RobotoMono 7.333 bp，粗体标题6.667 bp。这支持“提示/序列语法可选择等宽、结构标签可另配”的配置，不支持全图无差别等宽。
- **DINO与DINOv2（B06/B07）**：DINO Fig.2为Baskerville，主要8.591 bp；DINOv2 Fig.3为STIXTwoText 8 bp，而正文分别为NimbusRom与LMRoman。两类衬线看起来接近，实测并非同一字族。
- **InstructPix2Pix（B15）**：Fig.1提示语OpenSans-Italic 7.341 bp；Fig.2多种OpenSansCondensed/ SemiCondensed约7.043–8.049 bp。真实窄体字族可提高长指令的版面利用率；不应使用非等比横向压缩伪造窄体。标准graphics包明确说明水平/垂直缩放因子不同时会扭曲文本。[graphics bundle guide §4.3](https://texdoc.org/serve/grfguide.pdf/0#page=9)
- **ControlNet（B16）**：LinLibertine的常规、粗体、粗斜体共同承担模块、标题与变量角色，Fig.2主尺寸约8.304 bp。正文NimbusRom并不等于图字族；“同为serif”不能写成“同字体”。
- **Instant-NGP和3DGS（B11/B12）**：正文LinLibertineT约9 bp，图中LinBiolinum约7–9 bp，并可搭配LibertineMath。推荐保留paper-serif、sans-label和论文数学字体三种角色配置。

### 数学必须看见实际字形，不能只看文本抽取

LLaVA图中Abadi标签与CM数学并存，两段0 bp隐藏Courier串含编码元数据；DreamFusion也有隐藏LaTeXiT内容。iBOT的CambriaMath数学可提取，但部分字符对应符号编码与视觉表达并不直观；LDM方法图仅提取到16个Arial标签span，许多数学字形是轮廓。这些现象说明：

- 公式应从论文符号/方法重新建立TeX表达式，再与图像核对。
- PDF提取只用于审计，不应把提取乱码复制成新图公式。
- 隐藏0 bp文字不得进入最小字号、可读性或有效字符数统计。
- 数学上下标、积分符号、粗体向量可以有合理尺寸层级，不要用一个全局字号强制覆盖全部角色。

### 无文字span并不等于没有文字

Mip-NeRF360 Fig.2有586个矢量绘制项、0个raster图像、0个文字span；实际可见坐标轴、图例与数字，因此可判断文字已轮廓化，但不能还原原始字族字号。SAM2 Fig.1/2/3有284/39/92个矢量绘制项并包含照片；Fig.2/3的标签由底层texttrace恢复为匿名Type3文字，约7.881 bp与6.553/7.489 bp，字体家族仍未知。Fig.1的texttrace也为空。不能把普通span为空直接等同于文字全已转曲，更不能把看起来像Times当作测量。

DINOv2 Fig.1的(a)–(d)、SimCLR Fig.1的所有轴标与方法名，以及Mip-NeRF360 Fig.3的公式文字，都被烘焙在整张图像里。提高截图分辨率只能改善像素可读性，不能恢复可编辑标签或真实字体元数据。

## 最终字号必须在论文尺寸上验收

XMem Fig.1的实际CMR9/CMSY9仅约4.328 bp，Fig.2约4.53–5.87 bp；LDM Fig.1的小指标约4.891 bp。它们说明公开论文确实存在很小的最终文字，不构成新图继续缩小字号的依据。反过来，3DGS Fig.4的省略号约18.17 bp、DragGAN Fig.2的省略号约15.06 bp也不应被统计为主要标签字号。

标准graphics包的 `\resizebox` / `\scalebox` 会缩放内容中的文字，而不是仅改变几何画布。因此，设计尺寸、嵌入尺寸和最终PDF有效字号必须闭环检查。[graphics bundle guide §4.3](https://texdoc.org/serve/grfguide.pdf/0#page=9)

若源图宽度为 `W_design`、插入宽度为 `W_final`，等比缩放时 `s_final = s_design × W_final/W_design`。例如图在170 mm画布上按8 bp绘字，最后插入85 mm单栏，文字会变成4 bp；在源脚本里写“8”不能证明最终图是8 bp。最稳妥的改进是直接在目标栏宽构图，必要时减少信息、改为双栏或拆为总览与详图。

## 对保留全部字体模式的具体建议

保留现有所有mode，并增加记录而不是删改：

| 角色 | 应保留的自由度 | 必须固定的检查 |
|---|---|---|
| 一般图标签 | 论文同族衬线、独立衬线、sans | 真实font family、嵌入/替代状态、最终bp |
| 标题/面板字母 | 同族粗体、常规、独立字号 | 字重真实可用，不以伪粗体代替 |
| 数学 | 论文数学包/引擎、独立数学字体 | 变量一致、上下标正确、缺字与Unicode抽取 |
| 提示/代码/序列 | 普通文本、斜体、等宽可选 | 不把自然语言误当数学、可读换行 |
| 对象/照片/热图 | raster或矢量资产 | 坐标/身份一致、分辨率、色标，不进入字体统计 |

严格TeX路径的职责是让文字、数学与字体配置可控，同时允许照片、法线、mask、柔边高斯等真实图像资产。它不是要求所有像素内容都由TikZ重画，也不是允许把整张方法图烘焙成PNG后称为TeX文字。推荐将对象资产作为底层，边、锚点、标签、图例与公式作为确定性可编辑层。

交付验证至少保留四个结果：目标单栏/双栏嵌入PDF；最终PDF中独立图bbox的字体与字号报告；可读尺寸检查图；与科学语义规格逐项对应的对象状态/箭头检查。字体缺失或轮廓化时明确unknown，不自动替换测量事实；实现可使用显式fallback并在构建报告中记录。

## 逐篇字体决策

### B01 ALIGN

图外正文为NimbusRomNo9L，图内主要为Arial/Arial-Bold，约5.6–8.0 PDF bp；顶部嵌入小图的文字已在栅格中，不能用外围Arial推断其字族。保留正文同族和无衬线两条模式；复刻任务时将查询词与数学变量分开排版。

来源：[实际PDF](https://proceedings.mlr.press/v139/jia21b/jia21b.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B02 BLIP-2

图内Helvetica/HelveticaNeue与粗体Helvetica-Bold约5.629/6.433 bp，正文NimbusRom约10 bp；查询省略号仅2.815 bp，是辅助符号，不宜当常规标签字号模板。雪花是图像元素，不能从PDF文本字族推断。TeX重建保留label与math分离、stage标题粗体，并在最终单栏宽度检查。

来源：[实际PDF](https://proceedings.mlr.press/v202/li23q/li23q.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B03 Flamingo

Fig.1正文式示例文字为NimbusRom，主要约5.4–6.0 bp；Fig.3主要RobotoMono-Regular 7.333 bp、RobotoMono-Bold 6.667 bp。字族在同一论文不同图间也能按用途变化，不能强制全篇图采用同一sans。雪花涉及MS-PMincho等符号资源，重建时使用可移植矢量符号而不依赖缺失字体。

来源：[实际PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/960a172bc7fbf0177ccccbb411a7d800-Paper-Conference.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B04 LLaVA

图内标签Abadi约8.260 bp，数学含CMBX/CMMI/CMTT；正文NimbusRom。两段隐藏Courier 0 bp长编码串已从字体统计剔除，图形无raster图片但不代表所有公式Unicode可逆。严格TeX路线应重排真实变量并验证PDF提取，不以截图或隐藏元数据替代公式。

来源：[实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/6dcf277ea32ce3288914faf369fe6de0-Paper-Conference.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B05 InstructBLIP

Fig.1为TimesNewRomanPSMT约7.52–7.78 bp；Fig.3主标签TimesNewRomanPSMT/BoldMT约6.39–7.86 bp；正文NimbusRom。相近的衬线外观不等于相同字体。字体切换应允许衬线图标签，公式由TeX独立排版，嵌入照片或头像不进入字体统计。

来源：[实际PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/9a6a435e75419a836fe47ab6793623e6-Paper-Conference.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B06 DINO

Fig.1是一张整体raster，没有图内可提取文字，因而无可报告图字族。Fig.2为Baskerville，主标签约8.591 bp，变量另有5.58–10.31 bp；正文NimbusRom。重建可选择论文同族衬线模式，但需声明这是实现选择，不是把Baskerville实测改写为Times。

来源：[实际PDF](https://openaccess.thecvf.com/content/ICCV2021/papers/Caron_Emerging_Properties_in_Self-Supervised_Vision_Transformers_ICCV_2021_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B07 DINOv2

正文LMRoman10约9.963 bp；Fig.3文字为STIXTwoText 8.0 bp。Fig.1连(a)–(d)标签一起栅格化，不能从其衬线外观反推字族字号。严格文字路径应将新图面板字母置于可编辑TeX层，与像素证据层分开。

来源：[实际PDF](https://arxiv.org/pdf/2304.07193v2)；详细font_summary、bbox与正文对照在papers.json。

### B08 iBOT

Fig.1 CMR12/CMTT12约6.778 bp；Fig.3含CambriaMath与TimesNewRoman，常见字号4.72、5.16、7.08 bp等。CambriaMath的PDF文字编码有符号替代，需对照视觉与正文公式；新图若走TeX数学模式，应重新排公式而不复制提取乱码。

来源：[实际PDF](https://arxiv.org/pdf/2111.07832v3)；详细font_summary、bbox与正文对照在papers.json。

### B09 SimCLR

Fig.1为整体raster，字体未知；Fig.2可提取NimbusRom和CM系列，主字号8.966 bp、下标5.978 bp。正文约10 bp。新实现用TeX变量而非普通斜体字符，保留衬线数学路线；不要因Fig.1看似无衬线就把Fig.2也强改sans。

来源：[实际PDF](https://proceedings.mlr.press/v119/chen20j/chen20j.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B10 MoCo

标签ArialMT约5.850/6.826 bp，数学CMR8/CMMI12约7.771/11.657 bp，正文NimbusRom约9.963 bp。文字和数学采用不同字族与尺寸，不能用单一“全局8pt”抹平层级；严谨TeX路线应保留可配置label font与math font。

来源：[实际PDF](https://openaccess.thecvf.com/content_CVPR_2020/papers/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B11 Instant-NGP

正文LinLibertineT约9.056 bp；Fig.1/3的LinBiolinumT、LinLibertineT及LibertineMath多为7.970 bp。主体字族配合ACM文本环境，数学有多种实际字体资源。保留同族衬线与sans标签切换，不能假设“ACM正文衬线→图也必须同族”。

来源：[实际PDF](https://nvlabs.github.io/instant-ngp/assets/mueller2022instant.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B12 3D Gaussian Splatting

正文LinLibertineT约9.055 bp；Fig.1/2/4图字为LinBiolinum系列，约6.04–9.12 bp，省略号符号可达18.17 bp，不应归为正常字号分布。高斯的柔边由多raster对象组成、文字仍可提取。TeX文字层应独立于柔边插图层，保留字体切换。

来源：[实际PDF](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/3d_gaussian_splatting_low.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B13 Mip-NeRF 360

Fig.1两条模型标签NimbusRom约6.974 bp。Fig.2没有可提取文字也没有raster图像，含586矢量绘制项，文字已轮廓化；Fig.3整体raster，字族和字号均未知。正文NimbusRom不能据此补猜图字。严格TeX路线要新建标签/公式层；矢量外观不等于可编辑文字。

来源：[实际PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B14 DreamFusion

Fig.1提示文字NimbusRom约6.974 bp。Fig.3混用CMUSerif、CMUTypewriter与CM数学，常见约5.05 bp，含更小子标签及两段0bp隐藏LaTeXiT编码。需排除隐藏文本再统计。TeX重建将提示语、数学符号、操作标签分三类，保留等宽提示选项，不把公式变成图像文字。

来源：[实际PDF](https://arxiv.org/pdf/2209.14988v1)；详细font_summary、bbox与正文对照在papers.json。

### B15 InstructPix2Pix

Fig.1 OpenSans-Italic约7.341 bp；Fig.2 OpenSansCondensed/ OpenSansSemiCondensed约7.043–8.049 bp，另有较大的省略号。正文NimbusRom。窄体有效容纳指令，但不应靠横向压扁普通字体模拟。严格TeX图应维持提示文本斜体/等宽可选、一般标签和数学分离。

来源：[实际PDF](https://openaccess.thecvf.com/content/CVPR2023/papers/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B16 ControlNet

Fig.1 LinLibertine约7.39–8.40 bp；Fig.2 LinLibertine/LinLibertineB/BI约8.304 bp，下标约5.539 bp；正文NimbusRom。锁图标为图像，数学变量用字体样式体现。新图可以选论文同族或serif label模式，但不得把两种衬线误说成实测同字体。

来源：[实际PDF](https://openaccess.thecvf.com/content/ICCV2023/papers/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B17 Latent Diffusion Models

Fig.1图内指标约4.891 bp、列头约5.868 bp（NimbusRom及CM），Fig.3可提取标签Arial约6.124 bp；部分数学已是轮廓，不能由16个标签span推断全部可编辑。正文NimbusRom。严格TeX重建应重新排Q/K/V与变量；不能把历史小字号当新图的推荐下限。

来源：[实际PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B18 SAM 2

三幅图的普通get_text(dict)均无文字span；补查texttrace后，Fig.2恢复6条匿名Type3标签约7.881 bp，Fig.3恢复10条匿名Type3标签约6.553/7.489 bp，家族及原始粗斜声明仍unknown。Fig.1的trace也为空，文字可能转曲/嵌在图像中，不能测原字族字号。三图分别有284/39/92个矢量绘制项及照片raster。正文NimbusRom约10 bp仅作上下文；新图保留独立文字层，不把普通提取为空直接等同全图栅格或已转曲。

来源：[实际PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/45c1f6a8cbf2da59ebf2c802b4f742cd-Paper-Conference.pdf)；详细font_summary、bbox与正文对照在papers.json。

### B19 XMem

正文CMR10约9.963 bp；Fig.1 CMR9/CMSY9约4.328 bp，Fig.2 CMUSerif/CambriaMath约4.53–5.87 bp。这是原稿最终缩放后的实测尺寸，不是适合新图的下限。严格TeX图按最终宽度布局，必要时拆图而不是继续缩小文字，保留math与serif字体模式。

来源：[实际PDF](https://arxiv.org/pdf/2207.07115v2)；详细font_summary、bbox与正文对照在papers.json。

### B20 DragGAN

正文LinLibertineT约9.056 bp；Fig.1 ArialMT常规6.476 bp，Fig.2 Calibri约6.775/5.270 bp，小上标4.517 bp；另有大省略号。公开PDF字体不等于原始源文件可编辑。新图在TeX层放操作、变量和图例，照片/掩码单独嵌入，所有既有字体模式保持可选。

来源：[实际PDF](https://arxiv.org/pdf/2305.10973v2)；详细font_summary、bbox与正文对照在papers.json。
