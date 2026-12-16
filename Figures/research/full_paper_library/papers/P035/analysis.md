# P035 — InstructPix2Pix: Learning to Follow Image Editing Instructions

## 全文阅读范围与来源证据

CVPR 2023 正式主稿11页，SHA256 `b551e77340b43c8974d1f5ee5b56a7645579077571e12865b5b0a0e9df2e9114`，全文含references[1]–[71]逐页读完。正式独立supplement5页，SHA256 `968ac5379c992df72fa34e7f6e5101de80e78e05583fef909a47f9f80afc75c9`，全部A、B、C.1–C.3、D、references[1]–[6]逐页读完。源网址：https://openaccess.thecvf.com/content/CVPR2023/supplemental/Brooks_InstructPix2Pix_Learning_To_CVPR_2023_supplemental.pdf 。主稿实际显示页1、3–8；supp实际显示全部5页（第1/5页用于修正抽文顺序和公式）。总计24个完整对象：主文13个figure和1个table，supp原编号F14–F23的10个figure，使用SF14–SF23唯一标识。

作者项目 https://www.instruct-pix2pix.timothybrooks.com/ 、官方代码 https://github.com/timothybrooks/instruct-pix2pix 交叉核对。代码下载和实际阅读范围另存reading evidence：`edit_cli.py`读取全部；`metrics/compute_metrics.py`读取全部；`generate_img_dataset.py`读取采样器、默认参数、成对生成及筛选相关段落；`attention.py`读取self-attention替换段落。只做语义核验，未运行模型、训练或数据生成。Formal materials status为`SEPARATELY_FULLY_READ`，supp来源SHA和visual events独立存档。

## 科学语义、版本与方法图的核心约束

方法有两个阶段。数据阶段由700个人工文本三元组微调GPT-3 Davinci，再生成454,445条指令/前后caption例子，用Stable Diffusion v1.5与修改过的Prompt-to-Prompt合成图像对；每个caption pair生成100候选，CLIP筛选后保留至多4个。454,445是论文文本语料规模，不能自动等于筛选后图像对总数。当前仓库另记已过滤发布数据规模，不能反写成论文训练时的固定数值。模型阶段微调SD图像编辑器，给noisy target latent额外拼接输入图像latent，新增卷积通道零初始化；文字条件是编辑指令，非完整输出caption。

**全文与代码闭合的关键区别：** 正文介绍原Prompt-to-Prompt时提到cross-attention，正式supp C.2说明本工作的训练数据生成改用self-attention。官方`attention.py`第175–194行以`context is None`判断self-attention，复制两caption的self-attention logits；方法复现应标“modified P2P / shared self-attention”。成对初始噪声及随机采样过程的附加噪声一致，保持图像对应关系。不能仅从正文一段泛述画错依赖。

CFG存在image和text两个scale，分解为unconditional、image-only、image+text三项，权重差分与Eq.3及官方CFGDenoiser一致；不是四个条件结果等权平均。训练时仅丢image、仅丢text、两者同时丢各5%。输入空图条件为zero latent；文本空条件为empty-text embedding。正文的“forward pass”表示不用逐例优化/反演，实际论文采样仍有100步Euler ancestral diffusion；图中不能写成单次U-Net推理。

正式supp训练10,000 steps、8×40GB A100、25.5h、batch1024、256²训练，通常512推理，F6为768宽。当前代码checkpoint名字含22000并不替代论文10,000训练设置。supp筛选image-image阈值0.75，当前生成代码默认0.7；论文定量平均2,000 edits，当前metric函数默认5,000。复原论文按固定PDF协议，重跑当前代码另列版本/参数；

## 字体、密度与公开图注的组织

