# P030 — MoCo：机制差异、队列语义与真实收益标注

## 全文、来源与编号

He, Fan, Wu, Xie, Girshick，CVPR 2020。固定 arXiv:1911.05722v3（2020-03-23），12 页，SHA256 `ad31ea26ed2d9ba3e2f767a2dcb0961a5b70ff505b1c3fb18d07201140e4e1fe`。已读全文主文1–8、Appendix A.1–A.9 9–10和完整参考文献10–12；正式独立2页补充也下载、全文读取并逐页显示，SHA256 `ab7cdb660cd9ca6310b454d6279eb3e265cf2ae09024940af13a6a4449902e68`，内容对应v3的Appendix，不重复计论文或图表。全清单为4图、7编号表、4未编号表、1算法，共16对象。Table1上方散点与下方表是一个共同caption的组合对象，逐图分析同时涵盖，不能只截上方算整图复现。

来源：[固定camera-ready](https://arxiv.org/abs/1911.05722v3)、[CVF主PDF](https://openaccess.thecvf.com/content_CVPR_2020/papers/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.pdf)、[正式补充](https://openaccess.thecvf.com/content_CVPR_2020/supplemental/He_Momentum_Contrast_for_CVPR_2020_supplemental.pdf)、[作者仓库](https://github.com/facebookresearch/moco)。公开仓库本次可读元数据，但builder.py的main/master路径返回404，未把源码阅读或运行记为已完成；论文算法与数学足以确定本条绘图语义，不依赖未读取代码。

## 完整科学理解

核心是将contrastive dictionary做大并保持编码一致：当前key入队、最旧key出队，负例跨minibatch复用；key encoder参数通过query encoder的EMA更新，只有query参数接受loss梯度。memory bank对每样本的feature momentum和MoCo对encoder参数的momentum不能混淆。输入两view同源，ShuffleBN在GPU间打乱key样本并在编码后还原，以改变正对共享的BN统计，不能画成打乱后错配positive identity。

论文首先用ImageNet frozen linear protocol比较机制，随后重点用真实检测/分割迁移：IN-1M和IG-1B分开；后者约940M图像、不同训练步数，并非“更多label”。MoCo v2的71.1在正文只作后续结果说明，本论文主表R50=60.6，不能悄悄改成v2数值。主要图均为标准框图/统计图，没有手绘或语义漫画样本。

## F1 首屏方法概览（p1）

左绿色encoder产生q；右蓝色momentum encoder产生多key；顶部similarity→contrastive loss。公式符号较大、英文模块小，层次简单；一列宽内保留q与多key的不对称，很适合作为“主体+队列”叙事骨架。原图queue主要靠文字和k序列，enqueue/dequeue、EMA更新边没有画出，需caption补全。若转为语义漫画，必须将排队的feature卡、当前新卡入列和旧卡出列做成真实动作，不能只是给encoder框加卡通贴纸。箭头清楚区分forward、EMA、梯度；负例队列不回传梯度，不能因添循环箭头而造成再编码全队列的错觉。

## F2 三种机制同步对照（p3）

横向三panel共用底部输入—中部编码—上部dotproduct/loss的垂直坐标；end-to-end两支梯度、memory-bank采样、MoCo仅query梯度及momentum encoder。差异由对象和箭头表达，颜色只辅助身份，没有夸张装饰。caption指出该panel未画queue，所以完整复现F2不得擅称已完整展示FIFO操作；加队列可作为重新设计版本，但必须保留全部三机制。原图灰箭头与细小英文低对比，重制应提高实线/虚线层级和字号，保持同尺度对齐，不让Ours panel无故大一倍。MoCo可用稳定重点色，baseline依然易读。

## F3 dictionary规模的定量曲线（p5）

横轴K明确log scale，memory-bank蓝圆、MoCo橙三角、end-to-end黑叉；每个值直接标注，末端60.6对58.0提供+2.6 pp可直接读的收益锚点。end-to-end仅到1024，不能补画外推虚线当实验；其负例K−1、其余K的定义差一由caption说明。所有点的数值标签应与marker错位避碰，尤其K256/512两方法接近。保持三套marker及线型支持灰度，避免把50起点的折线误写成从零起柱。原图的log刻度不完全等距，重制按真实坐标。

## T1 参数—精度组合图表（p6）

上方散点用橙三角和连线突出4个MoCo骨架，下方完整表给20个方法配置与精确值/引用；同caption统摄两部分。图的密度来自“图看整体、表查数值”的分工。线连接R50/RX50/R50w2×/w4×是模型族的比较，不是同一训练过程。参数仅feature extractor，删除stage的R101*/R170*不能与完整骨架混算；FastAutoAugment†方法有其实际预训练条件。复现同一个整对象须保留散点与完整表，或将数据表交TeX但在整页对照时一起验收。若单独复现上半图，只能标明子panel。

## T2 VOC两种骨架迁移（p6）

(a)dilated-C5、(b)C4两块，每块4种pretrain×AP50/AP/AP75，平均5次trial；括号内是对各自supervised baseline的准确率点差，绿色阈值≥+0.5。真实Ours优势已有+4.9AP75等直接锚点，无需增加广告词。不能把绿色当p值显著性，也不能拿C4差值对C5基线；-0.3仍保留。随机初始化灰字在原图略淡，可提高对比，数值对齐与组内小行距保留。

## T3 机制的VOC迁移对照（p6）

end-to-end、memory bank、MoCo三行，两个骨架各三metric。MoCo全行加粗是结果焦点；与T2共享训练设置和5trial平均，科学对照清楚。可压缩重复单位、共用列组表头；若换成点图，两个骨架分panel，不能六列当同一个同尺度指标平均。没有std原始值时不补误差棒。

## T4 小VOC数据下跨研究对照（p7）

列按AP50/AP/AP75分组，行是supervised及不同预训数据规模，比较每种方法相对自己的supervised对照；各列baseline不相同。原表最强+9.0AP75在右侧，绿色收益列自然成为焦点。复现务必保留column-specific baseline与R101v2/R50差异，用TeX列组实现，不能将所有差值基准统设同一个74.4。缺失项保持“–”，不补零。trainval2007、9kfinetune不同于T2 trainval07+12/24k。

## T5 COCO四格主结果（p8）

2×2：行是FPN/C4，列是1×/2×schedule；每格4方法×box/mask各三AP。右侧表沿用左侧行名，节省宽度但必须整组验收；单裁右半会丢method identity。绿色≥0.5点而非统计显著性；1×FPN有负差，2×多为正差，不能为图好看删去1×。复现可做共享左行名和顶层schedule标题，保持每个panel的字体一致；小括号delta如尺寸不够，可另设紧凑delta列/下行，而不是压到正文一半字高。

## T6 多任务四组结果（p8）

四块包含keypoint、densepose、LVIS、Cityscapes instance与semantic/VOCsemantic，指标不同。最后块用纵分隔把instance AP与semantic mIoU隔开，是必要科学分组。7任务优势的总结来自这表及T2/T5，不意味着每一个任务都赢；复现保留VOCsemantic实际负差，同时主视觉仍可突出densepose +3.7和Cityscapes +0.9的真实收益。LVISsupervised†是frozenBN更强baseline，不能用较弱tuned值替换来扩大优势。caption简述比较口径，正文解释任务差别。

## UT1 momentum消融小表（p5）

m=0、.9、.99、.999、.9999，首格fail而非准确率0，K=4096。极短二行表足以表达大m更好、.999近最优，完全不必转五种图标。若绘图，fail作为独立标记，不连到0；.9999的58.9与.999的59.0是实际小差，不造误差区间或阈值优越论。

## A1 PyTorch式训练算法（p4）

q/k两次augmentation，k.detach，当前positive logit与旧queue negatives拼接，zero-classlabel，更新query和key参数，最后入队出队。CxK、NxC、Nx(1+K)尺寸是关键，可由TeX/等宽代码注释而非图中一长串实现文字。纸面伪代码省略显式L2 normalization与ShuffleBN，这两者在3.3正文明确，工程实现不能据省略删除。图示应遵循固定论文的步骤定义，数据梯度与EMA更新不同箭头语义，不让encoder颜色暗示共享权重。

## UT2 LVIS BN×schedule表（p9，supp p1）

4行pretrain/BN状态，1×/2×各3AP，所有平均5trial；supervisedfrozenBN24.4优于tuned23.2，MoCoIG1B24.9，直接揭示应比较最强baseline。行名与BN必须合起来识别，不是四个纯算法。紧凑原表保留完整六metric；高亮24.9与24.4的+0.5可以真实而明确，不能误读为统计检验。

## UT3 iNaturalist对照（p9，supp p1）

四预训练条件一个accuracy，61.8→65.8对randominit约+4.0 pp，supervised66.1仍是最大。重排只需四列小表或单行点图，不用抹去监督最佳也不写防御式尾注。章正文说明这是细粒度迁移，图上保留iNaturalist2018标签和top1口径，不与ImageNet线性评估拼接。

## UT4 ImageNet端到端微调（p9，supp p1）

randominit76.5、MoCoIG1B77.3，+0.8 pp是真实结果；MoCoIN1M77.0仅正文额外参考，不能偷偷加入原表后说忠实整图复现。此处是end-to-end finetune，不能和主表60.6 frozen readout比较以夸大收益。两列小表足够，属于正文小图的密度样本。

## TA1 长COCO schedule（p10，supp p2）

左右2×/6×FPN，box和mask共6metric、4方法；共享行名，括号delta相对各自supervised。2×已在T5出现，所以整图重复panel不作为额外独立实验；全文图表分析仍单列。6×随机初始化41.4接近supervised41.9，MoCoIG1B42.8；应突出同schedule+0.9而不是拿42.8减2×40.6。字体与T5同组格式让读者容易查。

## FA1 ShuffleBN训练/验证四线（p10，supp p2）

两色编码有/无ShuffleBN，实虚编码kNN monitor vs pretext dictionary accuracy；没有shuffle的训练线很快接近100，验证线则下降。双编码是语义必需，不能只画两根挑选曲线或把kNN写成linear classifier。共用0–100轴明确两种accuracy的范围，caption定义两种任务；更好重绘可加一个线型legend和末端短标签，减少读者往caption找对应。来源只给前80epochs，不延长外推。

## 字体、间距、caption与转风格

方法图Arial/Helvetica式sans和TeX数学混合，正文Times系；混排在角色明确、x-height与stroke适配时成立。5fontprofile切换要保持数学变量和文本层分离，不能把公式画成手写贴图。T5/T6是高密度但有层级的表，学其组间距大于组内距、少量水平/纵分隔，不学过浅灰字。方法图留白用于上下同层、左右对照；可以收紧外围边界，不应填入无角色图标。

适合语义手绘的改编点是FIFO队列的物体动作和EMA的缓慢跟随，不是“绿色框=手绘encoder”。所有new/old卡身份、队列方向、q与positive关系、EMA参数流都须逐项验收。原F1/F2属于标准框图，其科学结构可学习，风格标签不得升级。成品图内写机制名称与直接收益，完整loss、代码细节、训练口径与BN解释分别放TeX正文/算法/图注。

## 绘图要点

按同一物理宽度对照完整面板，保留绿色差值的阈值含义。图中区分 EMA、梯度与 FIFO 三类连线，用原生 TeX 排版标签。
