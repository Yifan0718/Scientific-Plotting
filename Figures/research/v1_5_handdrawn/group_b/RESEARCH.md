# v1.5 新增研究 B：手绘物件、技术线描与可编辑语义草图

## 结论与适用范围

本组新增 **27 篇独立一手学术论文**，全部完成至少一个相关图页的实际显示、caption/上下文审读及文件字节校验。它们补足的是“怎样把物件画得有结构、让部件能编辑、让动作与空间承载方法含义”的制作证据。最直接的方法图实例包括 StrokeNUWA 的鲨鱼笔画编码、SketchRNN 的乌龟序列表示和 DoodlerGAN 的逐部件生成；其余主要是渲染、抽象、清理与生成输出，不能统一称为完整手绘科学 Fig.1。

手绘风格应进入数据对象、功能部件、动作及空间组织。仅把普通框图的矩形抖动、在框顶贴人物或机器人，不足以完成这一目标。该判断是本研究结合实图作出的设计要求，不冒充某篇论文的人因实验结论。

本报告区分三层：**作者结论/方法说明**来自正文；**实图观察**只描述已显示图形；**迁移规则**是面向论文方法图制作的设计推论。B组不承担手绘风格普遍改善理解或记忆的因果论证。HCI/认知证据由A组单列。

## 12 条可执行规则

### R01 · 先定义对象怎样参与计算，再画物件