正文NimbusRomNo9L约9.96bp、CM数学；F1用OpenSans Italic7.34bp，F2用OpenSans Condensed/ SemiCondensed约7.04bp，标题8.05bp；F8/F10用DejaVuSans约5.6–5.7bp，SF23约5.4bp，F9小prompt4.98bp、SF22局部仅4.06bp。原文采用不同字体来区分数据图和正文，但最小标签在最终论文栏宽已过小。复现应保留切换选择，同时统一一次成稿的字体逻辑，按实际印刷尺寸提升必要文字。紧凑不等于缩小字：原F8/F10图例占约半个可用宽度，应转直接标签/下方短图例以扩大真正的数据区。

正文负责训练过程、数学推导和完整基准协议；图中只保留指令、方法名、条件与轴标签。caption首句直接陈述图展示的优势，实验条件简短明确。已有专门诊断图F13/SF14的分析内容保留在对应章节，不把它们复制成所有teaser和性能图的防御性尾注。图文采用直接表达，科学事实精确、焦点鲜明，既不造假，也不以无关免责声明冲淡优势。

## F1 六个编辑对的首图（main p1）

**科学/视觉观察。** 3列×2行，六个input-output pair分别替换花、加烟火、换水果为蛋糕、雪景、western风格和皮夹克，共12个可见图像面板。每个pair只用一条细白分隔线，薄淡黄标题带承载自然语言指令。输入和输出在相同外框中紧密邻接，第一眼就能识别变化和保留内容。图像样本本身包含卡通、绘画、摄影，这是任务数据的多样性，不表示整幅图为手绘风格。

**复现/验收。** 精确保存每例的input/output裁切、显示比例及成对关联；分隔线固定，不移动到仅对本文有利的区域。用轻微边界/短Input→Edited标记清楚方向，指令写在独立文字层。公共caption直接强调对真实图像的指令编辑和直接采样；“无需逐例优化”可作效率事实，但不得改写“一次denoiser调用”。宽度不足时重排为2列而非继续缩7.34bp指令。完整六例是一个图，内部12面板不算12个复现。

## F2 数据生成与推理的方法图（main p3）

**科学/视觉观察。** 左侧(a)caption→GPT-3→instruction/edited caption，(b)caption pair→SD+P2P→image pair，(c)四个生成训练例；右侧(d)真实输入+指令→InstructPix2Pix→结果。灰底统一承托，浅蓝只标模型，左右区域的细分隔线明确数据阶段和推理阶段。图中的少女/马/龙与珍珠耳环图像承担具体输入输出语义，不是模型人格化漫画。

**原图可改善处。** 图面未画出(c)如何训练右侧模型，training关系靠caption；窄体Light斜体指令在7.04bp下偏弱。caption称两阶段，右面板实际上是inference，这个层级必须读全文才清楚。

**复现/验收。** 保留(a)–(d)和完整两阶段语义，增加一条带`train`短标签的(c)→model连接，或把training过程单独成小子面板；GPT-3只连数据生成，不能画到实时推理链。精确区分input caption、edit instruction、output caption三个文本角色。具体模型内部若展开，用source-verified self-attention共享、latent拼接、条件端口，不靠装饰图标增加节点。字体统一为正文兼容serif或正常字重sans，精确端口层与资产/TeX分层装配。

## F3 配对图像的attention控制（main p4）

**科学/视觉观察。** 两组各两个图像，共四张；相同horse→dragon caption pair，左侧无P2P、右侧有P2P，右侧人物姿态和场景更接近。四张紧贴、两组标签下置，足以让“对应关系”成为焦点。

**复现/验收。** `(caption_pair,condition,before_after)`清单保证同条件成对，保留两张before，不因看似重复而删掉关键对照。若给ROI，人物/地平线在两组都按同一规则定位。caption解释训练配对的一致性，方法标签说明这是本文修改的共享self-attention版本；不要由单例外推出所有内容完全不变。精确改变机制留正文，不在四小图上叠满公式。

## F4 双CFG尺度网格（main p5）

**科学/视觉观察。** 3×3图像，列sT=3/7.5/15、行sI=1.0/1.2/1.6，指令把David变成cyborg。向右编辑强度增强，向下输入结构保留更多；原图没有另放原始input。每格共边而无大留白，轴标签直接在边沿，与正文Eq.3数学一致。

