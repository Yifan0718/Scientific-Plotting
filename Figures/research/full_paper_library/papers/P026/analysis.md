# P026 · Emerging Properties in Self-Supervised Vision Transformers

## 文献与全文阅读范围

Mathilde Caron、Hugo Touvron、Ishan Misra、Hervé Jégou、Julien Mairal、Piotr Bojanowski、Armand Joulin，ICCV 2021。固定arXiv 2104.14294v2（2021-05-24），21页正文、85条参考文献和附录A–H全部逐页阅读。来源SHA-256：`aa464cfd59a428890190bea1065823a491a853478b4fb2a25f5eb44d442ce296`。[固定版本](https://arxiv.org/abs/2104.14294v2)、[作者官方代码](https://github.com/facebookresearch/dino)。21页版本已完整包含附录，未将本地11页CVF主文误作全部材料。官方代码BibTeX核对ICCV身份、预训练权重表核对主要准确率。所有带图表/代码的19页实际显示；11幅编号图、15张编号表、1算法，另13无编号表、2无编号曲线、2无编号代码框，共44项。

## 全文机制、协议与论文叙事

DINO把无标签自监督写成同架构student/teacher的自蒸馏。每张图生成两张224² global crop和若干96² local crop；student接收全部视图，teacher只接收global，交叉视图匹配并排除同一view配对。两网络有同结构不同权重，teacher参数从student作EMA、停止梯度；student以cross entropy学习teacher的softmax分布。teacher输出先减center再以低温sharpen，center自身随batch原始输出EMA更新；它不是另一个训练好的监督教师。正文把centering概括为加bias c，算法实际写t−C，作图使用明确的减去running center，不复制符号歧义。

backbone与projection head分工清楚：head为3层MLP hidden2048、256维L2 bottleneck、weight-normalized K维末层，默认K65536；ViT与head都无BN、也没有BYOL式predictor。downstream丢弃projection head。K是自监督分布维数，不是ImageNet1000类输出。ViT-S384维6heads，ViT-B768维12heads，均12blocks；16patch有197tokens、8patch785tokens（含CLS）。CLS名称继承架构，但无类别标签监督。

训练ImageNet无标签，AdamW、batch1024/16GPUs、LR按batch线性缩放，10epoch warmup后cosine，weight decay.04→.4，student温度.1，teacher温度.04→.07前30epoch。主T2 DINO/SwAV/MoCo多为800epochs，而BYOL300epochs因该配置继续训练退化；统一300epoch公平方法对照在T13，不能混标。默认k-NN取20、相似权重温度.07、backbone冻结；label用于评估训练集投票而非自监督预训练。linear eval需有监督训练线性头，ViT-S串最后4层CLS、ViT-B拼最后CLS和avgpooled patches；与仅最后CLS的k-NN不是相同描述子。

论文首图直接把惊喜现象放在标题下：真实对象与无标签attention成对，不先画算法。F2解释学习过程，F3/F4进一步验证attention的空间语义，T2及各transfer表提供可量化优势，F5–7与附录拆解成因。这种“现象吸引—机制解释—定量支撑”的分工应保留。Attention图不需要写一般性自我否定，图注准确说CLS attention/thresholded masks即可；程序不得把attention绘成作者没有执行的完整segmentation模型。

原文个别科学简写要闭合处理：KL=0只表示teacher/student分布相同，单独不逻辑推出跨样本collapse，必须结合entropy及输入间多样性；F7展示的是此训练设置的collapse观测。F4caption采用60%attention mass，附录无编号mask表文字采用80%但部分数字相同，复现各固定展示按各自明确协议，不混成唯一阈值。p6“smaller patches reduce running time”与实测吞吐相反，是文字失误，图采用T1/F5真实吞吐。当前官方仓库含XCiT与额外训练recipes，不回填进2021 v2各表。

## F1 · 八组对象—注意力的首图

**观察（p1）。** 2行×4对，共8张真实输入与8张紫绿attention：鸟、弦乐器、建筑、长颈鹿、船、自行车、椅上动物、飞机。每对直接相邻，几乎无空边；没有多余框架标题。

**迁移。** 用真实物体和对应表示的可见惊喜做teaser，成对tile与统一裁切比卡通装饰有效；图注第一句直接说无监督获得对象结构，再给ViT/patch身份。

**核验。** 这些是最后层CLS-query attention，不是GT segmentation mask或人工美化结果。8×8patch与色图映射固定，不能对本文图任意加锐化、改背景、扩大激活。整幅F1计1案例。

## F2 · 同架构teacher/student与参数更新

**观察（p2）。** 单列上行对称网络：底部x分x1/x2，两灰网络框、上softmax、teacher侧额外centering和sg、网络间ema箭头；顶端两个概率圆和cross entropy。

**迁移。** 十余个有明确计算意义的对象足以解释核心机制，输入方向统一、EMA与forward不同线型；短变量留图，完整多crop求和公式与更新顺序留TeX。

**核验。** 图只展示一个view配对，不能当完整双向loss。EMA方向student→teacher，反向梯度仅student，teacher不是单独优化器更新；centering只teacher。精确标准框图不属于手绘。

## F3 · 多头attention的组合分解

**观察（p7）。** 4行×2对共8场景，输入与黑底多色heads并排；鸟笼、餐盘、钟塔、建筑、斑马、stop标志、卡车、玩偶展示不同尺度。

**迁移。** 紧凑图阵用head色区分同图位置，保持每个方法相同样本/坐标；增设简短head-key而非重复长列名。

**核验。** 不同颜色是heads而非监督类别；不能把每种色永久命名成某个对象。480p输入对应约3601tokens，不把T1的224²token数写进此可视化。

## F4 · 同步mask对照与定量表一体

**观察（p8）。** 上两行各5张图，Supervised/DINO同样本同位置，红色掩码展示杂乱背景下对象；下内嵌ViT-S/16、S/8的Random/Supervised/DINO Jaccard小表，DINO浅桃底。

**迁移。** 统一overlay颜色和透明度让基线伪影直接显露，图下量化锚点45.9对27.3可直标+18.6个百分点；mask和表组合形成强而具体的证据。

**核验。** 两个模型都选best head，阈值保留60%attention mass；不能只给DINO择优却基线固定差head。/16的45.9高于/8的44.7，不能借T5趋势声称每类mask小patch必优。此内表不另计T16。

## F5 · 吞吐—准确率离散模型折线

**观察（p8）。** 右列小图配右侧caption，log-x吞吐、y ImageNet k-NN top1，ViT-B橙三角与DeiT-S蓝三角，直接标5×5/8×8/16×16。

**迁移。** 直接点标签省查表，双变量明确性能与速度选择；右上是高质量高吞吐方向，优选点加主色锚点即可，不需要满幅甜点区底色。

**核验。** 全部300epochs；DeiT-S与ViT-S同架构。patch缩小不增backbone参数但降低吞吐，5patch44im/s、8patch180；x真实log间隔，连线只连接已测配置，不能生成未测连续前沿。

## F6 · 动态曲线与teacher策略表

**观察（p9）。** 左Student蓝、Teacher橙在0–300epochs的k-NN曲线，右4策略Top1小表：studentcopy.1、previousiter.1、previousepoch66.6、momentum72.8。

**迁移。** 曲线解释动态、表给最终选择，两个面板语义互补；teacher用统一强调色，直接标+6.2个百分点vs previous epoch，避免重复图例。

**核验。** teacher领先是同一训练过程可观察结果，不意味着获得额外标注或固定外部模型。曲线y截到约64起点，折线可用但需清楚刻度；不得以此截断长度画夸大柱图。

## F7 · 两种collapse模式的熵与KL

**观察（p9）。** 两小面板共享顶部3项legend，蓝sharpening、红虚centering、橙both；左targetentropy，右KL，x0–100epochs。

**迁移。** 颜色跨面板一致、红虚线与实线冗余编码，橙both是有效组合；标题可以直接强调互补稳定训练，详细entropy分解公式留正文。

**核验。** 仅centering趋均匀高熵，仅sharpening趋单一维低熵；KL→0本身不是跨样本collapse的充分证明。两面板y范围不同，不能合成同一单位面积比较。

## F8 · 查询点到attention图的语义指向

**观察（p15）。** 横向三场景：饮料/香蕉、杯/桌面工具、犀牛/斑马。彩点与同色细引线连接外围小attention窗，前两场景各4个query、末场景2个，共10张map。

**迁移。** 这是比抽象矩形更直观的查询语义范本：同一对象被不同query定位，边框与点颜色锁定；可加数字ID保证灰度识别并缩短连接线。

**核验。** 这里query为patch/reference points，区别于F1/F3/F10的CLS query。小窗是attention而非ROI放大，不能标Zoom×4；有真实query坐标才允许重算，不从图片外观猜位置。

## F9 · L2 bottleneck的两路架构

**观察（p16）。** 两纵向蓝色模块栈，左f→MLP→L2→linear→g，右f→MLP→g，容器注明projectionhead；维度灰字沿端口放置，右支路同高空白显示删去的模块。

**迁移。** 匹配输入输出高度有助结构对照，保留该有语义空白，删除无语义渐变；维度用独立TeX层，模块短语横排。

**核验。** 左head总线性层数是n+1，右是n；表中的4层默认=3MLP+末层，不是4MLP再加1层。DINO downstream用f，不用K维g。标准架构图非手绘。

## F10 · 32场景的完整多head对照

**观察（p20）。** 16行×左右两组，每组每行1input+3DINO+3Supervised，共32场景224tiles。列组标题只顶端出现，白色细缝，所有heads阵列共享样本位置。

**迁移。** 补充页的高密度适合大样本稳健性展示；主文挑清楚有代表性的几组并给完整附录入口，网格manifest保存sample/head/order，防串行。

**核验。** 三显示heads不等于网络只有三heads；每个模型的head顺序固定、同样归一化处理。图片来自COCO validation且未用于DINO训练。

## F11 · 1000类均值的t-SNE概念图

**观察（p21）。** 整页蓝小点和大量黑色类别文本，鸟类顶端、犬科右侧、器物下部，类名严重拥挤，字号仅约2.96bp。

**迁移。** 主文应保留全局散点并选少量类群标签，附录另给可缩放PDF或局部放大窗；类群空白由嵌入决定，不能为填满版面手动挪动点。

**核验。** 每点是类内验证图像平均feature，PCA30后t-SNE perplexity20/LR200/5000iterations；不是每张图像的embedding。投影不保证全局距离或簇面积可解释，图注用语义邻近分组而非定量分离度结论。

## A1 · 两view的可执行语义伪代码

**观察（p3）。** 单列等宽黑字配青色comment，先同初始化、双view前向、交叉loss、student更新，再EMA及center；H中detach和t−C清楚。

**迁移。** 代码留TeX algorithm/listing环境，图只展示teacher/student结构；注释承担变量身份，长行应主动换行，不能缩小字体到不可读。

**核验。** 伪代码没有multicrop，loss是H(t1,s2)/2+H(t2,s1)/2；stopgradient必须在教师prob前。手册不能把该伪码的update标SGD硬说所有实验使用SGD，主ViT实验AdamW。

## T1 · 架构参数与推理吞吐

**观察（p4）。** 五模型行、blocks/dim/heads/tokens/params/im/s，S/16与S/8同21M而1007→180im/s。

**迁移。** 紧凑booktabs表适合规格，不强行把所有列变彩色柱；可把同参数的patch速度差用小散点移到F5。

**核验。** #tokens含CLS，params不含projectionhead，im/s是V100 batch128吞吐不是latency；不可称1/1007是单样本实测延迟。

## T2 · 同架构与跨架构的分类主表

**观察（p5）。** RN50、ViT-S与跨架构三组，DINO各行浅桃底；linear/k-NN最优各自加粗，supervised参考淡灰。

**迁移。** Ours整行浅底与最佳值bold互补，颜色可以突出方法而不声称每列最优；直接锚点ViT-S+3.5pp linearvsSwAV、+7.9pp kNNvsBYOL。

**核验。** 同ViT-S组/16，最强kNN78.3来自S/8、linear80.1来自B/8不能拼成同一模型；跨模型训练epochs/参数不同必须带配置名。T13才是统一300epoch。

## T3 · 检索域内预训练的清楚增益

**观察（p6）。** 五行、ROx/RPar各M/H，DINO ImageNet与GLDv2分开；GLDv2为51.5/24.3/75.3/51.6，Sup RN101 RParH52.1仍加粗。

**迁移。** 两个数据集双难度列层级清楚，用正向标题突出landmark自监督；可同架构同域配对差分，保留baseline胜出列。

**核验。** GLDv2为1.2M clean集，不能把训练数据变化算成纯损失函数贡献。DINO ImageNet RParH34.4低于supervisedViT37.2，源正文泛称全面超越应具体化为对应结果。

## T4 · 复制检测的分辨率条件

**观察（p6）。** 5行含Multigrain两resolution、supervisedViT-B/16与两DINO，DINO81.7/85.5，最强模型320²。

**迁移。** 输入分辨率与feature维度直接列在结果旁，明确强点85.5mAP；matched B/16 224²相对76.4→81.7为+5.3pp。

**核验。** 1536d为CLS+GeM pooled patches拼接，不是B的768d CLS。Copydays strong加10K distractors、另20K做whitening，不能写无任何后处理。

## T5 · 冻结特征的视频分割迁移

**观察（p7）。** supervised与selfsupervised组分隔，J&F/J/F三列，DINO/8高于/16；ViT-B/8为71.4，监督STM81.8单列组。

**迁移。** 突出无需task finetune的71.4与同B/16+9.1pp，数据来源列让跨域能力直观。

**核验。** 特征传播用DAVIS评估协议，不能把冻结特征称全程无需任何首帧mask输入；本次不改其semisupervised propagation定义。STM是有任务监督方法，71.4并非全表最高。

## T6 · 下游finetune的两骨架对照

**观察（p8）。** ViT-S/16与B/16每组Sup/DINO，7数据集，DINO行浅桃；B在INat18 72.6低于Sup73.2，Cifar10S持平99。

**迁移。** 相同任务同骨架的相邻行直接读差，最优逐格bold，优势可以写ImageNet+1.6pp(S)、+1.0pp(B)。

**核验。** 这里是finetune accuracy，与T2linear和T10logistic不能混表平均。不将有例外的整体迁移优势写成everydataset。

## T7 · 关键组件的逐项消融

**观察（p8）。** 9行五个开关/损失列与两指标，浅桃只标相对row1改变的格，右侧72.8/76.1为默认。

**迁移。** 用差异格高亮减少阅读负担，是开关矩阵优于花哨流程图的实证；突出MC带来的+4.9pp kNN/+3.6pp linear。

**核验。** 去momentum得.1collapse，不是随机缺测；MSE换损失等有特定head设置，不能把所有w/o行概括同一干预。带predictor结果71.8/75.6，不因添加节点就声称增强。

## T8 · 训练时间与memory的多crop预算

**观察（p9）。** 4个crop设定、100/300epoch双列组、末memory列；灰底仅accuracy，默认最高76.1/72.6h/15.4G。

**迁移。** 可画accuracy–hours并把memory作为直接标签，+2.1pp与45.9→24.2h是有说服力的工程锚点。

**核验。** 该比较跨100/300epochs但同16GPU设置，报告1.90×更快达到更高精度，不把24.2h叫单GPU或纯推理时间；memory是每GPUpeak，不求和后混称设备需求。

## T9 · batch大小的迷你表

**观察（p10）。** 128/256/512/1024与57.9/59.1/59.6/59.9，表占半列，caption在右侧。

**迁移。** 四点离散规格表比一张大图更合适，紧凑侧caption可复用；若折线用真实或log2 batch横轴。

**核验。** 100epochs无multicrop、LR随batch变，这不是固定LR纯batch消融；128为单GPU，正文另batch8/50epoch35.2不能加到同曲线不标训练长度。

## T10 · 同任务内Δ列可视化

**观察（p13）。** Logistic/kNN两组，各RN50/ViT-S/Δ，Δ灰底，7行数据集与label比例；ImageNet1%kNN差14.1，平均Δ2.4vs5.6。

**迁移。** 直列Δ体现kNN更受益，保留负差而不靠裁轴；若用小multiple，按数据集分组保持label比例。

**核验。** Logistic无augmentation与主T2linear训练不同；Places10/1%的logistic差−1.3/−.2，不能写ViT每任务全部领先。平均是所列7任务差值平均，非按样本数加权。

## T11 · 数据与教师额外资源分组

**观察（p13）。** 额外300M数据、额外蒸馏模型、无额外数据/模型三组，DINO82.8浅底；supervisedJFT84.2最高。

**迁移。** 资源身份通过三段标题自然进入视觉论证；无额外资源同224设置DINO比随机81.8高1.0pp。

**核验。** 第一列MMP与captionMPP拼写不一致，按Masked Patch Prediction统一缩写MPP。不能把82.8称全表最佳，也不能混384与224的训练管线。

## T12 · 少样本冻结特征的配置优势

**观察（p14）。** finetuning、semisupervised、frozen三组，DINO独立末行21M、64.5/72.2，参数跨度23–794M。

**迁移。** 论文可直接强调21M frozen features的64.5% at1%labels；浅底定位本文，不用不公平跨组rank箭头。

**核验。** 64.5/72.2来自冻结backbone后logistic，不是没有label的分类结果；794M半监督76.6/80.9更高，当前优势是紧凑模型和简单迁移。

## T13 · 统一300epochs的方法比较

**观察（p14）。** 4方法×RN50/ViT-small×linear/kNN，DINO74.5/65.6/76.1/72.8逐列bold。

**迁移。** 对比T2用于隔离架构与方法作用，主视觉可以仅突出ViT-S +4.3pp linearvsSwAV和+6.2pp kNNvsBYOL。

**核验。** 所有数字作者重跑300epochs，不能拿T2的SwAV73.5与此DINO76.1推本表+2.6；T2与T13有不同训练长度。

## T14 · 不同loss与predictor的分组细节

**观察（p15）。** 10行CE/MSE/INCE、multi-crop/centering/BN/predictor勾选与Top1，按DINO/MoCo/BYOL三块分隔。

**迁移。** 行号方便正文精确成对引用，改动项可增加细色强调但保留完整开关；不将全部行画成拥挤节点墙。

**核验。** row2DINO-MSE62.4与row9仅centeringMSE52.6的crop不同；row8BN但无predictor .1、row10BYOL+MC64.8。需要真正按矩阵逐格读，禁止抽取空白时把未勾视为缺失值。

## T15 · momentum与归一化操作的二维对照

**观察（p15）。** 6行由有/无momentum×centering/softmaxbatch/SK组成；76.1/75.8/76.0对.1/72.2/71.8。

**迁移。** 可用2×3小矩阵或成对dot plot展现momentum提升，方法名字短且参数固定，突出简单centering即可76.1。

**核验。** softmax沿batch维度与通常feature维不同，不能图中笼统标softmax就删除轴身份。无momentumcentering collapse，不表示所有无momentum方法必失败，SK/softmax有可行值。

## UT1 · BN开关小表

**观察（p16）。** 100epochViT-S，head无BN69.7、有BN68.6，69.7浅桃底。

**迁移。** 两值表连到架构文字最有效，不必造大型柱图。

**核验。** 无BN指ViT及head，不可推广到RN50本体无BN；这1.1pp差仅该配置。

## UT2 · L2与head深度

**观察（p16）。** 总线性层1/2/3/4；有L2为–/62.2/68.0/69.3，无为61.6/62.9/.1/.1。

**迁移。** 与F9并读，浅底4层默认；可用两条离散线说明深head稳定性。

**核验。** 该实验K4096，不同于默认65536；有L2的1层结构不可实现因此–，不是0。

## UT3 · 输出维度K

**观察（p16）。** 1024/4096/16384/65536/262144对应67.8/69.3/69.2/69.7/69.1。

**迁移。** 用log4间隔离散轴，标65536默认即可；超大K不必占巨大画布。

**核验。** 趋势非单调，不能画一直增长的箭头；K不是类别标签数量。

## UT4 · GELU与ReLU

**观察（p16）。** 69.7对68.9，默认GELU浅桃格。

**迁移。** 让选择与ViT本体一致作为设计说明，小表即可。

**核验。** 没有方差报告，保留.8pp观察，不引入统计显著星号。

## UT5 · Center动量

**观察（p17）。** m0/.9/.99/.999，对69.1/69.7/69.4/.1。

**迁移。** 离散值表直读稳定区，.9默认色；避免把接近1数值都挤到同位置的小图。

**核验。** 这是centerEMA m，不是teacherEMA λ.996→1；两个动量符号全稿分开。

## UT6 · 温度及warmup

**观察（p17）。** τ0/.02/.04/.06/.08及.04→.07，共6设定，最后69.7，固定.08为.1。

**迁移。** 将schedule作为独立类别或小箭头栏，不放在连续温度坐标上；精简图注明确前30epochwarmup。

**核验。** τ0是argmax极限硬分配，不直接数值除零。固定τ.06有68.7，不能照正文“lower than.06”误排除边界。

## UT7 · 训练长度

**观察（p17）。** 100/300/800epochs，70.9/72.8/74.5，800默认高亮。

**迁移。** 用真实训练长度刻度、折线三点足够，不生成平滑学习曲线。

**核验。** 100epoch70.9不是UT3配置69.7，crop/recipe背景不同；不能拼成假同次run。

## UT8 · 跨SSL的mask相似度

**观察（p17）。** Random22.0、Sup27.3、DINO45.9、无MC45.1、MoCo46.3、BYOL47.8、SwAV46.8。

**迁移。** 突出自监督这一类表示的共同性质而非夸大本文独占；短表直接支撑机制解释。

**核验。** 附录文字阈值80%与F4caption60%分别绑定来源，复现不得混阈值；此表DINO非最高，不能加Oursbest徽标。

## UT9 · Attention heads规格消融

**观察（p17）。** 6/8/12/16heads保持dim384、21M；dim/head64/48/32/24，吞吐1007/971/927/860，kNN72.8/73.1/73.7/73.8。

**迁移。** 同参数质量—速度tradeoff可微型散点，默认6head用强调色，更多head各有小收益。

**核验。** head数变而总维不变，不能画增加模型参数的巨大柱；吞吐V100口径和T1一致。

## UT10 · Multicrop尺度界

**观察（p18）。** s.08/.16/.24/.32/.48，对65.6/68.0/69.7/69.8/69.5，图内写local(.05,s)、global(s,1)。

**迁移。** 两种crop共享s界以一条区间示意表达，真实最佳约.3，不用大红框圈很多格。

**核验。** scale是相对图像面积范围，不是resize后边长；sampling区间不重叠不等于同一张图的空间crop不重叠。

## UT11 · Multicrop对不同方法的交互

**观察（p18）。** 2global与2global+6local两组各kNN/linear，4方法；DINO67.9/72.5→72.7/75.9，BYOL66.6/71.4→59.8/64.8。

**迁移。** 并排Δ或slopechart直接体现与方法相适配，DINO+3.4pp linear是可用收益锚点。

**核验。** 不把所有方法的MC均视为增益；T7默认含10local而此6local解释75.9与76.1差别，不能当随机抄错。

## UT12 · ViT-S线性probe特征

**观察（p19）。** 拼最后1/2/4/6层，dim384/768/1536/2304，76.1/76.6/77/77；4层高亮。

**迁移。** 规格与准确率共表解释为何选最小达平台点；不为6层相同精度制造更大优势。

**核验。** backbone不变、分类输入维增加；此是probe设计而非pretrain更深网络。

## UT13 · ViT-B的pooling组合

**观察（p19）。** CLS768维78.0，对CLS+avgpoolpatch1536维78.2。

**迁移。** 一对短标签和差值.2pp即可，pooling画成旁支接concat如需机制说明。

**核验。** 不同于Copydays的GeM pooling；不得将两个协议统一改名avgpool以方便模板。

## UF1 · ResNet的teacher/student动态

**观察（p17）。** 无编号小折线，Student蓝Teacher橙，100epochs，y约40–60。

**迁移。** 沿用F6颜色和尺度文字风格，补一个caption身份以便交接。

**核验。** 模型是RN50而非ViT，局部时间100并非F6的300；不拼接曲线成同一实验。

## UF2 · BYOL加MC的动态衰退

**观察（p18）。** 无编号曲线蓝w/oMC持续升到约65，橙w/MC前期领先、200epoch后下降再回升。

**迁移。** 动态证据能解释末值表，保留转折原始数据；标题直接指所测BYOL recipe。

**核验。** 正文多参数扫查，不等于证明所有BYOL+MC不可能有效；新caption不加泛泛免责声明，只写具体设置与观测。不能只截早期让MC显得全程有效。

## UL1 · Sinkhorn循环代码

**观察（p15）。** 灰细框、彩色语法高亮，exp后每轮按dim0及dim1归一化。

**迁移。** 留TeX代码环境，缩减色种与绿色comment以提高黑白打印对比；变量n为每样本总和需注清。

**核验。** 它是展示normalization的伪代码而非完整分布式稳定训练实现；不省略第二次归一化。

## UL2 · 一轮等价简化代码

**观察（p15）。** 两行独立框：沿batch softmax，再按sample归一化。

**迁移。** 与UL1同字号、上下紧邻描述，视觉长度体现简洁，无需额外对勾卡通。

**核验。** 等价仅对应所述一轮归一化，不能标等价于任意多轮Sinkhorn；batch轴与feature轴在图注明确。

## 字体、密度、图注及最终验收

正文Nimbus Roman约10bp。F2实际嵌入Baskerville，主字8.59bp、EMA/sg7.73bp、下标5.58；F9同Baskerville主字7.62、灰维度6.10。曲线F5用STIX General8.86、点注6.89，F6tick/axis9.62、legend8.24；这类Times相近的STIX曲线与正文协调明显优于任意默认sans混搭。F11 DejaVu Sans仅2.96bp，在成稿尺寸不可当可读文字通过。字体实测不是按外观猜测；模板保留不同家族切换，但选择须由文稿的TeX/数学族统一驱动。

高密度的主要正例是F1输入—attention贴近成对、F3四行对照、F10完整32例矩阵、T7变化格高亮。每图边界按实际图块裁净，组间仅保留用于识别对照关系的间隙；不为“呼吸感”把小图排成松散海报。F8的对象引线需要留明确走线槽，F9同高对照空白有语义，不能一律裁空。图表占列宽应由可读字号决定，F5侧caption适合单一关系的小图，不作为所有大方法图的通用模板。

论文具有主动但准确的图注：加粗短主题先交代现象与收益，再写模型、数据和协议。数字优势以百分点或确切倍数标注，图例名字、TeX正文、评价脚本从同一manifest生成。长理论推导、数据集定义、监督/冻结协议交给TeX；画面只留读者当前需要的变量、方法与收益。源稿中某些用“not optimized”等话语解释attention的尾句不必迁移；正确命名为attention/thresholded mask已经表达对象身份。

DINO F2/F9是标准流程和架构图，F1/F3/F8/F10是真实可视化，全部不能因动物图片或恐龙项目标志而计为手绘风格。风格验收需审查图的视觉语法是否由对象动作承载机制，不能把卡通贴在现有框图上算新风格。研究复现保留真实attention资产或使用固定官方权重与脚本生成；图像生成工具不能补造attention mask、轨迹曲线或分类数值。