**证据边界。** 作者/实图：StrokeNUWA 让鲨鱼本身承担 token 化对象，DoodlerGAN 的局部部件构成生成状态，SketchAgent 的编辑改变角色动作和场景。 依据：[B21](#b21)、[B24](#b24)、[B25](#b25)。

**执行。** 为每个节点写出输入对象、可见动作、输出状态及空间角色；例如筛选不是“滤波器”方框上贴漏斗，而是候选片进入筛面、通过项落入输出容器、排除项移到另一侧。这个场景只有在对应论文确实具有该操作时才采用。

**验收。** 去掉节点名后，读者仍能区分被处理物、操作位置和结果状态；关键学术含义由精确文字补足。

### R02 · 先锁定剪影与语义标志，再增加纹理

**证据边界。** 作者/实图：轮廓方法选择有形状信息的内部线，CLIPasso 保留对象关键特征，向量化与去噪示例显示大结构先于细节。 依据：[B04](#b04)、[B05](#b05)、[B13](#b13)、[B15](#b15)、[B26](#b26)。

**执行。** 为对象列一组必要结构，如开口、镜头、页边、轮轴或连接口；先以单色低细节稿验收这些结构，随后加入少量内部线和材质。

**验收。** 删掉排线后对象仍成立；外轮廓抖动不能替代缺失的部件和连接。

### R03 · 把关系复杂度和笔触自由度分开控制

**证据边界。** 作者结论：CLIPascene 明确分离 fidelity 与 simplicity；实图：风格和笔画预算变化会同时影响内容细节。 依据：[B16](#b16)、[B17](#b17)、[B29](#b29)。

**执行。** 分别设定保留对象/关系的要求、几何贴合程度、笔画数量与笔触外观。先验收结构，再施加统一笔触，不通过随机扭曲整幅图制造手绘感。

**验收。** 风格变换后对象数量、动作方向和端口位置保持一致。

### R04 · 同一对象跨步骤保持身份，状态变化发生在对应部件

**证据边界。** 实图：分层向量形状和顺序草图可以持续编辑；设计推论：这能支持方法图中可追踪的对象身份。 依据：[B11](#b11)、[B14](#b14)、[B23](#b23)、[B25](#b25)。

**执行。** 复用同一对象组，固定关键剪影、色彩和比例；用内容增减、部件动作或明确标记表达计算前后变化。若对象确实发生变形，应说明变化代表的运算。

**验收。** 比较相邻步骤时，无关部件不随绘制随机改变，输入和输出的对应关系可追踪。

### R05 · 分别管理轮廓、结构线、纹理线

**证据边界。** 作者/实图：钢笔插画用不同笔触承担边界、材质与明暗；草图清理会移除构造线而保留结构。 依据：[B01](#b01)、[B02](#b02)、[B07](#b07)、[B09](#b09)、[B10](#b10)。

**执行。** 建立共享的线条样式：外轮廓连续且明确，结构线表达部件，纹理线密度受控。允许局部自然变化，但端帽、连接、粗细层级和曲率习惯需属于同一套风格。

**验收。** 删除重描与漂浮线；相同对象族不同时出现光滑矢量、粗糙铅笔和重黑漫画三种未协调的线条。

### R06 · 排线顺着材质和曲面，空间关系依靠遮挡与接触

**证据边界。** 作者/实图：定向纹理、方向场和参数曲面笔触令排线贴合形体；帽檐阴影与部件边界体现深度。 依据：[B02](#b02)、[B03](#b03)、[B07](#b07)、[B28](#b28)。

**执行。** 先确定前后和接触，再按表面方向布置排线；纹理在边界停止，局部阴影说明容纳、悬空或接触，不盖住功能开口和箭头端点。

**验收。** 对象的前后关系无需靠背景方框才能辨认；排线不会跨到另一个语义物件。

### R07 · 用一致的中间明度填色保留轮廓对比

**证据边界。** 作者结论：Gooch 技术插画模型为边缘和高光保留亮度范围；实图：生成系统的不同风格与色板并非自然统一。 依据：[B08](#b08)、[B19](#b19)、[B20](#b20)、[B22](#b22)。

**执行。** 全图共享有限的填色与轮廓规则；颜色首先指向对象类别或状态，再考虑装饰。深色区域避免覆盖小端口和必要内部结构。

**验收。** 灰度和最终尺寸下仍能辨认关键边界；同类对象不会无理由改变色义。

### R08 · SVG 必须具有对象和部件层级

**证据边界。** 作者/实图：可微栅格化保证路径可优化，语义分解才使前景对象能独立编辑；两者不是同一个性质。 依据：[B11](#b11)、[B12](#b12)、[B13](#b13)、[B19](#b19)、[B22](#b22)。

**执行。** 每个对象建立命名组，组内区分轮廓、功能部件、内容、阴影和端口；连接线与精确文字独立。保留坐标与锚点，使对象移动后连接可重新定位。

**验收。** 能单独移动一个对象、改一个部件颜色并更新连接，其他对象不会碎裂；路径数量本身不是编辑质量指标。

### R09 · 连接接到实际作用点，接触与净空都有语义

**证据边界。** 实图：部件通道避免错误连接，笔画/编码对照保持局部对应。局部端口与光学净空是本研究设计推论，不是这些作者给出的箭头实验结论。 依据：[B21](#b21)、[B23](#b23)、[B24](#b24)、[B28](#b28)。

**执行。** 箭头从输入对象或功能部件起，到目标入口/结果状态止；给箭头尖端、对象轮廓和标签留出可见间隙。应接触的工具必须接触，不应接触的线不得看似相连。

**验收。** 逐条确认起点、终点、方向、所属对象和中途交叉；以最终渲染的视觉间隙判断，不能只看几何 bounding box。

### R10 · 文字、数字、公式保持精确排版层

**证据边界。** 作者说明：SVGDreamer Fig.6 明确写出字形由人工添加；实图：方法图的物件与标准文字/编码层可以共存。 依据：[B19](#b19)、[B21](#b21)、[B23](#b23)、[B25](#b25)。

**执行。** 科学名称、变量、单位、数组形状与公式使用可编辑准确文本；让手绘发生在对象、动作及空间，不把科学字符交给纹理式笔画模拟。

**验收。** 文字能搜索/编辑并与正文术语逐项对应；物件上的短符号也按真实数据定义核对。

### R11 · 在实际使用尺寸重设细节，避免非等比压缩

**证据边界。** 实图：早期钢笔渲染随尺度改变细节；NeuralSVG 比较原生长宽比与直接挤压，笔画预算图展示额外细节的变化。 依据：[B01](#b01)、[B17](#b17)、[B22](#b22)、[B29](#b29)。

**执行。** 在目标论文栏宽或版面尺寸渲染后，删去消失、粘连或竞争的细线；必要时重画构图。尺寸来自目标文稿与内容，不设通用节点数、统一毫米下限或固定笔画预算。

**验收。** 检查小部件、内孔、箭头尖端、相邻轮廓和标签的光学净空；放大可见但实际尺寸不可见的细节不算通过。

### R12 · 以语义和拓扑验收生成草案，再验收风格

**证据边界。** 实图/作者上下文：清理保留结构，生成结果可能在部件与关系上不同，部件通道影响连接。以下是制作验收流程的设计推论。 依据：[B09](#b09)、[B10](#b10)、[B18](#b18)、[B20](#b20)、[B24](#b24)、[B26](#b26)。

**执行。** 为每个物件核对对象类别、必要部件、部件连接、动作、输入输出状态及相对位置；然后做统一线条、填色和清理。生成方式或文件格式不替代这份语义核对。

**验收。** 修复会改变论文含义的缺件、错接、对象增减和反向箭头；只增加机器人表情或矩形抖动不能使原有框图通过“物件承担计算”验收。

## 文献与图证索引

页码均为所检 PDF 从 1 开始计数；不混用期刊印刷页。每篇的确切版本、哈希、显示时间与本地核查路径在 `catalogue.json` 和 `view_log.json`。

| ID | 文献 | 年份 / 发表场所 | 实际审读的主要图 | 图证角色 |
|---|---|---|---|---|
| B01 | [Computer-Generated Pen-and-Ink Illustration](https://grail.cs.washington.edu/projects/cg-illus/) | 1994 · SIGGRAPH 1994 | p3 Fig.1；p5 Fig.3 | rendering_output_comparison |
| B02 | [Orientable Textures for Image-Based Pen-and-Ink Illustration](https://cs.brown.edu/people/jhughes/papers/Salisbury-OTF-1997/main.htm) | 1997 · SIGGRAPH 1997 | p2 Fig.3 | rendering_process_and_output |
| B03 | [Real-Time Hatching](https://hhoppe.com/proj/hatching/) | 2001 · SIGGRAPH 2001 | p1 Fig.1 | rendering_output_gallery |
| B04 | [Suggestive Contours for Conveying Shape](https://gfx.cs.princeton.edu/pubs/DeCarlo_2003_SCF/) | 2003 · ACM Transactions on Graphics 22(3), SIGGRAPH 2003 | p1 Fig.1 | rendering_output_comparison |
| B05 | [Apparent Ridges for Line Drawing](https://people.csail.mit.edu/tjudd/apparentridges.html) | 2007 · ACM Transactions on Graphics 26(3), SIGGRAPH 2007 | p1 Fig.1 | rendering_output_comparison |
| B07 | [Illustrating Smooth Surfaces](https://mrl.cs.nyu.edu/publications/illustrating-smooth/) | 2000 · SIGGRAPH 2000 | p1 Fig.1 | rendering_output_gallery |
| B08 | [A Non-Photorealistic Lighting Model For Automatic Technical Illustration](https://users.cs.northwestern.edu/~ago820/SIG98/abstract.html) | 1998 · SIGGRAPH 1998 | p5 Fig.3–8 | technical_rendering_comparison |
| B09 | [Learning to Simplify: Fully Convolutional Networks for Rough Sketch Cleanup](https://esslab.jp/~ess/en/research/sketch/) | 2016 · ACM Transactions on Graphics 35(4), SIGGRAPH 2016 | p1 Fig.1 | sketch_cleanup_comparison |
| B10 | [Mastering Sketching: Adversarial Augmentation for Structured Prediction](https://esslab.jp/~ess/publications/) | 2018 · ACM Transactions on Graphics 37(1), article 11 | p1 Fig.1 | sketch_cleanup_comparison |
| B11 | [DeepSVG: A Hierarchical Generative Network for Vector Graphics Animation](https://papers.nips.cc/paper_files/paper/2020/hash/bcf9d6bd14a2095866ce8c950b702341-Abstract.html) | 2020 · NeurIPS 2020 | p1 Fig.1 | vector_generation_and_interpolation |
| B12 | [Differentiable Vector Graphics Rasterization for Editing and Learning](https://people.csail.mit.edu/tzumao/diffvg/) | 2020 · ACM Transactions on Graphics 39(6), SIGGRAPH Asia 2020 | p1 Fig.1 | method_capability_gallery |
| B13 | [Towards Layer-wise Image Vectorization](https://openaccess.thecvf.com/content/CVPR2022/html/Ma_Towards_Layer-Wise_Image_Vectorization_CVPR_2022_paper.html) | 2022 · CVPR 2022 | p1 Fig.1 | vectorization_progression |
| B14 | [Im2Vec: Synthesizing Vector Graphics without Vector Supervision](https://arxiv.org/abs/2102.02798) | 2021 · CVPR 2021 | p1 Fig.1 | vector_generation_and_interpolation |
| B15 | [CLIPasso: Semantically-Aware Object Sketching](https://clipasso.github.io/clipasso/) | 2022 · ACM Transactions on Graphics 41(4), SIGGRAPH 2022 | p1 Fig.1 | semantic_sketch_abstraction |
| B16 | [CLIPascene: Scene Sketching with Different Types and Levels of Abstraction](https://openaccess.thecvf.com/content/ICCV2023/html/Vinker_CLIPascene_Scene_Sketching_with_Different_Types_and_Levels_of_Abstraction_ICCV_2023_paper.html) | 2023 · ICCV 2023 | p1 Fig.1；p3 Fig.6 | scene_sketch_abstraction, post_editing_demonstration |
| B17 | [DiffSketcher: Text Guided Vector Sketch Synthesis through Latent Diffusion Models](https://papers.nips.cc/paper_files/paper/2023/hash/333e67fc4728f147d31608db3ca78e09-Abstract-Conference.html) | 2023 · NeurIPS 2023 | p1 Fig.1 | text_to_sketch_and_optimization |
| B18 | [VectorFusion: Text-to-SVG by Abstracting Pixel-Based Diffusion Models](https://arxiv.org/abs/2211.11319) | 2023 · CVPR 2023 | p1 Fig.1 | text_to_vector_comparison |
| B19 | [SVGDreamer: Text Guided SVG Generation with Diffusion Model](https://openaccess.thecvf.com/content/CVPR2024/html/Xing_SVGDreamer_Text_Guided_SVG_Generation_with_Diffusion_Model_CVPR_2024_paper.html) | 2024 · CVPR 2024 | p3 Fig.1；p8 Fig.6 | vector_style_gallery, semantic_vector_decomposition_comparison |
| B20 | [IconShop: Text-Guided Vector Icon Synthesis with Autoregressive Transformers](https://arxiv.org/abs/2304.14400) | 2023 · ACM Transactions on Graphics, SIGGRAPH Asia 2023 | p1 Fig.1 | text_to_icon_output_gallery |
| B21 | [StrokeNUWA—Tokenizing Strokes for Vector Graphic Synthesis](https://proceedings.mlr.press/v235/tang24h.html) | 2024 · ICML 2024, Proceedings of Machine Learning Research 235 | p1 Fig.1 | object_bearing_method_comparison |
| B22 | [NeuralSVG: An Implicit Representation for Text-to-Vector Generation](https://openaccess.thecvf.com/content/ICCV2025/html/Polaczek_NeuralSVG_An_Implicit_Representation_for_Text-to-Vector_Generation_ICCV_2025_paper.html) | 2025 · ICCV 2025 | p1 Fig.1；p8 Fig.11–13 | editable_vector_output_and_layers, generation_control_comparison |
| B23 | [A Neural Representation of Sketch Drawings](https://research.google/pubs/a-neural-representation-of-sketch-drawings/) | 2018 · ICLR 2018 | p1 Fig.1；p4 Fig.4 | sketch_generation_latent_space, stroke_representation_explanation |
| B24 | [Creative Sketch Generation](https://arxiv.org/abs/2011.10039) | 2021 · ICLR 2021 | p5 Fig.3 | part_based_generation_method |
| B25 | [SketchAgent: Language-Driven Sequential Sketch Generation](https://sketch-agent.csail.mit.edu/) | 2025 · CVPR 2025 | p1 Fig.1 | sequential_sketch_capability_gallery |
| B26 | [SwiftSketch: A Diffusion Model for Image-to-Vector Sketch Generation](https://swiftsketch.github.io/) | 2025 · SIGGRAPH 2025 Conference Papers, article 82 | p1 Fig.1 | vector_denoising_process_and_output |
| B28 | [Rendering Parametric Surfaces in Pen and Ink](https://doi.org/10.1145/237170.237287) | 1996 · SIGGRAPH 1996 | p8 Fig.8 | parametric_surface_rendering_output |
| B29 | [CLIPDraw: Exploring Text-to-Drawing Synthesis through Language-Image Encoders](https://proceedings.neurips.cc/paper_files/paper/2022/hash/21f76686538a5f06dc431efea5f475f5-Abstract-Conference.html) | 2022 · NeurIPS 2022 | p3 Fig.2–3；p7 Fig.6–7 | method_diagram_and_optimization_output, style_and_stroke_budget_comparison |

## 逐篇审读与迁移

<a id="b01"></a>
### B01 · Computer-Generated Pen-and-Ink Illustration

**文献。** Georges Winkenbach; David H. Salesin（1994），SIGGRAPH 1994。 DOI: [10.1145/192161.192184](https://doi.org/10.1145/192161.192184)。

**实际版本。** University of Washington technical report TR 94-01-08b, 23 June 1994, 11 PDF pages; inspected UC Davis university-course mirror. Figure/page references belong to this report, not the 10-page proceedings layout. [所检 PDF 来源](https://www.cs.ucdavis.edu/~ma/SIGGRAPH02/course23/notes/papers/Winkenbach.pdf)。

**图与上下文。** p3 Fig.1：Two wooden doors compare regular and exaggerated waviness of material strokes.（rendering_output_comparison）；p5 Fig.3：Brick texture is drawn at three scales with scale-dependent detail.（rendering_output_comparison）。

**作者说明。** 作者把笔触纹理用于同时控制明暗与材质，并讨论随图像比例选择不同细节、用轮廓强调遮挡和阴影。

**实图观察。** 门板轮廓和木纹不是同一类线：内部纹理可变化，但物件边界仍可辨。砖墙随显示尺度改变内部线条密度，并非把同一组笔画整体缩放。

**迁移推论。** 为数据卡片、仪器、文件堆分别定义轮廓、结构线、材质线；定稿尺寸缩小后重新删减纹理，不按固定笔画数或单一毫米阈值执行。

**边界。** 这是渲染方法及样例；图中材质变化不能证明某种手绘风格提高论文理解。

<a id="b02"></a>
### B02 · Orientable Textures for Image-Based Pen-and-Ink Illustration

**文献。** Michael P. Salisbury; Michael T. Wong; John F. Hughes; David H. Salesin（1997），SIGGRAPH 1997。 DOI: [10.1145/258734.258890](https://doi.org/10.1145/258734.258890)。

**实际版本。** Author-hosted six-page SIGGRAPH 1997 paper at Brown University. [所检 PDF 来源](https://cs.brown.edu/people/jhughes/papers/Salisbury-OTF-1997/paper.pdf)。

**图与上下文。** p2 Fig.3：A paintbrush illustration progresses through orientation/texture specification to a pen-and-ink result.（rendering_process_and_output）。

**作者说明。** 作者提出可定向纹理，使插画笔触的方向可由方向场控制。

**实图观察。** 刷毛、金属箍和圆柱手柄使用不同方向的线条；方向随物件部件与表面改变，而不是全图统一斜纹。

**迁移推论。** 让线条方向服务于功能结构：流入管道沿轴线、卷轴沿卷曲面、容器沿曲面；不同部件先分区再排线，箭头通道不铺背景纹理。

**边界。** 这里直接支撑表面方向与笔触的关系；把它应用到计算流程物件是设计推论。

<a id="b03"></a>
### B03 · Real-Time Hatching

**文献。** Emil Praun; Hugues Hoppe; Matthew Webb; Adam Finkelstein（2001），SIGGRAPH 2001。 DOI: [10.1145/383259.383328](https://doi.org/10.1145/383259.383328)。

**实际版本。** Author-hosted six-page SIGGRAPH 2001 paper from Hugues Hoppe; DOI metadata and author project identify the work. [所检 PDF 来源](https://hhoppe.com/hatching.pdf)。

**图与上下文。** p1 Fig.1：A creature and an open shell illustrate real-time hatching.（rendering_output_gallery）。

**作者说明。** 作者以 tonal art maps 支持随色调与尺度变化仍保持连贯的排线渲染。

**实图观察。** 排线在壳面和躯体曲面上形成有方向的阴影；亮面留白，外轮廓仍独立于排线。

**迁移推论。** 科学物件用有限的阴影层级表达体积，留出亮区；同一实体在相邻计算阶段保持相同排线方向与密度规则，避免纹理跳变被误读为状态变化。

**边界。** 动态渲染的一致性结论不能直接替换静态论文图的阅读测试。

<a id="b04"></a>
### B04 · Suggestive Contours for Conveying Shape

**文献。** Doug DeCarlo; Adam Finkelstein; Szymon Rusinkiewicz; Anthony Santella（2003），ACM Transactions on Graphics 22(3), SIGGRAPH 2003。 DOI: [10.1145/882262.882354](https://doi.org/10.1145/882262.882354)。

**实际版本。** Author-hosted eight-page SIGGRAPH 2003 paper at Princeton. [所检 PDF 来源](https://gfx.cs.princeton.edu/pubs/DeCarlo_2003_SCF/DeCarlo2003.pdf)。

**图与上下文。** p1 Fig.1：A bust is shown with contours and with additional suggestive contours.（rendering_output_comparison）。

**作者说明。** 作者用在邻近视点可能成为轮廓的曲线，补充单纯外轮廓对三维形状表达的不足。

**实图观察。** 只有轮廓时脸部内部结构很少；增加少量眼窝、鼻面和下颌附近的结构线后，形体关系更完整。

**迁移推论。** 简笔物件保留身份所需内部结构，例如书页开口、传感器镜头、筛网孔口；不要把“简洁”机械等同于只画外轮廓。

**边界。** 分析对象为算法对照图，不是用户识别率实验；“更完整”指可见形状信息。

<a id="b05"></a>
### B05 · Apparent Ridges for Line Drawing

**文献。** Tilke Judd; Frédo Durand; Edward Adelson（2007），ACM Transactions on Graphics 26(3), SIGGRAPH 2007。 DOI: [10.1145/1276377.1276401](https://doi.org/10.1145/1276377.1276401)。

**实际版本。** Author-hosted SIGGRAPH 2007 paper from MIT CSAIL. [所检 PDF 来源](https://people.csail.mit.edu/tjudd/apparentLines.pdf)。

**图与上下文。** p1 Fig.1：A shaded head is compared with contours, suggestive contours, ridges/valleys and apparent ridges.（rendering_output_comparison）。

**作者说明。** 作者定义依赖视点的 apparent ridges，以屏幕中呈现的表面法线变化确定线条。

**实图观察。** 不同线集对鼻梁、眼部与脸颊的表达明显不同；多线不自动等于有效结构，视点改变哪些线有解释价值。

**迁移推论。** 先选能展示输入口、加工部位和输出口的物件视角，再选结构线；相同部件避免因视角随意改变而失去对应关系。

**边界。** 轮廓算法用于三维表面，不能声称自动解决流程箭头或文字布局。

<a id="b07"></a>
### B07 · Illustrating Smooth Surfaces

**文献。** Aaron Hertzmann; Denis Zorin（2000），SIGGRAPH 2000。 DOI: [10.1145/344779.345074](https://doi.org/10.1145/344779.345074)。

**实际版本。** Author-hosted ten-page SIGGRAPH 2000 paper at NYU. [所检 PDF 来源](https://mrl.cs.nyu.edu/publications/illustrating-smooth/hertzmann-zorin.pdf)。

**图与上下文。** p1 Fig.1：A Cupid model is illustrated at whole-body and head scales.（rendering_output_gallery）。

**作者说明。** 作者研究光滑表面的轮廓提取与遵循曲面方向场的排线。

**实图观察。** 人物面部和躯干的短线顺着局部曲面；轮廓较连续，亮部仍有大面积留白。

**迁移推论。** 弯管、胶囊、柔性膜和球体以少数顺形线表达曲面；给信息连接和标签留下真正的空白，不将所有空白补成纹理。

**边界。** 这里是表面描绘方法样例；留白对流程阅读的迁移属于设计判断。

<a id="b08"></a>
### B08 · A Non-Photorealistic Lighting Model For Automatic Technical Illustration

**文献。** Amy Gooch; Bruce Gooch; Peter Shirley; Elaine Cohen（1998），SIGGRAPH 1998。 DOI: [10.1145/280814.280950](https://doi.org/10.1145/280814.280950)。

**实际版本。** Author-hosted SIGGRAPH 1998 six-page PDF at Northwestern. [所检 PDF 来源](https://users.cs.northwestern.edu/~ago820/SIG98/gooch98.pdf)。

**图与上下文。** p5 Fig.3–8：A mechanical claw-like model compares diffuse, edge/highlight, Phong and cool/warm tone renderings.（technical_rendering_comparison）。

**作者说明。** 作者让色调变化承担形状表达，并为边缘线与高光保留亮度范围，服务于技术插画。

**实图观察。** 暖冷中间色能与暗轮廓和亮高光同时存在；机械部件的爪、接头和遮挡边界没有被大块深阴影吞没。

**迁移推论。** 用浅至中等明度填色承载部件身份，深色留给轮廓和必要结构，白色留作净空/高光；避免全图深填充迫使连接和文字争抢对比。

**边界。** p1 Fig.1 是作者引用的 Susan Ashurst 彩铅大蒜插画，已看但不作为算法结果；核心证据选 p5。该论文并不规定唯一配色。

<a id="b09"></a>
### B09 · Learning to Simplify: Fully Convolutional Networks for Rough Sketch Cleanup

**文献。** Edgar Simo-Serra; Satoshi Iizuka; Kazuma Sasaki; Hiroshi Ishikawa（2016），ACM Transactions on Graphics 35(4), SIGGRAPH 2016。 DOI: [10.1145/2897824.2925972](https://doi.org/10.1145/2897824.2925972)。

**实际版本。** Author-hosted SIGGRAPH 2016 paper from ESSLab. [所检 PDF 来源](https://esslab.jp/~ess/publications/SimoSerraSIGGRAPH2016.pdf)。

**图与上下文。** p1 Fig.1：Paired rough and cleaned drawings include a street scene and a girl with a horse.（sketch_cleanup_comparison）。

**作者说明。** 作者学习把粗略草图清理成简化线稿，去除重复和辅助笔触。

**实图观察。** 清理后人物姿态、马与场景关系保留，构造线与模糊重描减少；完成后的手绘线稿并不依赖每条边界抖动。

**迁移推论。** 把手绘过程中的搜索线和最终表达线分开：保留对象姿态及关键结构，删除无语义重描、漂浮短线与无意交叉。

**边界。** 网络本身产生可供后续矢量化的栅格线稿；不能把该论文写成直接输出语义 SVG 分组。

<a id="b10"></a>
### B10 · Mastering Sketching: Adversarial Augmentation for Structured Prediction

**文献。** Edgar Simo-Serra; Satoshi Iizuka; Hiroshi Ishikawa（2018），ACM Transactions on Graphics 37(1), article 11。 DOI: [10.1145/3132703](https://doi.org/10.1145/3132703)。

**实际版本。** Author-hosted 13-page manuscript; footer contains placeholder DOI/volume information. Formal title, authors, year and venue are verified against the author publication page and publisher-deposited Crossref metadata. [所检 PDF 来源](https://esslab.jp/~ess/publications/SimoSerraTOG2018.pdf)。

**图与上下文。** p1 Fig.1：An input character sketch is compared with the earlier simplification method and this method.（sketch_cleanup_comparison）。

**作者说明。** 作者以对抗式数据扩增改进结构化预测，并用于草图简化。

**实图观察。** 人物的脸、手与躯干连接比基线更连贯；清理目标不仅是变黑变细，还涉及保留跨局部的结构关系。

**迁移推论。** 清理手绘计算物件时检查端口、把手、管线和支架的连续性；局部笔画漂亮不能代替完整部件连接。

**边界。** 这张比较图展示具体输出，不能据此概括所有领域的正确率；PDF 页脚的虚拟 DOI 不应进入参考文献。

<a id="b11"></a>
### B11 · DeepSVG: A Hierarchical Generative Network for Vector Graphics Animation

**文献。** Alexandre Carlier; Martin Danelljan; Alexandre Alahi; Radu Timofte（2020），NeurIPS 2020。 arXiv: [2007.11301](https://arxiv.org/abs/2007.11301)。

**实际版本。** Official NeurIPS 2020 proceedings PDF. [所检 PDF 来源](https://papers.nips.cc/paper_files/paper/2020/file/bcf9d6bd14a2095866ce8c950b702341-Paper.pdf)。

**图与上下文。** p1 Fig.1：Rows interpolate between multi-part vector icons.（vector_generation_and_interpolation）。

**作者说明。** 作者以分层表示处理向量图形及其生成/插值。

**实图观察。** 图标在变化过程中仍由不同颜色的路径与形状组成；多部件对象可以作为可编辑结构处理。

**迁移推论。** 制作阶段复用对象组和部件路径；一条计算链中只改变与状态相关的部件，保留对象身份。插值动画可用于探索形变，但不能把任意形变解释成计算因果。

**边界。** 展示的是平面矢量图标及插值，不能列作手绘科学流程图或理解效果证据。

<a id="b12"></a>
### B12 · Differentiable Vector Graphics Rasterization for Editing and Learning

**文献。** Tzu-Mao Li; Michal Lukáč; Michaël Gharbi; Jonathan Ragan-Kelley（2020），ACM Transactions on Graphics 39(6), SIGGRAPH Asia 2020。 DOI: [10.1145/3414685.3417871](https://doi.org/10.1145/3414685.3417871)。

**实际版本。** Author-hosted SIGGRAPH Asia 2020 paper from MIT CSAIL. [所检 PDF 来源](https://people.csail.mit.edu/tzumao/diffvg/diffvg.pdf)。

**图与上下文。** p1 Fig.1：Examples cover vector sculpting, painterly rendering, image vectorization, seam carving and generative modeling.（method_capability_gallery）。

**作者说明。** 作者提出可微矢量图形栅格化，使矢量参数可以通过栅格图像上的目标函数优化。

**实图观察。** 同一底层矢量工具能产生绘画、轮廓、图像重建等不同风格；“可微/矢量”本身不决定语义对象是否分组清楚。

**迁移推论。** 将几何路径保留为可编辑资产，同时另建对象/部件语义分组；不要因输出扩展名是 SVG 就视为已满足论文图的编辑与连接需求。

**边界。** 图集展示工具能力，没有证明自动生成的路径具有科学对象层级或因果正确性。

<a id="b13"></a>
### B13 · Towards Layer-wise Image Vectorization

**文献。** Xu Ma; Yuqian Zhou; Xingqian Xu; Bin Sun; Valerii Filev; Nikita Orlov; Yun Fu; Humphrey Shi（2022），CVPR 2022。 arXiv: [2206.04655](https://arxiv.org/abs/2206.04655)。

**实际版本。** Official CVPR 2022 open-access proceedings PDF. [所检 PDF 来源](https://openaccess.thecvf.com/content/CVPR2022/papers/Ma_Towards_Layer-Wise_Image_Vectorization_CVPR_2022_paper.pdf)。

**图与上下文。** p1 Fig.1：An illustration and an architectural photo are reconstructed progressively with more paths.（vectorization_progression）。

**作者说明。** 作者按层进行由粗到细的图像矢量化，用有限路径逐步逼近图像。

**实图观察。** 少量路径先形成大色块/剪影，随后路径增加才补足细节；不同图像的路径预算明显不同。

**迁移推论。** 先验收科学物件的大形状、功能分区及遮挡，再增加结构细节；不要先用大量碎片重建纹理，最后才尝试整理对象语义。

**边界。** 论文的重建层不必等同于有意义的对象部件层；科学插画还需要人为建立语义层级。

<a id="b14"></a>
### B14 · Im2Vec: Synthesizing Vector Graphics without Vector Supervision

**文献。** Pradyumna Reddy; Michaël Gharbi; Michal Lukáč; Niloy J. Mitra（2021），CVPR 2021。 arXiv: [2102.02798](https://arxiv.org/abs/2102.02798)。

**实际版本。** arXiv:2102.02798v1, 4 February 2021, 11 PDF pages; formal venue CVPR 2021. [所检 PDF 来源](https://arxiv.org/pdf/2102.02798v1)。

**图与上下文。** p1 Fig.1：Reconstruction, generation and interpolation examples include a grill, digits and emoji.（vector_generation_and_interpolation）。

**作者说明。** 作者从栅格图像学习显式矢量图形而无需矢量监督。

**实图观察。** 小图标依靠部件形状、叠放与填色共同成立，轮廓之外的少数内部部件仍承担识别作用。

**迁移推论。** 把容器、内部数据、控制部件拆成可单独选择的路径；操作只改变有关部件，不通过重绘整个对象引入无关差异。

**边界。** 这些是矢量生成样例，不是手绘线条风格评价，也未证明科学术语的正确生成。

<a id="b15"></a>
### B15 · CLIPasso: Semantically-Aware Object Sketching

**文献。** Yael Vinker; Ehsan Pajouheshgar; Jessica Y. Bo; Roman Christian Bachmann; Amit Haim Bermano; Daniel Cohen-Or; Amir Zamir; Ariel Shamir（2022），ACM Transactions on Graphics 41(4), SIGGRAPH 2022。 DOI: [10.1145/3528223.3530068](https://doi.org/10.1145/3528223.3530068)。 arXiv: [2202.05822](https://arxiv.org/abs/2202.05822)。

**实际版本。** arXiv:2202.05822v1, 11 February 2022, 34 PDF pages including supplementary material; formal paper is SIGGRAPH 2022. [所检 PDF 来源](https://arxiv.org/pdf/2202.05822v1)。

**图与上下文。** p1 Fig.1：Flamingo and horse sketches become progressively sparser while retaining key form; further object examples accompany them.（semantic_sketch_abstraction）。

**作者说明。** 作者以语义与几何约束将物件照片转为不同抽象程度的 Bézier 笔画草图。

**实图观察。** 火烈鸟的颈/腿和奔马的姿态在笔画减少后仍被保留；删除不是均匀擦除边缘，而是保留能指示对象身份与姿态的特征。

**迁移推论。** 为每类计算物件列出必保留的语义标志：检索器的查询入口、筛选器的孔隙、文档的页边与选中内容；先保证标志，后决定纹理预算。

**边界。** 识别自然物件的样例不能自动推出任意抽象计算操作都可由一个图标解释；操作含义仍需明示。

<a id="b16"></a>
### B16 · CLIPascene: Scene Sketching with Different Types and Levels of Abstraction

**文献。** Yael Vinker; Yuval Alaluf; Daniel Cohen-Or; Ariel Shamir（2023），ICCV 2023。 arXiv: [2211.17256](https://arxiv.org/abs/2211.17256)。

**实际版本。** Official ICCV 2023 open-access proceedings PDF; ICCV is the canonical venue, not CVPR. [所检 PDF 来源](https://openaccess.thecvf.com/content/ICCV2023/papers/Vinker_CLIPascene_Scene_Sketching_with_Different_Types_and_Levels_of_Abstraction_ICCV_2023_paper.pdf)。

**图与上下文。** p1 Fig.1：Scene examples accompany a grid that varies fidelity and simplicity along separate axes.（scene_sketch_abstraction）；p3 Fig.6：A dancer scene is restyled with brush strokes in Adobe Illustrator.（post_editing_demonstration）。

**作者说明。** 作者将场景草图的抽象拆成 fidelity 与 simplicity 两个控制，并输出可进一步编辑的矢量笔画。

**实图观察。** 同样的场景关系可有稀疏或密集、精确或自由的不同版本；p3 的笔触风格编辑作为后续操作出现。

**迁移推论。** 分开决定“保留多少对象/关系”和“线条多自由”：先锁定语义空间关系，再套用统一笔触；不要用更抖或更稀疏代替关系设计。

**边界。** 场景抽象和后期风格化是不同操作；论文未给所有论文图一个固定笔画数或尺寸。

<a id="b17"></a>
### B17 · DiffSketcher: Text Guided Vector Sketch Synthesis through Latent Diffusion Models

**文献。** Ximing Xing; Chuang Wang; Haitao Zhou; Jing Zhang; Qian Yu; Dong Xu（2023），NeurIPS 2023。 arXiv: [2306.14685](https://arxiv.org/abs/2306.14685)。

**实际版本。** Official NeurIPS 2023 conference PDF. [所检 PDF 来源](https://papers.nips.cc/paper_files/paper/2023/file/333e67fc4728f147d31608db3ca78e09-Paper-Conference.pdf)。

**图与上下文。** p1 Fig.1：Prompt-driven sketches use different abstraction levels; a parrot sketch develops across optimization iterations.（text_to_sketch_and_optimization）。

**作者说明。** 作者用潜在扩散模型引导文本到矢量草图生成，通过优化笔画得到抽象输出。

**实图观察。** 对象由连续的曲线逐步成形，不同笔画预算改变内部细节；轻细线在整页缩略显示时接近消失。

**迁移推论。** 生成式工具适合提出语义物件草案；交付前在真实尺寸检查关键短线是否消失，并把科学文字、符号和数值另置于精确排版层。

**边界。** 样例体现对象生成，不证明精确文字生成或科研叙事的因果正确性。

<a id="b18"></a>
### B18 · VectorFusion: Text-to-SVG by Abstracting Pixel-Based Diffusion Models

**文献。** Ajay Jain; Amber Xie; Pieter Abbeel（2023），CVPR 2023。 arXiv: [2211.11319](https://arxiv.org/abs/2211.11319)。

**实际版本。** arXiv:2211.11319v1, 21 November 2022, 13 PDF pages; formal venue CVPR 2023. [所检 PDF 来源](https://arxiv.org/pdf/2211.11319v1)。

**图与上下文。** p1 Fig.1：Prompt columns compare raster diffusion, vectorization, fine-tuned vector generation and generation from scratch.（text_to_vector_comparison）。

**作者说明。** 作者借助像素扩散模型的知识生成 SVG，并比较不同初始化/优化方案。

**实图观察。** “马在红车旁”“狐狸拉大提琴”等提示涉及多个语义部件及关系，输出之间的形状与细节并不完全一致。

**迁移推论。** 将对象、动作、工具、相对位置分别列为验收项；生成结果只有同时满足这些项才能进入科学流程图，不能只检查整体像不像提示词。

**边界。** 图集是文本到矢量生成的比较；本次没有把每个输出判为关系正确，也未把图标本身称作手绘方法图。

<a id="b19"></a>
### B19 · SVGDreamer: Text Guided SVG Generation with Diffusion Model

**文献。** Ximing Xing; Haitao Zhou; Chuang Wang; Jing Zhang; Dong Xu; Qian Yu（2024），CVPR 2024。 arXiv: [2312.16476](https://arxiv.org/abs/2312.16476)。

**实际版本。** Official CVPR 2024 open-access proceedings PDF; selected Fig.1 occurs on PDF page 3, not PDF page 1. [所检 PDF 来源](https://openaccess.thecvf.com/content/CVPR2024/papers/Xing_SVGDreamer_Text_Guided_SVG_Generation_with_Diffusion_Model_CVPR_2024_paper.pdf)。

**图与上下文。** p3 Fig.1：A gallery spans iconography, pixel art, low-poly, painting, sketch and ink styles.（vector_style_gallery）；p8 Fig.6：Semantic image vectorization separates background, foreground assets and added glyphs; a LIVE example is shown as accumulated path layers.（semantic_vector_decomposition_comparison）。

**作者说明。** 作者提出面向语义的图像矢量化分解以提高编辑性；Fig.6 说明示例中的字形由人工添加。

**实图观察。** Fig.6 可以把宇航员、背景和另一个前景对象独立展示；仅按层累积路径的对照并不呈现同样清楚的对象分离。Fig.1 是多种风格选项的并列，不是同一张图应混用的风格规范。

**迁移推论。** 采用“对象/部件语义层 + 精确文字层”；连接线附着于对象定义的局部端口，重新着色或移动对象时保持部件与标签关系。先选一种表现语言，再统一所有物件。

**边界。** 语义分解的效果依赖输入/模型，作者也讨论编辑性局限；不能只凭 SVG 路径存在就认定语义层已完成。Fig.6 的 Foreground 2 名称在 caption 与可见图形之间有措辞差异，本文仅按“前景对象”描述。

<a id="b20"></a>
### B20 · IconShop: Text-Guided Vector Icon Synthesis with Autoregressive Transformers

**文献。** Ronghuan Wu; Wanchao Su; Kede Ma; Jing Liao（2023），ACM Transactions on Graphics, SIGGRAPH Asia 2023。 arXiv: [2304.14400](https://arxiv.org/abs/2304.14400)。

**实际版本。** arXiv:2304.14400v1, 27 April 2023, 17 PDF pages. This version says Text-Based in the title; the formal paper is titled Text-Guided. They are one work, counted once. [所检 PDF 来源](https://arxiv.org/pdf/2304.14400v1)。

**图与上下文。** p1 Fig.1：Monochrome vector icons respond to keywords and sentences, including a phone book, mop, bridge, laboratory flask and calendar.（text_to_icon_output_gallery）。

**作者说明。** 作者用自回归 Transformer 生成由文本指定的矢量图标。

**实图观察。** 少数外轮廓加内部提示就能区分物件类别；图集中线描和实心样式都出现，轮廓/填充规则必须额外统一。

**迁移推论。** 先设计能承担数据或操作角色的对象族，再统一线宽、端帽、内部标志和填色；“从同一个模型生成”不等于全图风格一致。

**边界。** 这是矢量图标生成样例；单个图标不自动承载动作、状态变化和空间关系。

<a id="b21"></a>
### B21 · StrokeNUWA—Tokenizing Strokes for Vector Graphic Synthesis

**文献。** Zecheng Tang; Chenfei Wu; Zekai Zhang; Minheng Ni; Shengming Yin; Yu Liu; Zhengyuan Yang; Lijuan Wang; Zicheng Liu; Juntao Li; Nan Duan（2024），ICML 2024, Proceedings of Machine Learning Research 235。 arXiv: [2401.17093](https://arxiv.org/abs/2401.17093)。

**实际版本。** Official PMLR source-repository PDF from mlresearch/v235, tang24h, 16 PDF pages; publisher landing page independently checked. The direct PMLR PDF URL returned 404, so repository copy was used. [所检 PDF 来源](https://raw.githubusercontent.com/mlresearch/v235/main/assets/tang24h/tang24h.pdf)。

**图与上下文。** p1 Fig.1：A shark contrasts grid tokenization with stroke tokenization; colored strokes connect to stroke-code representations.（object_bearing_method_comparison）。

**作者说明。** 作者以笔画为 token 单位组织矢量图形，区别于网格化图像 token。

**实图观察。** 鲨鱼本身就是被分解和编码的数据对象；下排有色线段与对应表示相连，图像语义进入方法对照，而不只是贴在方框旁。

**迁移推论。** 让论文方法中的真实数据对象贯穿“拆分—编码—重组”：同色局部部件与表示保持对应，箭头接到被处理部位；标签仍用准确排版。

**边界。** 本图有正式模块与符号，是方法解释而非全图自由手绘；可迁移的是对象与表示的语义对应。

<a id="b22"></a>
### B22 · NeuralSVG: An Implicit Representation for Text-to-Vector Generation

**文献。** Sagi Polaczek; Yuval Alaluf; Elad Richardson; Yael Vinker; Daniel Cohen-Or（2025），ICCV 2025。 DOI: [10.1109/ICCV51701.2025.01434](https://doi.org/10.1109/ICCV51701.2025.01434)。 arXiv: [2501.03992](https://arxiv.org/abs/2501.03992)。

**实际版本。** Official ICCV 2025 open-access proceedings PDF; conference metadata verified separately from the arXiv record. [所检 PDF 来源](https://openaccess.thecvf.com/content/ICCV2025/papers/Polaczek_NeuralSVG_An_Implicit_Representation_for_Text-to-Vector_Generation_ICCV_2025_paper.pdf)。

**图与上下文。** p1 Fig.1：A pen, portrait, peacock and punk rocker demonstrate ordered shapes and palette variants.（editable_vector_output_and_layers）；p8 Fig.11–13：Palette controls, native aspect-ratio control versus squeezing, and sketches with 4/8/16/32 strokes are shown.（generation_control_comparison）。

**作者说明。** 作者学习隐式表示以产生有序可编辑形状，并演示色板、长宽比及开放笔画输出控制。

**实图观察。** 直接横向压扁的狗/跑车和按长宽比生成的对象不同；火烈鸟和玫瑰增加笔画主要增加细节。颜色、形状比例和笔画数是可分别调整的维度。

**迁移推论。** 为版面重排重新构图或重画对象，避免非等比压缩；用统一色板保持类别，按最终尺度删减内部细节，不用增加笔画掩盖结构问题。

**边界。** 有序形状是表示能力，科学对象的部件含义与可连接端口仍需设计者定义。

<a id="b23"></a>
### B23 · A Neural Representation of Sketch Drawings

**文献。** David Ha; Douglas Eck（2018），ICLR 2018。 arXiv: [1704.03477](https://arxiv.org/abs/1704.03477)。

**实际版本。** Google Research-hosted PDF is arXiv:1704.03477v2, 16 April 2017, 20 PDF pages. Canonical venue is ICLR 2018; preprint year is recorded separately, not counted as another paper. [所检 PDF 来源](https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/46008.pdf)。

**图与上下文。** p1 Fig.1：A gallery arranges generated cat/firetruck sketches in a latent space.（sketch_generation_latent_space）；p4 Fig.4：A turtle sketch is shown as a colored sequence of strokes and coordinates.（stroke_representation_explanation）。

**作者说明。** 作者以笔画序列及 pen state 表示草图，并学习序列式生成模型。

**实图观察。** 乌龟由多段断续笔画构成；颜色把可见部位和笔画顺序对应起来，轮廓并不要求每一处都闭合。

**迁移推论。** 用可命名的笔画组表达部件及绘制顺序；断线可以是风格选择，但连接端口、接触点和物件遮挡不能因断线而含混。

**边界。** p4 另有网络方框图 Fig.5，本次没有把它当作手绘方法图；选取 Fig.4 的对象与编码关系。

<a id="b24"></a>
### B24 · Creative Sketch Generation

**文献。** Songwei Ge; Vedanuj Goswami; C. Lawrence Zitnick; Devi Parikh（2021），ICLR 2021。 arXiv: [2011.10039](https://arxiv.org/abs/2011.10039)。

**实际版本。** arXiv:2011.10039v1, 19 November 2020, 26 PDF pages; formal ICLR 2021 identity verified through the author institution publication record. OpenReview PDF attempt returned 403. [所检 PDF 来源](https://arxiv.org/pdf/2011.10039v1)。

**图与上下文。** p5 Fig.3：DoodlerGAN training/inference shows partial colored bird parts and a completed bird.（part_based_generation_method）。

**作者说明。** 作者提出带部件标注的数据集与逐部件生成方法；方法文本指出部件通道有助于在正确位置生成相应部件。

**实图观察。** 眼、头、喙等局部在部分草图中保留对应位置，生成步骤通过增添部件构成完整对象。

**迁移推论。** 以局部锚点布置工具、输入口和输出口：管道必须接到容器开口、抓手接触被操作对象、数据流从执行动作的功能部位进出。

**边界。** p1 Fig.1 明确是挑选的数据集样例，不能标作模型输出；本研究核心选 p5 Fig.3。本文不转述其创意人评结果为科学图可读性证据。

<a id="b25"></a>
### B25 · SketchAgent: Language-Driven Sequential Sketch Generation

**文献。** Yael Vinker; Tamar Rott Shaham; Kristine Zheng; Alex Zhao; Judith E. Fan; Antonio Torralba（2025），CVPR 2025。 DOI: [10.1109/CVPR52734.2025.02175](https://doi.org/10.1109/CVPR52734.2025.02175)。 arXiv: [2411.17673](https://arxiv.org/abs/2411.17673)。

**实际版本。** arXiv:2411.17673v1, 26 November 2024, 42 PDF pages; formal CVPR 2025 metadata checked separately. The selected page renders correctly; problematic font/color extraction elsewhere is not used as evidence. [所检 PDF 来源](https://arxiv.org/pdf/2411.17673v1)。

**图与上下文。** p1 Fig.1：Examples cover object sketches, a circuit/neural-network drawing, collaborative completion and conversational edits to a robot drawing with brush and canvas.（sequential_sketch_capability_gallery）。

**作者说明。** 作者让多模态语言模型通过草图语言进行顺序绘制、协作和对话编辑。

**实图观察。** 给机器人加入画笔和画布后，动作与场景关系随指令改变，主体仍可辨认；交互不是只更换旁边的文字标签。

**迁移推论。** 把计算动词落实为可见物件动作和状态变化：检索应出现取出候选、筛选应出现通过/被排除的对象、合并应出现输入物件聚合；复用主体以维持身份。

**边界。** 能力图并不能保证图中的电路或神经网络技术正确；科学内容须按论文定义另行核对。

<a id="b26"></a>
### B26 · SwiftSketch: A Diffusion Model for Image-to-Vector Sketch Generation

**文献。** Ellie Arar; Yarden Frenkel; Daniel Cohen-Or; Ariel Shamir; Yael Vinker（2025），SIGGRAPH 2025 Conference Papers, article 82。 DOI: [10.1145/3721238.3730612](https://doi.org/10.1145/3721238.3730612)。 arXiv: [2502.08642](https://arxiv.org/abs/2502.08642)。

**实际版本。** The project-hosted static/paper.pdf is a 13-page anonymous manuscript (author line Anonymous Authors). Work identity/authors/venue come from the official repository citation and publisher-deposited Crossref metadata, not from the anonymous title page. [所检 PDF 来源](https://swiftsketch.github.io/static/paper.pdf)。

**图与上下文。** p1 Fig.1：A bicycle emerges from noisy stroke coordinates; further image/sketch pairs include an astronaut, a statue and a rabbit.（vector_denoising_process_and_output）。

**作者说明。** 作者在笔画坐标空间进行扩散去噪，从图像生成矢量草图。

**实图观察。** 自行车从噪声到对象时，轮圈、车架与连接关系逐渐构成整体；只剩若干弯曲线条的阶段还没有承担对象结构。

**迁移推论。** 验收首先看部件拓扑和关键连接，再看线条是否像手绘；装饰性噪声、随机弯曲或抖动矩形不能代替可辨识的计算物件。

**边界。** 这是生成过程与输出，不是人工手绘流程图；匿名稿和正式出版元数据必须分别保留。

<a id="b28"></a>
### B28 · Rendering Parametric Surfaces in Pen and Ink

**文献。** Georges Winkenbach; David H. Salesin（1996），SIGGRAPH 1996。 DOI: [10.1145/237170.237287](https://doi.org/10.1145/237170.237287)。

**实际版本。** Eight-page proceedings-layout PDF from a University of California, Irvine course mirror; formal metadata verified against publisher-deposited Crossref record. [所检 PDF 来源](https://ics.uci.edu/~gopi/ICS280Win02/PenNInk.pdf)。

**图与上下文。** p8 Fig.8：A hat and cane show hatching on curved surfaces, a ribbon and a curved shadow on the brim.（parametric_surface_rendering_output）。

**作者说明。** 作者把参数曲面的几何结构与笔触组织结合，用钢笔排线表达曲面。

**实图观察。** 帽带、帽檐和手杖钩部仍有独立边界；排线随着曲率变化，局部投影让物件在空间中分离。

**迁移推论。** 让计算动作发生在明确的空间层级中：对象的前后、接触、容纳和遮挡由轮廓与少量局部阴影表达，不能用相同的矩形边框替代所有空间关系。

**边界。** 帽子/手杖是渲染输出样例；将空间表现用于方法图是本研究设计推论。

<a id="b29"></a>
### B29 · CLIPDraw: Exploring Text-to-Drawing Synthesis through Language-Image Encoders

**文献。** Kevin Frans; L. B. Soros; Olaf Witkowski（2022），NeurIPS 2022。 arXiv: [2106.14843](https://arxiv.org/abs/2106.14843)。

**实际版本。** Official NeurIPS 2022 conference PDF, 12 pages; arXiv began in 2021, while the cited publication year is 2022. [所检 PDF 来源](https://proceedings.neurips.cc/paper_files/paper/2022/file/21f76686538a5f06dc431efea5f475f5-Paper-Conference.pdf)。

**图与上下文。** p3 Fig.2–3：A vector/raster/encoder loop and a spaceship drawing across optimization steps illustrate the method.（method_diagram_and_optimization_output）；p7 Fig.6–7：Cat styles and Eiffel Tower drawings vary with style terms and 16–512 strokes.（style_and_stroke_budget_comparison）。

**作者说明。** 作者优化彩色 Bézier 曲线以匹配文本/图像编码；图例探索风格用词与笔画预算对输出的影响。

**实图观察。** 增加笔画不仅补轮廓，还带入背景、色调和材质；不同风格词也可能改变内容的造型和构图。

**迁移推论。** 把语义结构与样式分别锁定；增加笔画前说明该线服务于哪个部件或状态。若风格变换改变对象数量、接口位置或动作方向，应回到结构稿修正。

**边界。** Fig.2 包含常规模块框，它是优化算法示意；不能把整篇称作完整手绘科学 Fig.1。风格变化示例并非设计通则实验。

## 未计入的候选与核查纪律

- **B06 Coherent Line Drawing**：首个作者站 URL 为 404，CiteSeer 备用来源为 503；没有成功显示图。
- **B27 Scale-Dependent Reproduction of Pen-and-Ink Illustrations**：取得 PDF，但图位置只出现 EPS 文件名占位，实际图审读失败。尺度相关规则使用 B01 已显示的砖纹 Fig.3，而不借用 B27 的未见图形。
- B19 p8、B16 p3、B22 p8 首次多图返回被截断，因此没有记作成功；三页分别重开并实际显示后才加入日志。
- B08 p1 是历史插画示例，B24 p1 是挑选的数据集样例；已看但不伪称算法输出。核心图证分别选 B08 p5、B24 p5。