**复现/验收。** 记录同一input、prompt、seed与两个guidance，不从论文未给出的seed推断“固定seed”已证实；新控制实验应显式固定seed。可在左侧增加真实input缩略图帮助评估保留程度，九原结果全部保留。数学sI/sT用TeX，参数顺序与上/下方向准确；这不是一个数值heatmap，不额外画伪颜色条。条件名称放轴边，完整公式在正文。

## F5 Mona Lisa的介质变化（main p6）

**科学/视觉观察。** 一排input+四种独立编辑（Modigliani、Miro、Egyptian sculpture、Roman marble）共五张。统一高度、窄白缝、下方短指令，让结构对应和介质变化同时可见。原图展示的是既定裁切范围，不是整幅完整Mona Lisa的所有像素。

**复现/验收。** 独立输出都连原input，不画成前一风格继续变换的链。保留脸部/肩部等共同显示范围，真实输出的结构差异不经局部修图“对齐”。短主题在图、完整原指令在TeX；若字太小改两行网格而不是加空白。公开主句强调跨介质编辑及主体辨识，不能把雕塑外观误称三维重建。

## F6 宽画幅及较高分辨率（main p6）

**科学/视觉观察。** Creation of Adam的input与两个独立结果（outer space、humans→robots），三张宽画幅同列宽、同高排列，原caption明确768 resolution。伸出的手和主体布局构成自然的对应线索，图像内容无额外边框干扰。

**复现/验收。** 维持原宽高比与共同边界，不压成长方形以塞入方格；768是展示推理条件，不暗示训练分辨率同为768。同一manifest记录256²训练与本例推理尺寸。两输出分别由原input产生；标签和caption说明条件即可。对手部等做同步放大时裁切坐标与输出变形的解释要一致，不能用非同步ROI伪造结构保留。

## F7 Abbey Road的多类型编辑（main p6）

**科学/视觉观察。** 4列×3行共12结果，涵盖地点、时代、环境、运动器具、Minecraft、雕塑、Claymation等。无重复input单元，熟悉的构图提供阅读基准，短指令贴近下缘。紧密网格与相同主体布局增强对比；原图省掉input对不熟悉原画的读者有理解成本。

**复现/验收。** 保留12条完整指令的独立ID与输出，不把不同风格当作重复seed。可增加一个共享原始input并在TeX说明所有编辑从同一input开始；按编辑类型分组时保留原顺序对照表。真实输出里人物数量或场景的差异不修补。图中像素化/黏土外观是结果类型，不是论文绘图风格应一并套用。

## F8 图像保持–编辑遵循的五曲线比较（main p7）

**科学/视觉观察。** 横轴CLIP text-image direction similarity，纵轴CLIP image similarity，两者越大越好。五条曲线为Ours、SDEdit instruction/caption、inversion+P2P instruction/caption。点是超参数扫描条件的2,000编辑均值，不是训练时间、重复seed或误差范围。固定sT=7.5，本文扫sI1.0–2.2、SDEdit strength0.3–0.9、P2P共享期0–1；整体东北方向更优，Ours覆盖更好的权衡。

**原图可改善处。** 有色背景、网格、五种近色、仅圆marker，legend占约一半宽，字5.7bp；有效数据区过小，图例成为竞争焦点。

**复现/验收。** 原数据未附精确CSV时不假造小数；读取可追溯metrics输出并逐点验证条件。图例可移下方两行或终端直接标，Ours加深加粗/独立marker，基线降低但保持可读；用简短右上方向提示和同一image-similarity处的横向收益锚点，只有原始数值支持才写精确Δ。不能按不同超参数顺序错误连线；按方法×条件来源构建曲线。只在相交覆盖区比较，不外推；图注说明更好的编辑–保持权衡。

## F9 真实图像跨方法网格（main p7）

**科学/视觉观察。** 四例×五列（Input、SDEdit、T2L、P2P+inversion、Ours）共20图，涉及Dali云、加皇冠、路通海边、客厅增卧室。baseline对应output caption，本文对应instruction；每行两种文字在图下区分。本文最后列bold方法名，空间固定、读序清楚。

