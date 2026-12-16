# P027 · DINOv2: Learning Robust Visual Features without Supervision

## 文献与全文阅读范围

Maxime Oquab等26位作者，TMLR 01/2024；固定arXiv 2304.07193v2（2024-02-02），32页正文、全部参考文献与附录A–C逐页全文阅读。来源SHA-256：`3add205547f3ece5fb1ac7a91720aa9fabf02d9cde29a096643ff022449f3e91`。[固定论文版本](https://arxiv.org/abs/2304.07193v2)、[作者官方仓库](https://github.com/facebookresearch/dinov2)。10幅编号图、18张编号表，共28项，所在18页全部以135dpi实际显示审查。F5内嵌两张小表属于完整F5，不拆计。

## 全文机制、协议与叙事

DINOv2的通用冻结特征来自数据整理、CLS与patch自蒸馏、稳定高效大规模训练，再蒸馏到小模型。数据管线以self-supervised ViT-H/16（ImageNet-22k）产生embedding，用Faiss检索扩充多个精选数据集，得到LVD-142M。主文约1.2B unique与附录1.3B raw→1.1B self-dedup→744M relative-dedup描述不同清理阶段，不能拼成伪精确单一序列。自去重使用copy descriptor top64近邻、cosine阈值.6构图去重；相对于评估集去重阈值.45，删除与参考图像相连的分量。大数据集采用nearest-neighbor sampling，小集采用100K-cluster检索后限制数量；最终142,109,386以T15为准。ImageNet-1k采样32邻居，ImageNet-22k及GLDv2为4邻居，不能把所有来源统一画成k=4。

CLS loss为跨view DINO交叉熵，patch loss为masked student与unmasked teacher相同位置的iBOT交叉熵；CLS/patch使用独立heads，teacher用3轮Sinkhorn-Knopp，student用softmax。KoLeo作用于L2-normalized CLS的近邻距离，权重.1，每GPU局部计算、取首个global crop，而非整个分布式batch的全局近邻。teacher从student作EMA，温度/centering语义不能直接复制DINO旧图；高分辨率适配最后10K steps到518²。普通训练224² global与98² local，蒸馏学生时取消masking/drop-path，两个global crop都用patch loss，固定g教师而另保留student EMA作最终模型，这两种教师/EMA角色必须在图上分开。

工程机制是FlashAttention、带block-diagonal mask的sequence packing、高drop-path时仅计算保留样本、FSDP。packing不会让不同crop互相attention；它把计算合批且维持独立语义。g的1536dim/24heads让head维度64，40blocks约1.1B参数。相比iBOT，同硬件实现约2×快、1/3显存是特定实现实测，不是任何模型皆有固定倍数。训练主表625K steps、AdamW、LayerScale1e-5、weight decay .04→.2、LR100K warmup；蒸馏batch2048/LR1e-3与scratch batch3072/LR3.5e-4不同。

主要评估冻结backbone，只训练线性/轻量head；图中“without supervision”指预训练，不否认有标签的downstream probe。线性probe比较13个LR、最后1/4层、是否拼patch average共52个配置，共享backbone前向；图注应准确写frozen features + linear probe。视频每样本取8帧，K400/UCF average而SSv2 concat保留顺序。segmentation的+ms同时含最后4层串联、640输入与TTA，不能简写成只有测试多尺度。depth包含1层/4层线性分类bins与DPT regression，NYU→SUN RGB-D是跨数据集迁移。

PCA先用第一分量分离前景，再对保留patch联合PCA，前三分量映射RGB；需固定basis、符号和归一化。颜色是特征投影，不是人工类别mask。patch matching依据feature欧氏距离、assignment及NMS，不能把跨物种语义匹配画成物理3D GT。全文由F1可见空间语义起势，F2广任务规模曲线建立价值，F3解释数据，消融表说明选择，F7–10展现下游与跨域结果；TeX承担训练与评估细节，画面承担对照及具体优势。

## 来源冲突的处理

本次按原表逐格重算优势，不复制正文有误的差值。T6相对iBOT的Im-A实际75.9−41.5=34.4pp、Im-R27.8pp、Sketch24.0pp；T12高低收入实际23.1pp、欧洲与非洲15.7pp，均不同于相邻正文数值。T2未整理数据ADE48.5高于LVD47.7，原表粗体应由数据重新生成。T17写ViT-B18blocks，当前作者代码vit_base明确depth12；当前文件SHA-256 `7799a260f2d7d0fe197331d08502fb8c542f9b7424723650f6a39b64fa2639ea`，当前架构图用官方12blocks，固定论文表复刻保留原始18，不将当前代码冒称2024实验的历史证明。

SUN RGB-D的CVPR2015原论文p3–4明确说明传感器室外质量不足、采集集中室内大学/住家/家具店，已核对其原始PDF（SHA-256 `ab491b1f2f968d7fc27f16bad9d5dd5c99aeec6a3bf9f78cbccc92df6faee748`，[原文](https://openaccess.thecvf.com/content_cvpr_2015/papers/Song_SUN_RGB-D_A_2015_CVPR_paper.pdf)）。因此不沿用DINOv2 p16的outdoor误写；图标也必须表现真实的室内场景。当前仓库的register版本、DINOv3和2025扩展不回填本论文无register结果。

## F1 · 跨外观对象的PCA首图

**观察（p2）。** 4列各4组input/PCA，共16输入与16黑底彩色特征图；鸟/飞机、象/雕塑、马/简笔画、车辆/卡通构成语义对应。组内图块无大留白，列间小缝。

**迁移。** 先让读者看见跨外观相似部位，短列组(a–d)与统一pair宽度即可；这是成果teaser，不必用大框复述全部网络。

**核验。** 每列共享PCA basis，正前景阈值规则固定；原文这里实为4图/列，与后文“三图”概述不一致。绘画是实验输入，不把此成果图计为手绘流程图。

## F2 · 八任务的规模与能力总览

**观察（p3）。** 2×4 small multiples，蓝DINOv2折线、橙SSL散点、粉WSL散点/最佳虚线；横轴FLOPs log10^10–10^12，各任务纵轴独立，depth RMSE向下好。

**迁移。** 主色与连线给本文明确焦点，最佳参考水平线直接解释竞争位置；各面板标↑/↓，可给关键点直接收益标签并用不同marker冗余编码。

**核验。** caption说参数scale而实际横轴FLOPs，复现轴名须按真实数据。depth不能像accuracy画向上提升箭头；没有相应逐点原数的散点不可凭视觉生成新精度。

## F3 · 数据整理的有对象含义流程

**观察（p4）。** 左未整理照片库与橙精选集，经embedding网格、重复照片红叉、query近邻检索，右组合成扩充集；竖虚线分三个步骤，少量食物/车辆图像承载删除与保留。

**迁移。** 对象状态变化比装饰图标更好解释筛选；保留真实输入、近邻与目标集合的对应，标准线条、端口与TeX文字层分离。

**核验。** 这是几何流程+真实照片，不是全图手绘。图中小样本仅机制示意，不编码142M数量；ViT-H self-supervised embedding要标清，不能误画无预训练encoder。

## F4 · 七个任务的数据×模型规模

**观察（p9）。** 一行7小图，对比蓝LVD142M与橙IN22k在L/H/g模型；各图y范围不同，仅首图有微小legend。

**迁移。** 用紧凑4+3两行可提升字号仍保持密度，统一模型横轴与跨面板色意，模型尺度作为离散类别。

**核验。** L/H/g等间距是类别，不是参数等距；不能把数据与模型共同改变的收益称单一组件效果。首legend约4.5bp需改进。

## F5 · 蒸馏把小模型推近大教师

**观察（p10）。** 左12指标radar，蓝Lscratch、橙Ldistill、红虚gteacher；各顶点标实际数，右两张8任务均值表，学生多数靠近或局部超过教师。

**迁移。** 先把同L模型的蒸馏收益作明确焦点；可改单位清楚的paired dot小图，或保留radar但补每轴尺度/方向，不用多边形面积表示综合分数。

**核验。** depth两轴需反向才能外侧表示更好；表中depth为归一化聚合不是原始meter。Oxford-H Ldistill52.6高于g52.1；不同表协议数字不混取。两内表属于F5整体。

## F6 · 短高分辨率适配的效果

**观察（p10）。** 两个面板分别ImageNet/ADE，eval resolution横轴；224训练橙点虚、416训练粉虚、224→416蓝实，底部共享legend。

**迁移。** 蓝曲线连续强调短适配实现接近高分辨率全程训练的效果，连线与颜色双编码；图内留分辨率短语，额外训练10K在caption。

**核验。** 这是ViT-L/16 ImageNet1k消融224→416，与最终g的518不同；eval resolution与train resolution分开，不把数据resize后处理当训练适配。

## F7 · 严格同步的稠密结果对比

**观察（p17）。** 4数据集行×左右2个样本组，每组Input/OpenCLIP-G/DINOv2-g三列，共8样本24tiles；ADE为彩色mask，其余热色depth，模型列名只在底部出现。

**迁移。** 保留统一列序与坐标，房间椅子和物体边界是可见收益锚点；若加ROI，所有方法共用bbox和比例，颜色范围及原图比例同条件。

**核验。** 使用linear probe的真实输出，不混DPT或Mask2Former结果；没有GT列，不编造error heatmap。depth色阶需记录同样本同范围，seg类别颜色同映射，禁止独立美化本文图。

## F8 · 域外艺术与动物输入的输出阵列

**观察（p17）。** 3行×左右两组，每组input/depth/seg，共6例18tiles；包括室内素描、绘画和狗，画面密度高且无重复长标签。

**迁移。** 跨风格输入直接证明特征可用场景，列身份可补一组简短标题；不为每幅画加装饰框。

**核验。** 此图仅DINOv2，不能在caption写比某基线更好；艺术图是数据并非本图手绘风格。黑色细小类别文字嵌入raster，要分离成可读矢量标签或删去非必要细标签。

## F9 · 二十例共同PCA的密集展示

**观察（p18）。** 5行×4组，每组真实或卡通动物输入与PCA紧贴，共20例40tiles；单马、马群、狗、绵羊、牛等横跨尺度和外观。

**迁移。** 多场景统一变换展示稳定视觉现象，组间细缝、组内零缝的层级值得迁移；长说明留caption。

**核验。** caption联合所有图的patch做PCA，不能各样本单独转轴调色后声称对应部位一致。黑背景是前景筛选结果而非真实深度/类别，图块不单独算复现案例。

## F10 · 跨对象的稀疏语义连线

**观察（p19）。** 4个语义组呈2×2，每组2对，共8对：车辆、鸟/飞机、象、绘画/动物；彩色稀疏直线连接每对匹配点，组名位于下缘。

**迁移。** 保留稀疏点与清楚连线让跨域结构可读，颜色只表示match identity；必要时点加小编号，避免大箭头覆盖关键部位。

**核验。** 匹配来自patch feature assignment与NMS，不能人工移动端点追求美观；跨鸟/飞机是语义部位，不是同物体几何ground truth。绘画输入不能作为手绘机制图计数。

## T1 · 逐步累积的训练改进

**观察（p8）。** iBOT原始/复现后逐行加LayerScale、128K、KoLeo、SwiGLU、patch14、EMA、warmup、batch、SK、untiedheads；结果旁绿↑红↓标相邻变化。

**迁移。** 用累计步骤突出技术组成，可把重点收敛为从74.5到82.0kNN的+7.5pp；变化箭头加符号而不只靠红绿。

**核验。** 这是累积实验而非独立w/o消融。linear最高84.7在batch步骤，最终untied84.5，不能把最终配置所有指标都标最高；原始72.9/82.3与复现74.5/83.2分开。

## T2 · 数据整理的跨任务收益

**观察（p8）。** 4个数据源行×7任务，LVD142M在多数列加粗，ADE却48.5uncurated高于47.7LVD，原粗体有误。

**迁移。** 数据范围与训练预算固定后，主焦点为LVD相对uncurated Im-A +14.5pp/iNat18 +14.3pp，数值由表自动生成。

**核验。** 所有方法同iters但少于最终训练且无highres；不拿此85.8当最终g86.5。逐列max检查必须覆盖原论文粗体，可靠来源也会排版误标。

## T3 · 两个正交组件的双任务小表

**观察（p9）。** (a)KoLeo两行和(b)MIM两行并排，每表OxfordM与ADE两列；KoLeo检索55.6→63.9，MIM分割44.2→47.1。

**迁移。** 双面板分别聚焦组件对应的收益+8.3pp与+2.9pp，短标题解释目标，少量数字胜过大型饼图。

**核验。** KoLeo的ADE47.2→47.1、MIM检索64.3→63.9有小下降；保留完整结果而caption强调目标任务收益即可，不加笼统防御尾句。

## T4 · 冻结特征的分类主表

**观察（p12）。** WSL/SSL两组，Data与Text sup.列紧贴模型，kNN与linear子列含val/ReaL/V2；DINOv2四规模在底部分组。

**迁移。** 强调g86.5linear/89.6ReaL/78.4V2，模型身份与监督资源自然进入表头；Ours整组可轻底色，不把所有格强制bold。

**核验。** ViT-L/g kNN同83.5；不同模型最大值不可拼接成新模型。OpenCLIP/EVA使用text、DINOv2无text指预训练，评估头仍有标签。当前register g87.1不替换此86.5。

## T5 · 冻结与微调的直接差值

**观察（p12）。** 224/448两行，Linear/Fine-tuned/Δ三列，86.5→88.5 +2.0、86.7→88.9 +2.2。

**迁移。** Δ列就是有据的直接收益锚点，保留小表紧凑即可，不强行转复杂图。

**核验。** 这是有监督finetune与frozen probe比较，精度单位百分点；448线性86.7不是224主表86.5。

## T6 · 域泛化四指标

**观察（p13）。** Im-A/R/C/Sketch共4列，C标题有↓；OpenCLIP在R/Sketch最佳，g在A/C最佳；按SSL骨架规模顺排。

**迁移。** 显式方向和逐列bold支撑优势，适合分面图而非把错误率与准确率混同一柱组。

**核验。** 由原数重算g vs iBOT：A+34.4pp、R+27.8pp、C−15.7、Sketch+24.0pp，不沿用正文失配的+29.6/+22.1/+23.0。

## T7 · 图像和视频下游任务

**观察（p13）。** 三image列与三video列上方分组；g在iNat18/21、K400/UCF最优，Places由OpenCLIP、SSv2由iBOT38.7最佳。

**迁移。** 同一表容纳多任务但组边界清楚，主焦点可为iNat18/21相对OpenCLIP+8.6/+9.7pp。

**核验。** gSSv2为38.3，不能照正文概括所有SSL新SOTA；视频K400+0.1/UCF+0.5pp顺序不能照错误句子调换。

## T8 · 十二细粒度分类的全宽表

**观察（p14）。** 12任务加Avg列，共14信息列；书写缩名统一，本文四规模最下，逐任务最佳bold而非统一加粗整行。

**迁移。** 平均92.1可作汇总，强项Aircraft87.2相对iBOT72.4 +14.8pp用直接标注；完整任务表放TeX而非缩进图里。

**核验。** CUB替代未完全可用Birdsnap；linear logistic基于预计算features。Avg算术平均不等于合并样本accuracy，不能把不同dataset含义隐藏到单个总柱。

## T9 · 检索任务的多层列头

**观察（p14）。** Oxford/Paris各M/H，Met的GAP/GAP-/ACC与AmsterTime mAP，模型列成对，DINOv2-L在多列高于g。

**迁移。** 同基线同列可突出OxfordH54.0vs19.7 +34.3pp；保留难度和指标层级，不为缩短列名删除M/H。

**核验。** 模型大并不保证每项最好，L与g不可合并为一个Ours混值；F5OxfordLdistill52.6不同于本表54.0，不跨表选高值后标同设置。

## T10 · 分割探针的三数据集

**观察（p15）。** 每dataset两列lin/+ms，顶端括号另列SOTA参考；L在ADE+ms53.1略高g53.0，其余g多最优。

**迁移。** 两个probe模式作为成对列，突出g49.0vsOpenCLIP39.3 +9.7pp lin，不让更复杂头的成绩覆盖简单线性主张。

**核验。** +ms同时改变层串联、分辨率与TTA；caption另列Mask2Former+adapter60.2是第三设置，不能填入53.0同列。括号SOTA不同任务训练范式须身份保留。

## T11 · 三种深度头与跨数据集迁移

**观察（p16）。** NYU/KITTI/NYU→SUN各lin1/lin4/DPT，九指标列；g行全列最优，顶端SOTA参考另用括号。

**迁移。** 每数据集同色或同列组，明确RMSE↓；以NYU DPT .414→.279为具体改善，单位和测距范围不被平均掩盖。

**核验。** gKITTI2.11与参考2.10接近但不是超越，不能图标写全面SOTA。SUN为室内跨数据集，不使用室外图标；不同数据集RMSE不可直接求无定义总均值。

## T12 · 收入和地域分组表现

**观察（p19）。** 2方法行，低/中/高收入与4地区，DINOv2全部值更高；无多余颜色和显著标记。

**迁移。** 七组paired dots可直看各组提升，Ours一致主色并保留各组标签；无需把人群图标当装饰。

**核验。** 实际高低收入差90.5−67.4=23.1pp、Europe−Africa89.7−74.0=15.7pp，原相邻正文31.7/25.7与表不符，图数由表计算；固定DollarStreet协议。

## T13 · 多标签关联的分组统计

**观察（p20）。** SEER/DINOv2各4关联行，gender×skintone四列与age四列；Human和Possibly-Human数值可合计超过100。

**迁移。** 类别作为行、群体作为列能直接核对，保留0.2与0.1小数；可用非堆叠点图表示稀疏小概率。

**核验。** top5中概率≥.1可多标签，不能改成100%stacked chart。2955图像与619类head，群体为self-reported；0.2不能为视觉干净而四舍五入成0。

## T14 · 可复算的训练能耗估计

**观察（p20）。** 单行列出A100-40GB、400W、22016GPU-hours、PUE1.1、9.7MWh、3.7tCO2eq。

**迁移。** 输入假设与结果同表，读者可复算；单位写进列头，不需用大地球卡通填空。

**核验。** 22016×.4kW×1.1=9.686MWh，再×.385kg/kWh=3.729t；这是一次预训练估计，不是全项目0.5–1kt或实测电表值。主段80GB/表40GB差异按表固定身份。

## T15 · 数据构成的完整台账

**观察（p30）。** 27来源/处理行，任务分组、数据split、原images、retrieval类型、retrieved、final六列；末合计142109386。

**迁移。** 紧凑booktabs保留每步数量，可配可加总flow/Sankey但宽度必须由final真实数驱动；列对齐比彩色大片更清楚。

**核验。** retrieved并非final，去重与截取后数字不同；AmsterTime960K/830K不是统一1M。表中无CIFAR两行，不能因T18标勾而编造其构成数量。

## T16 · 蒸馏与从零训练的超参

**观察（p31）。** 5行模型，Drop-rate/LR/Batch三列；distill为0/1e-3/2048，scratch.4/3.5e-4/3072。

**迁移。** 分组表让哪些设定随训练方式改变一眼可见，长共用schedule留caption或正文，方法图只写两种训练角色。

**核验。** 蒸馏用固定大教师，另外EMA student为最终模型，不照全表统一teacher momentum文本画成教师跟随小学生更新。所有625K iterations不是625K epochs。

## T17 · 骨架规格与论文代码差异

**观察（p31）。** 维度/heads/blocks/FFN四列；g1536/24/40/SwiGLU，蒸馏L为MLP、scratchL为SwiGLU，B的blocks印成18。

**迁移。** 规格可直接用TeX表，图只保留尺寸改变处；同维L不同FFN需带scratch/distilled身份。

**核验。** 当前作者vit_base代码depth12与表18冲突，记录双方来源。新官方模型图按代码12，历史表复刻不得偷偷改源数又宣称完全一致；未运行历史checkpoint不捏造其内部depth验收。

## T18 · 数据集角色矩阵

**观察（p32）。** 40项数据集，各有pretrain-as-is/retrieval/eval三列绿勾红叉与task/citation；按任务横线分组，整页紧凑。

**迁移。** 二元角色矩阵有助对照数据用途；shape已提供冗余，不只依赖红绿；全套引用保留在TeX或随表清单。

**核验。** 勾选以dataset级别，具体train/eval split要和T15/附录核对，不能推论同一图像泄漏。CIFAR10/100在此retrieval勾选但T15无构成行，复现组成不补假数。

## 字体、间距、图注与验收规则

嵌入字体实测：正文Latin Modern Roman10约9.96bp；F2 STIX General7.00bp，指数4.90；F3 STIX Two Text8.00bp；F4刻度7.00但legend4.50；F5 radar文字5.16、右内表LM Roman8.42；T16/T17 LM Roman8.97。STIX与Latin Modern并非同一族，仍比任意默认sans协调；新模板可以保留STIX/LM/Times等切换，主选择由目标TeX的正文字体与数学配置驱动，禁止在稿件排版末端随意混多个serif。F4微小legend和F5小顶点数是源图可改进处，不能因为名论文就按缩小字号照搬。F7/F8内图标签已rasterize，不能从PDF外观武断声明其字体名；重排时使用独立矢量文字层。

密度学习来自F1、F7–10的pair网格：组内紧贴、组间小而稳定、模型名共享，所有图块在源比例和真实内容边界内安排。F4一行七图密度高但legend太小，调整为两行时以字号和相邻关系驱动，不能把整页排成七个孤立海报。T15/T18信息多而层级清楚，适合整页表；无需把每行改为巨大图标。图下caption与表后说明由TeX控制，不重复嵌进SVG。图内保留任务、方法、单位、必要短收益，标题先说研究动作或效果，不加泛化免责尾句。

全图核验包括：输入资产同一sample、同ROI、同resize、同颜色归一化；PCA共享basis/符号；match端点由实际特征生成；预训练、linear、finetune及register版本身份一致；加粗与Δ从数据计算；accuracy与RMSE方向一致；训练FLOPs/参数和吞吐不混；图注精度数字与TeX同源。优势用可复算的具体锚点表达，方法名可突出而最优数值按真实列排序。

本论文没有手绘方法流程图。F1/F8/F9/F10含艺术输入、卡通输入和儿童画，只证明模型在这些输入的表示；F3是带真实图像的标准几何流程。风格验收必须按画面的组织语法分类，不能将输入素材有卡通外观误判为方法图的手绘风格。
