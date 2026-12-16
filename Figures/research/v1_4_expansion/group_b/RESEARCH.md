# v1.4 新增论文视觉研究 B：视觉、多模态与图形学

## 范围与证据

本组新增20篇：B01–B20。逐篇实际检查Fig.1，并在Fig.1属于结果、gallery或概念示例时继续检查真正方法图；共39幅最终独立、可读、完整的图像裁剪。没有把网页描述、检索摘要或未看见的预览计入视觉审阅。CLIP复访X01与提前下载的NeRF均不计入新增。

公开产物为分析与元数据。每个图有PDF页码（从1开始）、手工核定bbox、最终图像SHA256、可见文字与图像结构计数。完整元数据见papers.json、source_identity.json、view_log.json；字体结论见FONT_FINDINGS.md。

## 最直接可用的判断

语义漫画式科学图的核心是同一个有意义对象经历明确操作与状态变化，不是手绘风格、卡通输出、头像或圆角框。此组中DragGAN Fig.1是直接的连续编辑先例；SAM2 Fig.2是选择、丢失、补充提示、恢复的交互因果分镜。DreamFusion Fig.3、DINOv2 Fig.3、3DGS Fig.4则分别把对象跨表示、样本跨数据处理、几何表示跨密度控制的连续状态画出来。它们可以支撑原创语义分镜，但不能把方法细节改写成无依据的角色动作。

| 证据 | 需保持的对象或不变量 | 真正变化 | 可迁移形式 |
|---|---|---|---|
| DragGAN Fig.1、2 | 同一狮子/同一鼻子与下颌 | handle位置、局部姿态、latent状态 | 操作→结果→再次操作的分镜 |
| SAM2 Fig.2 | 同一视频及同一舌头目标 | 提示介入、掩码成功/失败 | 同帧对齐的纠正前后两排 |
| DreamFusion Fig.3 | 同一孔雀与冲浪板 | 密度/反照率/法线/渲染/噪声/残差 | 同对象多表示方法故事 |
| DINOv2 Fig.3 | 同一食物/汽车缩略图 | 保留、去重、剔除、检索加入 | 样本身份可追溯的数据流程 |
| 3DGS Fig.4 | 固定目标轮廓 | 高斯团数量、大小与位置 | 欠覆盖/过覆盖的分支状态示意 |
| ControlNet Fig.1 | 轮廓或姿态 | 输出身份、风格、场景可变 | 条件约束样例；不是身份保持编辑 |

这些判断来自对应论文图像和caption/方法段落，来源URL列于各条记录。Fig.1并非固定类型：DINO/ DINOv2展示涌现特征；iBOT、SimCLR、XMem使用性能定位图；Instant-NGP、3DGS、Mip-NeRF360、LDM使用结果比较；LLaVA使用紧凑架构。新增流程不应把所有论文首图都强制改成同一模板。

## 对原创图生成流程的改进规则

1. 在生成视觉前定义对象清单、每步状态、状态变化的科学依据，以及必须保持的不变量；区分实例身份、几何/姿态、语义类别、空间坐标与符号来源。
2. 为每个箭头写明操作类型：前向数据、梯度、时间传播、人工介入、条件更新或对象变换。不要让同一箭头样式同时承担不相容语义。
3. 先选择任务与论证职责，再选择视觉路线：数学架构、对象状态分镜、结果对照、gallery、数据流程均保留。
4. 结果图固定视角、ROI、色标与比较预算。语义分镜固定主体和目标部位，只改变算法实际处理的状态。
5. 把文字、公式、图例与插图层拆开；图像生成只承担语义对象/场景资产，精确关系和TeX标签由确定性布局完成。
6. 复杂图应按最终论文栏宽决定信息量，不以缩小全部标签补救。保留全部已有字体模式，研究证据支持衬线、无衬线、等宽与混合数学字体的用途差别。

## 逐篇实测与分析

### B01 ALIGN — ICML 2021