**原图可改善处。** 单栏容纳20图使局部很小，caption文字约4.98bp，难辨究竟给baseline和本文什么条件。没有像素配对GT，不能把观感变成伪残差图。

**复现/验收。** 使用(sample,method,conditioning_type,prompt)绑定数据，完整文字移TeX表、图上用ID与短指令；保留baseline caption与instruction的实际区别。扩大到双栏或增加同步皇冠/床/云ROI；所有方法同视域、同插值、同变换，Ours不独享放大处理。箭头指向具体可见优势，不遮住对照差异；20主图仍必须完整。真实照片编辑与合成图编辑比较分开，别拿SF20替换某列。

## F10 数据规模与筛选消融（main p7）

**科学/视觉观察。** 四曲线为完整、no CLIP filter、10% data、1% data，固定sT、扫sI。小数据曲线偏向高图像相似/低指令方向一致性，缺filter降低保持性；不能仅挑高纵轴就称小数据更好。曲线是同一双目标权衡，不是完整配置在所有坐标点逐点支配。

**复现/验收。** 与F8共享坐标定义、图例语义和Ours颜色；四配置分别存数据规模与筛选定义，百分比基数明确。数据区扩大、去重legend；无随机seed统计不加CI。可将F8/F10组合成共享指标说明的双面板，仍保持两个原整图来源和检验单位。训练数据与条件差异放caption，图内直标完整配置的有效权衡优势。

## F11 累积多步编辑（main p8）

**科学/视觉观察。** 五张横向连续状态：原景、加train、thunderstorm、oil pastel、dark vibe；每次编辑使用前一步输出。这与P034 DreamFusion独立prompt生成的分支图不同，是真正recurrent image-editing链。淡黄小指令带跨两个阶段上沿，短空白缝维持连贯读序。

**复现/验收。** manifest显式parent_output_id→next_input_id，核对每步继承的train/天气/风格。可加细小序号与箭头，不能让标题带覆盖关键结果；保持五状态相同几何边界。方法输出本身成为语义叙事，具备漫画分镜逻辑，但边框和字仍为标准排版，不自动称为手绘。caption直接写连续指令累积编辑，算法循环与多步误差讨论留正文。

## F12 同指令的随机输出多样性（main p8）

**科学/视觉观察。** 左一input加五个race-car-video-game结果，共六张；同一corgi构图与指令，改变latent noise产生不同车/场景。与F11都一排图，但科学关系完全不同：这里每个输出都依赖同一input，彼此不递归。

**复现/验收。** 各输出存seed，重绘用共享input横括号或清楚列标题，禁止时间箭头。生成像素的卡通样式是数据，文字采用论文字体；不能因卡通就把整篇公式也变手写。一个input旁的分隔缝略大，其余样本之间紧；保留五个真实样本，不只挑看起来相似的三个冒充全阵列。

## F13 任务特定诊断例（main p8）

**科学/视觉观察。** 四对input/output共八张，对应zoom、Mars、tie blue、swap people；展示视域调整、过度场景变化、未隔离对象、交换位置四类诊断。原图用同一紧密pair结构，caption列出具体失败，缺少大红叉与泛化警告，内容定位清楚。

**复现/验收。** 忠实保存四对和指令，不重新生成“更明显的失败”，不把某对裁到看不出问题。需要时同坐标标出tie与coat差异，框色/箭头适度。该图属于对应诊断章节，分析不搬到F1/F8做免责声明尾巴；复现整论文需保留事实，新的优势首图只承载自身主张。图注可用任务/现象描述，避免把单例错误推广成未经验证的所有条件结论。

## T1 人工与GPT-3文本三元组（main p4）

**科学/视觉观察。** 两组来源，各三行示例及省略号，三个内容列为LAION caption、instruction、edited caption；左侧来源列标700人工与>450,000生成。绿底只突出GPT-3生成的instruction和edited caption，input caption仍来自真实LAION。绿色是来源编码，不是最优评分。

**复现/验收。** TeX长文本表/固定列宽保持三元组对齐，人工与生成组的区别保留，不能把整行都染绿。文字内容和标点承载任务语义，不以“更高级措辞”改写真实样本；通用规则的affirmative-writing不授权篡改原始指令。可减少重复行横线，按自然短语换行，保留稳定8bp以上正文兼容字体和长caption引用。

## SF14 生成行为的特定关联例（supp p2，原Figure14）

**科学/视觉观察。** American Gothic input和两个职业指令结果三列，是论文专门讨论数据/模型关联的例图。固定同构图与尺度直接显示职业更改同时带来的角色外观变化；这是模型结果实例，不是对真实人物的身份推断或总体频率统计。

**复现/验收。** 三个原图与原指令完整保留，input/outputs同高，不加人口比例或统计显著符号。图注限定在论文相应诊断主张，不能把这一单例泛化为模型群体偏差定量；这个科学范围写在分析，不变成全套绘图的普遍防御条款。空间关系清楚，无需装饰性警示图标。

## SF15 背景场景更换（supp p2，原Figure15）

**科学/视觉观察。** Lady in a Garden input和grocery-store结果两张大横幅，人物/裙子主体保留，环境与物体改变。宽图本身承载场景细节，正文宽度内仅两张而非强塞小方格。

**复现/验收。** 保留同比例显示、不裁掉环境替换发生处，主体区域可用同步ROI辅助，但两个完整场景必须可见。指令紧贴输出，caption只写场景转换事实；不声称每个像素未变。可以向新流程迁移“局部主体稳定+全局背景变化”的清晰布局。

## SF16 摄影与3D外观转换（supp p2，原Figure16）

**科学/视觉观察。** Van Gogh input、realistic photo、3D model appearance共三张纵幅。共同草帽和头肩结构使medium变化易读，三栏统一基线和宽度，标签约6.97bp。

**复现/验收。** 原指令中的“3D model”是二维编辑结果的外观，不能改图注声称生成可渲染mesh/真实3D资产。保持全头肩范围、原输出背景和帽子纹理；文字可上移成短列标题增加可读性，详细指令留TeX。提高字号不靠额外空旷外边界，而从图像下方已有caption区合理分配。

## SF17 局部编辑与伴随上下文（supp p3，原Figure17）

**科学/视觉观察。** 同一山湖input、加boats、山替换city skyline三图；源caption指出波纹与城市倒影一起出现。作者以真实结果呈现上下文协同，非用手绘箭头声称模型显式求解物理。

**复现/验收。** 主要ROI可以选船附近波纹和城市/倒影成对区域，三列严格同步坐标、比例，先保留整图理解因果位置。像素绝不后期补画“更正确”的倒影。caption直接指出可见伴随变化；不能写成物理一致性经过仿真认证。与方法图的物理机制符号不要混用。

## SF18 时间/光照全局改变（supp p3，原Figure18）

**科学/视觉观察。** input、midnight、sunset三张超宽城市景，反射与天色一起变化；短指令在每图下方，固定天际线呈现保持结构与改变照明的关系。

**复现/验收。** 色温/曝光改变是模型输出，排版阶段不对三图做独立色彩归一化或拉直方图，否则抹掉待展示结果。保留原像素、同宽高比例、无新增渐变背景。TeX说明三条件，图内只放短标题；结果色彩已经充足，图形系统保持中性。

## SF19 单输入的九种人物编辑（supp p3，原Figure19）

**科学/视觉观察。** 2×5共十单元：一个Girl with a Pearl Earring input+九输出，覆盖face paint、bearded man、sunglasses、age100、anime、terrifying、sad、James Bond、Dwayne Johnson。不是十个编辑；两排各五图形成高密度但清晰人物对应。