来源：[论文/作者主页面](https://proceedings.mlr.press/v139/jia21b.html)；[实际检查PDF](https://proceedings.mlr.press/v139/jia21b/jia21b.pdf)。版本：PMLR v139 ICML 2021 publisher PDF; retrieved bytes pinned by SHA256。实际检查：Fig.1（PDF p.2）。

**分类：** 任务导向的方法总览＋检索应用分区；不是漫画。

Fig.1把训练、视觉迁移与三种检索接口放在同一页宽画面中：左上两个编码器从同一噪声图文数据云出发，上方对比学习连线说明共同训练；下方用文字查图、图片查文字、图片加文字查图三个具体例子解释嵌入的用途。埃菲尔铁塔加“snow”后得到雪景图，保持的是地标与查询语义，操作仍是检索，不能误读为对原图的像素编辑。画面中的照片承担输入与输出证据，顶部外引的ImageNet、VTAB小图承担任务背景，两者不能混成一个生成流程。可迁移的是先让读者看见操作对象及检索条件，再把编码器作为支撑结构；不是把所有任务都变成同一串模块。

**对象连续性：** 检索结果保持地标/属性语义，不承诺同一像素实例；训练区与应用区由边界分开。 **视觉优势：** 图片＋文本的组合查询比抽象“多模态融合”节点更直接说明接口与用途。

**正文依据：** PDF页3, 4，§4.1–4.3；Fig.1 caption。

**可迁移规则：**

- 把训练与应用分区，并用少量跨区连线说明复用。
- 检索示例要标明候选输出，而不是暗示图像编辑。
- 为每种接口放一个具体输入输出例子，保持题材与任务有关。

**字体与TeX：** 图外正文为NimbusRomNo9L，图内主要为Arial/Arial-Bold，约5.6–8.0 PDF bp；顶部嵌入小图的文字已在栅格中，不能用外围Arial推断其字族。保留正文同族和无衬线两条模式；复刻任务时将查询词与数学变量分开排版。

**应避免：** 将埃菲尔铁塔检索例子画成“原图变雪景”的编辑因果。把引入的基准小图文字与外围标签一起报成可编辑Arial。。

### B02 BLIP-2 — ICML 2023

来源：[论文/作者主页面](https://proceedings.mlr.press/v202/li23q.html)；[实际检查PDF](https://proceedings.mlr.press/v202/li23q/li23q.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）。

**分类：** 两阶段架构概要＋单个场景问答；不是漫画。

Fig.1用两个虚线区域明确区分表征学习和生成学习，Q-Former处在两个冻结大模型之间。图中蓝色编码器、雪花、浅黄色桥接模块构成稳定的训练状态编码；小查询方块的颜色在同一接口内重复，说明可学习查询而不是图像类别。右侧夕阳图、指令与回复只展示第二阶段能产生的输出，没有伪装成完整训练数据流。其视觉优势来自“桥接”关系与具体能力例子的并置：读者先看到新增模块的职责，再理解为什么连接语言模型。两个阶段不是图像对象发生变化的分镜，不能因有照片与彩色容器就称为漫画。

**对象连续性：** 主要保持模块状态和查询角色；照片只是右侧能力示例。 **视觉优势：** 用雪花和颜色重复编码冻结状态，减少只靠正文解释参数更新范围的负担。

**正文依据：** PDF页2, 3, 4，§3.1–3.3；Fig.1 caption。

**可迁移规则：**

- 阶段边界要表达不同训练目标，而非仅装饰分栏。
- 冻结状态同时使用符号、颜色和图例/语义文字。
- 方法摘要中可放一个小型真实任务例子，但不让它替代训练机制。

**字体与TeX：** 图内Helvetica/HelveticaNeue与粗体Helvetica-Bold约5.629/6.433 bp，正文NimbusRom约10 bp；查询省略号仅2.815 bp，是辅助符号，不宜当常规标签字号模板。雪花是图像元素，不能从PDF文本字族推断。TeX重建保留label与math分离、stage标题粗体，并在最终单栏宽度检查。

**应避免：** 把全部冻结模型和可训练桥接模块画成同色。照搬辅助省略号的极小字号作为正文标签尺寸。。

### B03 Flamingo — NeurIPS 2022

来源：[论文/作者主页面](https://proceedings.neurips.cc/paper_files/paper/2022/hash/960a172bc7fbf0177ccccbb411a7d800-Abstract-Conference.html)；[实际检查PDF](https://proceedings.neurips.cc/paper_files/paper/2022/file/960a172bc7fbf0177ccccbb411a7d800-Paper-Conference.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.2）、Fig.3（PDF p.4）。

**分类：** Fig.1能力与对话示例集；Fig.3任务对象嵌入的架构。

Fig.1的主要组织单元是任务示例行：多模态输入置于灰色长区，模型补全置于粉色末端区；底部对话框保留同一张图片和连续追问，视频一行则按帧保持同一人的动作。它展示接口与行为，而非逐步解释模型机制，因此应称能力示例或对话分镜。Fig.3才把狗、猫两张输入图沿视觉编码器和Resampler送入语言块，底部交错图文序列与顶部补全文字形成对应；冻结块蓝色、训练块紫色、雪花重复确认状态。对象身份在输入串和视觉分支中一致，读者能检查哪张图对应哪段上下文，优于无对象的“vision token”占位图。

**对象连续性：** 狗和猫在序列与对应视觉分支重复；对话实例保留同一图片，视频行保留时序。 **视觉优势：** 用同一对象跨接口与结构图建立映射，直接表达interleaved输入的含义。

**正文依据：** PDF页4, 5，§2.1–2.2；Fig.1、3 captions。

**可迁移规则：**

- 示例集和方法图分工，不将对话气泡当成算法解释。
- 图文交错场景需让对象与文本段的归属可追踪。
- 为冻结和新训练模块保留视觉状态区别。

**字体与TeX：** Fig.1正文式示例文字为NimbusRom，主要约5.4–6.0 bp；Fig.3主要RobotoMono-Regular 7.333 bp、RobotoMono-Bold 6.667 bp。字族在同一论文不同图间也能按用途变化，不能强制全篇图采用同一sans。雪花涉及MS-PMincho等符号资源，重建时使用可移植矢量符号而不依赖缺失字体。

**应避免：** 仅凭头像或对话框就登记为方法漫画。把单幅多样例总览的极小字直接用于新图所有标签。。

### B04 LLaVA — NeurIPS 2023

来源：[论文/作者主页面](https://proceedings.neurips.cc/paper/2023/hash/6dcf277ea32ce3288914faf369fe6de0-Abstract-Conference.html)；[实际检查PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/6dcf277ea32ce3288914faf369fe6de0-Paper-Conference.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.4）。

**分类：** 紧凑标准架构图。

Fig.1只保留视觉编码器、线性投影、语言模型及输入输出token，正文说明投影把视觉特征送入语言词嵌入维度。视觉token为空心浅色多边形，语言指令token为灰色，输出token为绿色；相同形状让序列角色易比对，颜色用于来源而非装饰。弯曲投影箭头把图像特征转成视觉token，顶部密集细线表达语言模型对输入序列的依赖。图中没有实际场景对象、动作或前后状态，结构清楚已经足够，不需要加人物漫画。PDF中可见数学字形与抽取出的隐藏Courier乱码并存，证明“文字可提取”必须逐span验证，不能把字符数量当可编辑性证据。

**对象连续性：** 连续的是符号与token来源，不是实例图像。 **视觉优势：** 把极简单的桥接设计压缩为一张单层结构图，避免夸大不存在的复杂模块。

**正文依据：** PDF页4, 5，§4.1–4.2；Fig.1 caption。

**可迁移规则：**

- 只画主张所需的结构复杂度。
- token形状统一，用色区分来源和输出角色。
- 数学变量必须与正文符号一致并检查实际字形。

**字体与TeX：** 图内标签Abadi约8.260 bp，数学含CMBX/CMMI/CMTT；正文NimbusRom。两段隐藏Courier 0 bp长编码串已从字体统计剔除，图形无raster图片但不代表所有公式Unicode可逆。严格TeX路线应重排真实变量并验证PDF提取，不以截图或隐藏元数据替代公式。

**应避免：** 在简单投影方法中添加无依据的多阶段AI模块。把0 bp隐藏文本统计为图内字体或正常标签。。

### B05 InstructBLIP — NeurIPS 2023

来源：[论文/作者主页面](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9a6a435e75419a836fe47ab6793623e6-Abstract-Conference.html)；[实际检查PDF](https://proceedings.neurips.cc/paper_files/paper/2023/file/9a6a435e75419a836fe47ab6793623e6-Paper-Conference.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.2）、Fig.3（PDF p.5）。

**分类：** Fig.1多任务对话案例；Fig.3带语义输入的架构。

Fig.1用五个蓝框案例区分场景推断、名画知识、连续菜谱对话等能力。小头像仅表示问答角色，长回答仍承担主要信息，所以这是结果对话展示，不是通过动作推进的科学漫画。Fig.3选择左右两个烤箱、披萨内外位置和选项式指令，把“指令影响视觉特征抽取”落到可判断的对象关系上；右侧放大Q-Former显示指令与查询共享自注意力，而图像特征经交叉注意力进入。指令同时进入桥接模块和LLM，确切的双路径比孤立画一个“instruction-aware”标签更有解释力。

**对象连续性：** 方法图保持两个烤箱的空间关系；结果图保持各案例的图片上下文。 **视觉优势：** 具体可判别的空间关系解释为何视觉查询需要感知指令。

**正文依据：** PDF页4, 5，§3.2 instruction-aware Q-Former；Fig.1、3 captions。

**可迁移规则：**

- 新增条件必须在图中真正接入受影响的模块。
- 为抽象机制选择能区分条件作用的最小场景。
- 放大框与总览中的被放大对象保持颜色、名称与端口一致。

**字体与TeX：** Fig.1为TimesNewRomanPSMT约7.52–7.78 bp；Fig.3主标签TimesNewRomanPSMT/BoldMT约6.39–7.86 bp；正文NimbusRom。相近的衬线外观不等于相同字体。字体切换应允许衬线图标签，公式由TeX独立排版，嵌入照片或头像不进入字体统计。

**应避免：** 给头像加装饰情绪，却不呈现任务输入、操作和结果。只将指令箭头接LLM而漏掉方法新增的Q-Former输入。。

### B06 DINO — ICCV 2021

来源：[论文/作者主页面](https://openaccess.thecvf.com/content/ICCV2021/html/Caron_Emerging_Properties_in_Self-Supervised_Vision_Transformers_ICCV_2021_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content/ICCV2021/papers/Caron_Emerging_Properties_in_Self-Supervised_Vision_Transformers_ICCV_2021_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.2）。

**分类：** Fig.1注意力可视化证据；Fig.2极简数学架构。

Fig.1把每张自然图紧邻其注意力热图，鸟、建筑、长颈鹿、帆船等对象轮廓让读者直接辨认自监督特征关注哪里。图像和热图共享空间位置，承担的是观察证据；它不是对象逐步变化的故事，更不能把注意力热图误写为人工真值分割。Fig.2完全使用黑灰结构与数学符号：同一x分为两种视图，学生与教师近似对称，教师侧多出centering与stop-gradient，横向EMA箭头解释参数来源。颜色不是必需条件，结构对称和明确的不对称差异已经将机制讲清，尤其适合数学密集或版面紧凑的论文。

**对象连续性：** Fig.1逐对保持像素空间与对象轮廓；Fig.2保持同一输入的两视图来源。 **视觉优势：** 结果图直接展示涌现的空间关注，方法图借镜像结构突出中心化与停止梯度。

**正文依据：** PDF页2, 3，§3.1 SSL with Knowledge Distillation；Fig.1、2 captions。

**可迁移规则：**

- 注意力、预测、真值必须用不同名称，不能仅凭热图形状混用。
- 对称分支用同样布局；只把算法差异画成结构不对称。
- 黑白数学图是一种有效主路线，应保留。

**字体与TeX：** Fig.1是一张整体raster，没有图内可提取文字，因而无可报告图字族。Fig.2为Baskerville，主标签约8.591 bp，变量另有5.58–10.31 bp；正文NimbusRom。重建可选择论文同族衬线模式，但需声明这是实现选择，不是把Baskerville实测改写为Times。

**应避免：** 把热图叫作监督分割标签。为追求彩色模板给EMA、梯度、前向箭头任意配相同含义的颜色。。

### B07 DINOv2 — TMLR 2024

来源：[论文/作者主页面](https://openreview.net/forum?id=a68SUt6zFt)；[实际检查PDF](https://arxiv.org/pdf/2304.07193v2)。版本：arXiv:2304.07193v2, 2024-02-02; PDF states TMLR 01/2024。实际检查：Fig.1（PDF p.2）、Fig.3（PDF p.4）。

**分类：** Fig.1跨图特征对应；Fig.3语义对象状态流程。

Fig.1以原图/PCA特征成对排列，按列比较鸟与飞机、象与雕塑、马与简笔画、车辆与模型，突出跨姿态和风格仍有相似部件响应。相同颜色表示特征坐标分量，而不是人工语义标签。Fig.3更适合借鉴为语义对象叙事：同一组食物和汽车缩略图从原始库流到嵌入、去重和检索阶段，红叉表示删除，淡化保留流程位置但降低参与感；底部橙色curated样本保持身份并作为检索锚。最终库组成能从前面各对象状态追溯，流程的视觉内容本身就在解释数据处理，不靠给矩形框增加插画装饰。

**对象连续性：** Fig.3同一缩略图跨阶段保持身份；Fig.1保持的是跨实例部件对应而非同一对象。 **视觉优势：** 去重、剔除与检索可通过对象的存留状态直接阅读。

**正文依据：** PDF页4, 5，§3 Data Processing；Fig.1、3 captions。

**可迁移规则：**

- 数据流程用可追踪的对象样本，而非每步换一组无关图片。
- 显式标记保留、删除和不参与，保留操作前后的位置对应。
- 颜色若来自PCA必须说明映射，不把颜色命名成语义类别。

**字体与TeX：** 正文LMRoman10约9.963 bp；Fig.3文字为STIXTwoText 8.0 bp。Fig.1连(a)–(d)标签一起栅格化，不能从其衬线外观反推字族字号。严格文字路径应将新图面板字母置于可编辑TeX层，与像素证据层分开。

**应避免：** 每一流程步随机更换缩略图，导致无法看出哪张被删。把PCA颜色说成固定类别颜色或把栅格字报为LMRoman。。

### B08 iBOT — ICLR 2022

来源：[论文/作者主页面](https://openreview.net/forum?id=ydopy-e6Dg)；[实际检查PDF](https://arxiv.org/pdf/2111.07832v3)。版本：arXiv:2111.07832v3, 2022-01-27; PDF states ICLR 2022。实际检查：Fig.1（PDF p.1）、Fig.3（PDF p.4）。

**分类：** Fig.1性能散点线图；Fig.3token级方法架构。

Fig.1用红色iBOT折线、蓝色DINO、绿色MoCov3和淡色基线比较参数量与线性探测准确率，图的职责是提出性能位置而非解释模块。Fig.3把同一图像的蓝、橙两视图送入学生和教师，斜线填充专门标记被遮蔽的patch token；颜色在输入网格、token条和损失端持续保留。虚线交叉路径表示跨视图CLS蒸馏，黑色弯线表示同视图patch重建，两种监督对象被分开。它是符号与token状态图，色块不是具体场景对象，适合作为机制详图而不是强行贴漫画标签。

**对象连续性：** 用蓝/橙来源色和斜线掩码维持token的视图归属与可见状态。 **视觉优势：** 在同一架构内将两类蒸馏监督的作用对象与对应关系分开。

**正文依据：** PDF页3, 4，§2.2、§3.1–3.2；Fig.1、3 captions。

**可迁移规则：**

- 来源与遮蔽状态使用两种独立视觉通道：颜色和填充纹理。
- 不同损失的边型、连接端点和名称要同时可区分。
- 性能Fig.1与方法图可以分工，不能默认Fig.1必需是总览。

**字体与TeX：** Fig.1 CMR12/CMTT12约6.778 bp；Fig.3含CambriaMath与TimesNewRoman，常见字号4.72、5.16、7.08 bp等。CambriaMath的PDF文字编码有符号替代，需对照视觉与正文公式；新图若走TeX数学模式，应重新排公式而不复制提取乱码。

**应避免：** 把跨视图和同视图损失画成一条无区分的loss线。仅按字体名称判断公式字符语义一定可逆。。

### B09 SimCLR — ICML 2020

来源：[论文/作者主页面](https://proceedings.mlr.press/v119/chen20j.html)；[实际检查PDF](https://proceedings.mlr.press/v119/chen20j/chen20j.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.2）。

**分类：** Fig.1性能定位图；Fig.2黑白数学框架。

Fig.1将准确率对参数量绘成散点，红色星形和粗体名称强化不同宽度的SimCLR配置，灰色叉标出监督参考；这是一张论点导向的结果图，背景网格与连接线保持轻量。Fig.2几乎只用x、两种增强视图、编码器f、投影g与顶端一致性目标组成镜像结构。中间的representation位置被直接写明，正文进一步说明训练后丢弃投影头而使用h。图中没有具体对象图片，读者仍能清楚识别输入、分支与训练目标；形式简洁与机制准确可以同时成立，不必为“高级感”加入复杂场景。

**对象连续性：** 同一x产生两视图；h与z的层级区别由位置与符号保持。 **视觉优势：** 镜像结构和少量符号给出最低认知成本的对比学习框架。

**正文依据：** PDF页2, 3，§2.1；Fig.1、2 captions。

**可迁移规则：**

- 主结果点应有形状和文字强调，不仅改变颜色。
- 明确最终用于下游的表示位置，避免把训练投影误当部署输出。
- 允许只用黑白数学图完成解释。

**字体与TeX：** Fig.1为整体raster，字体未知；Fig.2可提取NimbusRom和CM系列，主字号8.966 bp、下标5.978 bp。正文约10 bp。新实现用TeX变量而非普通斜体字符，保留衬线数学路线；不要因Fig.1看似无衬线就把Fig.2也强改sans。

**应避免：** 把z直接标成论文最终使用的representation。从栅格Fig.1的视觉外观猜测Arial并登记为事实。。

### B10 MoCo — CVPR 2020

来源：[论文/作者主页面](https://openaccess.thecvf.com/content_CVPR_2020/html/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content_CVPR_2020/papers/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）。

**分类：** 单栏概念架构图。

Fig.1把查询编码器与动量编码器并置，上端只留下相似度和对比损失，下端右侧通过括号对应多个键样本。绿色与蓝色模块区分两个编码器角色，键序列k0、k1、k2直接代表动态字典，queue字样说明持续存储。正文补充入队新batch、出队旧batch与动量更新，这些时间行为并未在Fig.1里展开，因而不能把静态键序列看作完整队列动画。它适合用最少模块提出机制，不适合逐个复制成“记忆在流动”的拟人漫画。若新图需要讲队列更新，应增加明确的前后队列状态和固定键身份。

**对象连续性：** 符号保持查询与字典键的角色；时间更新需要正文说明，图中未显式呈现。 **视觉优势：** 少量节点让“大字典＋稳定键编码器”成为第一眼可识别的机制。

**正文依据：** PDF页3, 4，§3.2 Momentum Contrast；Fig.1 caption。

**可迁移规则：**

- 静态概念图不冒充完整时间流程。
- 需要解释队列时画明确的入队/出队状态，保留键的身份。
- 模块色用于角色，数学变量保留黑色与一致排版。

**字体与TeX：** 标签ArialMT约5.850/6.826 bp，数学CMR8/CMMI12约7.771/11.657 bp，正文NimbusRom约9.963 bp。文字和数学采用不同字族与尺寸，不能用单一“全局8pt”抹平层级；严谨TeX路线应保留可配置label font与math font。

**应避免：** 只画一排k却声称已经解释入队出队机制。把论文中的不同数学字号直接当成同一标签字号规范。。

### B11 Instant-NGP — ACM Transactions on Graphics 41(4), SIGGRAPH 2022

来源：[论文/作者主页面](https://nvlabs.github.io/instant-ngp/)；[实际检查PDF](https://nvlabs.github.io/instant-ngp/assets/mueller2022instant.pdf)。版本：Author-hosted TOG 41(4) 2022 manuscript (mueller2022instant.pdf); SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.3（PDF p.4）。

**分类：** Fig.1质量随训练时间的对照；Fig.3空间对象到编码的流程。

Fig.1每行固定一种任务和同一场景，左侧给全图、红框指定局部，后续列在相同局部比较训练时间与参考；对齐使细节恢复能够直接比较。Fig.3把查询坐标x放到兔形轮廓覆盖的二维网格中，两种分辨率分别用红蓝表示。角点编号在网格与哈希表中对应，随后进入插值、拼接和小网络；空心查询点在不同表示间保持对应。兔子是空间函数的语义背景，网格角点和查询位置才是需要精确保持的对象。可借鉴的是从可理解几何场景逐层转换成抽象表示，而不是将兔子作为无关吉祥物贴在架构旁。

**对象连续性：** 同一查询坐标与角点索引跨几何网格、表格和插值阶段持续对应。 **视觉优势：** 把哈希编码从抽象公式转为可追踪的坐标与表项关系。

**正文依据：** PDF页4, 5，§3 Multiresolution Hash Encoding；Fig.1、3 captions。

**可迁移规则：**

- 质量对照固定视角和ROI，时间/预算标签置于公共列头。
- 对象背景只服务于空间含义，编号和颜色承担严谨对应。
- 同时展示几何位置与索引映射，可解释抽象编码而不泛化成普通流水线。

**字体与TeX：** 正文LinLibertineT约9.056 bp；Fig.1/3的LinBiolinumT、LinLibertineT及LibertineMath多为7.970 bp。主体字族配合ACM文本环境，数学有多种实际字体资源。保留同族衬线与sans标签切换，不能假设“ACM正文衬线→图也必须同族”。

**应避免：** 不同训练时间改变视角或裁剪区域。只画网格到神经网络，省略哈希索引与插值对应而丢掉贡献。。

### B12 3D Gaussian Splatting — ACM Transactions on Graphics 42(4), SIGGRAPH 2023

来源：[论文/作者主页面](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)；[实际检查PDF](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/3d_gaussian_splatting_low.pdf)。版本：Author-hosted low-size TOG 42(4) 2023 PDF (3d_gaussian_splatting_low.pdf); SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.5）、Fig.4（PDF p.6）。

**分类：** Fig.1质量/速度联合teaser；Fig.2流程；Fig.4对象状态示意。

Fig.1用同一自行车视角展示基线、两个训练预算的本方法和真值，在统一底栏同时写渲染速度、训练时间及质量，避免漂亮图片脱离效率主张。Fig.2黑箭头表示操作流、蓝箭头表示梯度流，点云变成各向异性高斯，几何表示承担实际机制。Fig.4是更强的语义状态序列：固定黑色目标轮廓内，欠覆盖的小团经过克隆，过覆盖的大团经过分裂，再通过继续优化贴合轮廓。目标形状不变，只有表示的数量、范围与位置变化，读者能直接理解为何需要两种密度控制操作；它是状态推演示意，不能误作真实实验截图。

**对象连续性：** Fig.4始终固定同一目标轮廓，让高斯表示的变化成为唯一因果主线。 **视觉优势：** 连续几何状态让clone和split的不同目的无需长段解释即可理解。

**正文依据：** PDF页5, 6，§5 optimization/adaptive density control、§6 renderer；Fig.1、2、4 captions。

**可迁移规则：**

- 效率主张的teaser同时呈现视觉质量与对应预算。
- 前向操作与反向梯度需有稳定且独立的线型/颜色语义。
- 分镜固定目标轮廓，只改变被算法操作的表示状态。

**字体与TeX：** 正文LinLibertineT约9.055 bp；Fig.1/2/4图字为LinBiolinum系列，约6.04–9.12 bp，省略号符号可达18.17 bp，不应归为正常字号分布。高斯的柔边由多raster对象组成、文字仍可提取。TeX文字层应独立于柔边插图层，保留字体切换。

**应避免：** 不标训练预算就把不同运行时长结果并列成公平对照。在clone/split分镜同时改变目标轮廓，破坏操作因果。。

### B13 Mip-NeRF 360 — CVPR 2022

来源：[论文/作者主页面](https://openaccess.thecvf.com/content/CVPR2022/html/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Barron_Mip-NeRF_360_Unbounded_Anti-Aliased_Neural_Radiance_Fields_CVPR_2022_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.4）、Fig.3（PDF p.4）。

**分类：** Fig.1重建质量对照；Fig.2几何映射；Fig.3架构差异。

Fig.1保持同一桌椅花盆场景，上方RGB、下方深度并列，中间成对放局部细节，左右模型与SSIM对应，强调无界场景远近内容的恢复。Fig.2用灰色欧氏高斯与红色收缩高斯、蓝色不变内域与橙色收缩域解释坐标参数化；相同射线上的形状对应是核心证据。Fig.3在上下同构布局中比较原方法与本方法，proposal MLP不输出颜色、最终NeRF MLP承担图像重建监督，损失连接与直方图状态对应。三张图承担结果、几何和训练机制三种职责，不能用一张泛化流程图代替。

**对象连续性：** Fig.2保持射线与坐标映射对应；Fig.1保持相同视角与局部区域。 **视觉优势：** 几何图呈现公式中的空间变换，架构图用同构布局突出监督路径变化。

**正文依据：** PDF页3, 4, 5，§2 scene parameterization、§3 online distillation；Fig.1–3 captions。

**可迁移规则：**

- 有界/无界等空间概念优先用几何状态而非文字标签。
- 方法对照保持共同布局，让真正不同的输出与损失成为视觉差异。
- 结果图、几何解释和架构图按论证职责分开。

**字体与TeX：** Fig.1两条模型标签NimbusRom约6.974 bp。Fig.2没有可提取文字也没有raster图像，含586矢量绘制项，文字已轮廓化；Fig.3整体raster，字族和字号均未知。正文NimbusRom不能据此补猜图字。严格TeX路线要新建标签/公式层；矢量外观不等于可编辑文字。

**应避免：** 将轮廓化文字视为正常PDF字体span。把proposal MLP画成也输出RGB，从图中引入方法不存在的行为。。

### B14 DreamFusion — ICLR 2023

来源：[论文/作者主页面](https://openreview.net/forum?id=FjNys5c7VyY)；[实际检查PDF](https://arxiv.org/pdf/2209.14988v1)。版本：arXiv:2209.14988v1, 2022-09-29, reviewed preprint; formal venue independently verified as ICLR 2023。实际检查：Fig.1（PDF p.2）、Fig.3（PDF p.5）。

**分类：** Fig.1三维输出gallery；Fig.3语义对象多状态方法流程。

Fig.1为多组文本到三维结果，每组包含两视角、无纹理渲染和法线；鲜艳或拟人化对象来自模型输出，不能因此把整个gallery称为漫画。Fig.3选定同一“孔雀在冲浪板上”的对象，将其连续表示为密度、反照率、法线、着色、相机渲染、加噪与去噪残差，粉色NeRF区与青色冻结扩散区分开。太阳、相机和锁的图标分别承担光照、视角与冻结语义，不是装饰。视觉优势是读者能跟随同一对象在不同表示中的形态，理解二维扩散信号怎样回传到三维参数；图中噪声和残差不是另一个独立生成样本。

**对象连续性：** 同一孔雀与冲浪板跨表示和渲染状态保持可识别对应。 **视觉优势：** 把抽象SDS链条落到同一对象的可辨认状态，建立二维监督与三维参数间的关系。

**正文依据：** PDF页4, 5, 6，§3 Score Distillation Sampling、§4 DreamFusion；Fig.1、3 captions。

**可迁移规则：**

- 多表示流程选一个可辨认对象，固定姿态或视角对应以避免身份漂移。
- 光照、相机与冻结图标必须承担明确操作语义。
- gallery与方法分镜分开登记，输出美术风格不决定图的类别。

**字体与TeX：** Fig.1提示文字NimbusRom约6.974 bp。Fig.3混用CMUSerif、CMUTypewriter与CM数学，常见约5.05 bp，含更小子标签及两段0bp隐藏LaTeXiT编码。需排除隐藏文本再统计。TeX重建将提示语、数学符号、操作标签分三类，保留等宽提示选项，不把公式变成图像文字。

**应避免：** 把输出对象画得卡通就认为完成了方法漫画。对不同阶段使用不同孔雀或不同冲浪板，导致读者无法判断变化来自何种算子。。

### B15 InstructPix2Pix — CVPR 2023

来源：[论文/作者主页面](https://openaccess.thecvf.com/content/CVPR2023/html/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content/CVPR2023/papers/Brooks_InstructPix2Pix_Learning_To_Follow_Image_Editing_Instructions_CVPR_2023_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.3）。

**分类：** Fig.1指令驱动前后场景对；Fig.2数据生成与推理流程。

Fig.1是六个独立编辑例子，每例顶部一条指令，下面左输入右输出：花朵替换、天空烟火、手中物替换、降雪、风格变化和衣服材质变化。主体、构图与局部编辑之间的连续关系使读者能直接判断指令完成了什么，比一条“text condition”箭头更有信息。它具有前后状态，但不是六幅顺序发生的同一故事。Fig.2左侧用骑马变骑龙说明语言生成编辑三元组、再生成配对图片，右侧以真实名画编辑说明推理；分区阻止读者混淆合成训练数据与真实图像测试。

**对象连续性：** 每组保留构图与主体用于判断编辑；不同组是独立任务，不是连续时序。 **视觉优势：** 用可检查的对象变化表达输入指令的作用，同时区分训练数据合成与推理。

**正文依据：** PDF页3, 4，§3.1–3.2；Fig.1、2 captions。

**可迁移规则：**

- 每个编辑例子明确输入、指令、输出，并写清需要保持的不变量。
- 并列多个独立例子时不使用暗示跨例时间顺序的箭头。
- 合成训练流程和真实输入推理用清晰分区隔开。

**字体与TeX：** Fig.1 OpenSans-Italic约7.341 bp；Fig.2 OpenSansCondensed/ OpenSansSemiCondensed约7.043–8.049 bp，另有较大的省略号。正文NimbusRom。窄体有效容纳指令，但不应靠横向压扁普通字体模拟。严格TeX图应维持提示文本斜体/等宽可选、一般标签和数学分离。

**应避免：** 为表现编辑成功同时更换背景与主体身份，使变化无法归因。用压缩字形解决过长指令而不调整布局。。

### B16 ControlNet — ICCV 2023

来源：[论文/作者主页面](https://openaccess.thecvf.com/content/ICCV2023/html/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content/ICCV2023/papers/Zhang_Adding_Conditional_Control_to_Text-to-Image_Diffusion_Models_ICCV_2023_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.3）。

**分类：** Fig.1条件约束生成示例；Fig.2标准模块改造图。

Fig.1每行最左是空间条件：鹿的Canny边缘或人体骨架，后面是默认及不同文本提示下的生成结果。图中保持的是轮廓、姿态或空间布置，人物身份与风格可以变化；这是条件约束的能力展示，不是同一人物的编辑连续帧。Fig.2上下端口和原网络块在before/after保持位置，新增的可训练复制分支包在虚线边界内，零卷积位于注入路径，锁图标明确原块冻结。相同底座与新增分支并置，使读者能看出改造范围，而不必在一张密集U-Net里寻找所有变化。

**对象连续性：** Fig.1保持几何/姿态，不保证实例身份；Fig.2保持原块端口与角色。 **视觉优势：** before/after对照直接暴露新增训练路径与冻结范围。

**正文依据：** PDF页3, 4，§3.1–3.2；Fig.1、2 captions。

**可迁移规则：**

- 先规定对象连续性究竟指身份、几何、姿态还是语义。
- 局部结构改造使用同位置before/after，新增部分才强调。
- 输入条件和生成结果需要共同坐标或姿态对应。

**字体与TeX：** Fig.1 LinLibertine约7.39–8.40 bp；Fig.2 LinLibertine/LinLibertineB/BI约8.304 bp，下标约5.539 bp；正文NimbusRom。锁图标为图像，数学变量用字体样式体现。新图可以选论文同族或serif label模式，但不得把两种衬线误说成实测同字体。

**应避免：** 把不同身份的人物输出错误当作身份保持失败。只用颜色表达冻结状态，不画锁、文字或清楚边界。。

### B17 Latent Diffusion Models — CVPR 2022

来源：[论文/作者主页面](https://openaccess.thecvf.com/content/CVPR2022/html/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.html)；[实际检查PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Rombach_High-Resolution_Image_Synthesis_With_Latent_Diffusion_Models_CVPR_2022_paper.pdf)。版本：official publisher/author PDF, SHA256 pinned。实际检查：Fig.1（PDF p.1）、Fig.3（PDF p.4）。

**分类：** Fig.1重建压缩质量比较；Fig.3模块与空间分区。

Fig.1固定餐具与人脸两个内容，比较输入及不同下采样因子的重建，局部放大嵌在同一位置，使细节损失与压缩程度直接可见。它强调潜空间压缩的质量上界，不是文本生成样本画廊。Fig.3把像素空间、潜空间和条件编码分成三个明确区域：编码/解码器在左，去噪U-Net和扩散路径居中，文本、图像、语义图等条件在右，经共享条件编码后进入交叉注意力或拼接。Q/K/V、skip connection与concat都有对应图例，视觉形式承担了算子区分；并不需要具体人物场景才能成为有效方法图。

**对象连续性：** Fig.1固定同一对象和ROI；Fig.3保持变量与所在空间的归属。 **视觉优势：** 显式空间分区说明计算发生在哪里，而非只画一个通用扩散U-Net。

**正文依据：** PDF页3, 4，§3.1–3.3；Fig.1、3 captions。

**可迁移规则：**

- 图中明确数据所处空间，编码/解码边界不能省略。
- 同一图例符号必须对应同一个算子。
- 质量比较的ROI固定位置与尺度，让压缩损失可比。

**字体与TeX：** Fig.1图内指标约4.891 bp、列头约5.868 bp（NimbusRom及CM），Fig.3可提取标签Arial约6.124 bp；部分数学已是轮廓，不能由16个标签span推断全部可编辑。正文NimbusRom。严格TeX重建应重新排Q/K/V与变量；不能把历史小字号当新图的推荐下限。

**应避免：** 省略像素/潜空间边界，使方法看起来仍在像素域扩散。为塞入复杂架构把所有标签一律缩到论文原图最小指标字号。。

### B18 SAM 2 — ICLR 2025

来源：[论文/作者主页面](https://proceedings.iclr.cc/paper_files/paper/2025/hash/45c1f6a8cbf2da59ebf2c802b4f742cd-Abstract-Conference.html)；[实际检查PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/45c1f6a8cbf2da59ebf2c802b4f742cd-Paper-Conference.pdf)。版本：Official ICLR 2025 proceedings PDF; PDF states published as conference paper at ICLR 2025。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.4）、Fig.3（PDF p.5）。

**分类：** Fig.1任务/模型/数据总览；Fig.2交互因果分镜；Fig.3时序架构。

Fig.1将视频提示与整段分割、记忆模型、数据引擎三部分并列；猫在输入和掩码视频中保持身份，任务先于模块出现。Fig.2是清楚的交互因果分镜：同一只狗的舌头先被多次点击选中，沿时间传播后丢失，再在第三帧单击补充提示，下排恢复同一目标。蓝箭头表示帧传播，红箭头表示人工纠正，红框定位被操作的帧；对象、目标部位与观察顺序都固定，变化来自提示介入。Fig.3用同一鸡的连续帧与前景掩码说明记忆读写，淡化叠层体现时间，不把记忆库画成无关装饰。

**对象连续性：** 同一视频主体及其同一目标部位跨帧保持；纠正前后使用同一帧对齐。 **视觉优势：** 失败与补充提示后的恢复被直接并排显示，具体解释记忆如何降低交互需求。

**正文依据：** PDF页4, 5，§4 Model；Fig.1–3 captions。

**可迁移规则：**

- 交互分镜把用户介入放在可定位的时间与对象上。
- 固定主体和目标部位，避免用换图制造“改善”。
- 时间传播和人工操作使用不同箭头语义。

**字体与TeX：** 三幅图的普通get_text(dict)均无文字span；补查texttrace后，Fig.2恢复6条匿名Type3标签约7.881 bp，Fig.3恢复10条匿名Type3标签约6.553/7.489 bp，家族及原始粗斜声明仍unknown。Fig.1的trace也为空，文字可能转曲/嵌在图像中，不能测原字族字号。三图分别有284/39/92个矢量绘制项及照片raster。正文NimbusRom约10 bp仅作上下文；新图保留独立文字层，不把普通提取为空直接等同全图栅格或已转曲。

**应避免：** 用不同视频帧或不同目标部位比较纠正前后，破坏因果。根据标签外观像Times就填写Times与字号。。

### B19 XMem — ECCV 2022

来源：[论文/作者主页面](https://hkchengrex.com/XMem/)；[实际检查PDF](https://arxiv.org/pdf/2207.07115v2)。版本：arXiv:2207.07115v2, 2022-07-18; accepted ECCV 2022 per author/arXiv record。实际检查：Fig.1（PDF p.2）、Fig.2（PDF p.4）。

**分类：** Fig.1资源/质量散点；Fig.2时序架构与对象掩码。

Fig.1两张散点分别比较内存增长与短视频质量、长短视频质量，红色XMem点作为焦点；断轴、误差条和对角线各有比较含义，不能把红色点位置抽离坐标直接当作全面领先示意。Fig.2重复同一舞者的连续图像与红色目标掩码，把感官、工作、长期三类记忆放在稳定空间层级。绿色、蓝色、橙色连线保持来源，虚线更新表达条件触发，长期记忆底部遗忘循环说明持续压缩。图示对象与掩码的连续性使“长期”成为可观察的任务场景，而三种更新频率仍需正文给出。

**对象连续性：** 同一舞者的红色掩码跨帧持续；记忆来源色跨所有步骤不变。 **视觉优势：** 记忆层级与时间帧并置，把不同更新机制绑定到真实分割任务。

**正文依据：** PDF页4, 5，§3.1–3.5；Fig.1、2 captions。

**可迁移规则：**

- 资源图完整保留断轴和测量定义，不能只摘胜出点。
- 时序架构用同一对象、同一掩码角色贯穿。
- 更新条件与每帧路径使用不同线型。

**字体与TeX：** 正文CMR10约9.963 bp；Fig.1 CMR9/CMSY9约4.328 bp，Fig.2 CMUSerif/CambriaMath约4.53–5.87 bp。这是原稿最终缩放后的实测尺寸，不是适合新图的下限。严格TeX图按最终宽度布局，必要时拆图而不是继续缩小文字，保留math与serif字体模式。

**应避免：** 删去断轴后复用原散点位置。把三类记忆更新都画成每帧同一条反馈箭头。。

### B20 DragGAN — ACM SIGGRAPH 2023 Conference Proceedings

来源：[论文/作者主页面](https://vcai.mpi-inf.mpg.de/projects/DragGAN/)；[实际检查PDF](https://arxiv.org/pdf/2305.10973v2)。版本：arXiv:2305.10973v2, 2024-07-17; formal publication SIGGRAPH 2023, version date is not venue year。实际检查：Fig.1（PDF p.1）、Fig.2（PDF p.4）。

**分类：** Fig.1对象连续编辑分镜＋独立案例；Fig.2对象状态与优化流程。

Fig.1前四格始终保持同一狮子：第一轮拖动嘴部得到张嘴结果，第二轮再给目标点得到转头结果；红点表示当前handle、蓝点表示target，较亮区域表示允许移动的掩码，箭头说明执行顺序。其余猫、车、人和山峰是独立前后对，不应误连成同一故事。Fig.2进一步把同一狮子的变化放到latent code更新、motion supervision与point tracking之间，特征点随鼻子和下颌移动，更新点位置是算法的一部分而非装饰标记。这里具有对象身份、操作、状态变化与可核对目标，可作为语义漫画式科学图的直接先例，同时保持照片而不依赖手绘风格。

**对象连续性：** 主体、场景和语义部位跨格保持；红色handle随着同一部位移动，蓝色target是目标位置。 **视觉优势：** 可见动作与目标点共同表达“精确拖到哪里”，并显示跟踪为何必须跟随部位。

**正文依据：** PDF页3, 4，§3.1–3.3；Fig.1、2 captions。

**可迁移规则：**

- 语义分镜必须有稳定对象、可识别操作、可观察状态变化。
- 跟踪点角色与坐标状态分开：handle移动，target定义目标。
- 独立案例与连续编辑链用布局区分。

**字体与TeX：** 正文LinLibertineT约9.056 bp；Fig.1 ArialMT常规6.476 bp，Fig.2 Calibri约6.775/5.270 bp，小上标4.517 bp；另有大省略号。公开PDF字体不等于原始源文件可编辑。新图在TeX层放操作、变量和图例，照片/掩码单独嵌入，所有既有字体模式保持可选。

**应避免：** 多格狮子身份或背景改变，削弱“同一实例编辑”证据。把handle固定在原屏幕坐标而不跟随对象部位，画错point tracking机制。。