**复现/验收。** 记录input+9的数量和原指令，按固定头肩范围显示，不对仅本文结果重新修脸。多行长指令统一标签高度，避免某列caption把第二排推低；可用短标签和TeX完整语句。风格/身份指令结果是数据例，不延伸到无关图标或图中文字的漫画化。新增箭头只在确需指出局部差异时使用。

## SF20 合成图上的P2P比较（supp p4，原Figure20）

**科学/视觉观察。** 两例×三列：P2P before、P2P after、Our edits，共六图。P2P由前后caption生成，本文取第一张加instruction编辑。数据域是合成输入，不是F9的真实图像；论文结论是comparable，不能挪用真实图上的优势措辞给这一面板。

**复现/验收。** caption/input provenance绑定，不把P2P after当作ground truth。两种模型所需文本分别列清，小prompt约4.98bp应移TeX/改编号；列标题保留方法与状态。相同裁切/颜色处理，不用后处理造更大差距。真实与合成两个域可以相邻展示，但必须显式分组，整图对象仍按来源计数。

## SF21 相同指令条件下SDEdit比较（supp p4，原Figure21）

**科学/视觉观察。** 两例×三列Input、SDEdit、Ours，共六图，与主稿皇冠/bedroom样本对应。这里SDEdit输入也改为instruction，区别于F9中caption条件，补足条件类型对照。

**复现/验收。** 来源字段包含conditioning_type=instruction，防止重排时和F9 caption-conditioned baseline混淆。Input下的原caption仅说明原内容，不能误读成SDEdit输入。用ROI对比皇冠、床与原人物/家具保持；全图保留，局部放大规则同方法一致。公共caption直接突出同指令设置下的编辑效果与结构保持。

## SF22 Text2Live原论文样本比较（supp p4，原Figure22）

**科学/视觉观察。** 两行×五列共十图，两行各一个input+四结果；上Text2Live，下本文。cake→oreo/ice/brioche/spinach等。原caption说明上排来自Text2Live案例；下排通过“make it”改为指令，最后一列上写spinach moss cake、下写spinach cake，文字并非逐字相同。

**原图可改善处。** 五列在单栏极小，标签约4.06bp，方法身份靠caption说明。它展示的不是同一任务所有条件完全等价的原始统计试验。

**复现/验收。** 方法行名在左侧直接标，完整10图放双栏或分成明确对应的两个区块；逐列保存真实prompt和source paper，不为整齐擅自改文字。源图放大优先原资产，不能AI补细节；只能靠实际像素和同样插值。完整协议放TeX，图中短主题和方法名即可，保持本文优势可读而不夸大条件一致性。

## SF23 不同CLIP评估器复核（supp p4，原Figure23）

**科学/视觉观察。** 与F8同五方法和参数扫描，评估器改ViT-B/32而非主稿ViT-L/14，Ours仍呈更优权衡；x坐标范围0.025–0.125等与F8不同，不能直接把曲线叠在未分组的同轴上。不是新的训练checkpoint优劣，而是测量器变更的一致性检验。

**复现/验收。** CSV/JSON带evaluator_model、dataset、sample_ids、guidance和method，两个评估器分面或一致规范化但不混合原值。源图约5.4bp刻度和外置大图例应改善；与F8共享Ours颜色、形状和直标结构，明确评估器为面板标题。未取得原始per-example结果不新增置信区间。caption直接说独立CLIP backbone下复现相同权衡优势，不用长段防御性解释稀释结果。

## 已完成的迁移结论

本篇尤其适合校验六类常见科研图：紧密before/after首图、数据生成/推理两阶段方法图、双参数结果网格、多样性与递归编辑两种不同连线语义、定性基线阵列、双指标trade-off曲线。方法图、语义分镜、卡通任务数据须分别归类；卡通样本不会自动形成手绘论文图。空间密度遵循原图稳定对齐和小间隙，字体与关键局部可读性优先通过扩大有效数据区解决。公式、数据协议、实际代码交叉读可避免attention类型、单次推理、阈值和评估样本量被错误合并。

本篇11+5页全文与全部24对象逐项分析完成。
