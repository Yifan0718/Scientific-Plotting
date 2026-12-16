# P084 — Visual resemblance and interaction history jointly constrain pictorial meaning

## 正文与正式补充材料

Hawkins, Sano, Goodman, Fan，Nature Communications 2023，DOI 10.1038/s41467-023-37737-w。主文固定作者PDF https://cogtoolslab.github.io/pdf/hawkins_natcomms_2023.pdf ，13页，SHA256 `419321ba19d5f7c9a53b0a1fafa214f34fea9c222ab8cd82319748af113c7d4f`。已读全部13页（含Methods、84条参考文献、许可）；实际看主文p2–8，8张图，无编号表。正式Supplementary Materials 12页（4图、Methods、Note1、References）全部读，p2–5图全部实际看。正式Reporting Summary为2页扫描PDF，两页均实际看并读完。

官方Nature/PMC记录 https://pmc.ncbi.nlm.nih.gov/articles/PMC10110538/ 列MOESM1和MOESM2；Springer CDN返回503、PMC PDF返回验证HTML后，通过Europe PMC官方归档接口 https://www.ebi.ac.uk/europepmc/webservices/rest/PMC10110538/supplementaryFiles 成功取得原补充ZIP。两份PDF的SHA和逐页事件保存在analysis.json中。下载和渲染仅是准备；本文记录对应实际阅读。

## 核心机制与源差异的可执行处理

共同交流史使同一双方的图形逐次简化且更有一致性，不同双方对同一对象的图形反而分化。可识别性并未完全转为任意约定：留下的部位对当前候选集合仍有诊断力。主实验viewer可看实时笔迹并提前作答；内部replication由sketcher点击完成后呈现静态图，因此两者不是相同显示条件。4个repeated对象8次、4个control对象2次，pre8+中间6×4+post8=40试次。yoked保持某一原互动的40幅，shuffled从10个互动各取4幅，仍保留repetition位置；“shuffled”不是把时间打乱。

正式文字人数存在不一致：main body将130人称65 dyads，而Methods/补充写66；首实验也有138人/69 dyads与排除说明的口径差。实际读取作者仓库 https://github.com/hawkrobe/graphical_conventions 的analysis.Rmd、extract_features.py、embeddings.py及BIS CSV，后者首实验2680行/67唯一gameID、replication2640行/66唯一gameID，恰为每dyad40行。精确重绘采用数据驱动的分析样本N（67/66），招募N仅按各来源原话记录，不臆造消失样本原因。代码/数据下载SHA另存，不声称已跑完整模型。

VGG名称同样以实现闭合：extract_features.py默认layer_ind=5，输出FEATURES_vgg_FC6；embeddings.py中5返回classifier第一Linear+ReLU的4096维x_linear1，6才是下一FC。正文/补充把fc6写成second fully-connected或penultimate不准确。复现写“VGG-19 FC6 (first fully connected activation, 4096D)”并锁定该实现，不照抄错误层序。

BIS为z(accuracy)−z(RT)并相对first baseline；analysis.Rmd先按gameID、condition、repetition聚合，再participant/dyad级bootstrap1000次产生95%CI，不能把40trial当40独立受试。主图的均值、误差带与补充Bayesian mixed-effects后验区间分开，CI标签不能混用。Supplementary Note1的对象解码32.7%±6.08%是5fold间SD、chance6.25%，不是主图误差条。

## F1 — 真实草图演变六行阵列（主文p2）

六行每行一个对象渲染+8次真实草图，同一物体可在不同行属于不同双方；横向表示时间，纵向不是方法排名。第一组/第二组重复对象的不同轨迹直接展示“同一物体可发展不同约定”。每列canvas相同，粗细和空白都是实测笔迹，不能自动center-crop每格后声称形状越来越大/小。保留对象与草图身份、序列及原始笔迹。紧密等宽小格和少量repetition文字提供信息密度，勿在每格添加大卡片或阴影。caption负责解释重复互动与简化，图内留次数和对象即可。

## F2 — 对象、交流漫画、时序和控制实验（主文p3）

A16把真实椅子分成两个8对象集合；B蓝色SKETCHER、红色VIEWER通过屏幕共同完成选择，sketcher想象目标并动笔，viewer看画、选择实际四候选。这里颜色与P082角色颜色不同，不能给全库强行定义“蓝色永远接收方”。漫画成功来自动作和可见信息的非对称性，不是小人装饰框图。C明确pre8、六组4 repeated、post8；D横向repetitions纵向original sketchers，yoked沿同一行取图，shuffled跨行但同列取图。若把D画成随机打乱时间，将破坏实验。重绘可缩短段落，把A/B/C/D作为四个紧凑语义区，保留screen、手笔、候选对象、同列约束；详细trial数放TeX caption/Methods。

## F3 — 重复收益与个体配对（主文p4）

A深蓝repeated8次、灰control只在pre/post，灰线连接两点不意味着中间6点已测；纵轴relative efficiency而非accuracy，首点归零。B同一dyad的control/repeated末次改善配对，浅灰线是个体、粗深色点线是聚合。保留所有个体关系，不选正向线突出优势。95%CI和主趋势可直接聚焦，结论可用“Repeated interaction increases communicative efficiency”而不用免责声明压尾。字体是清晰sans，细轴和对比度分层有效；淡线不可淡到最终栏宽完全不可见。

## F4 — 笔画、内部一致性和跨双方分化（主文p5）

A8次stroke count下降；B七组successive-pair correlation总体升但最后局部回落需保留；C八次between-interaction correlation下降。B/C虽都相关，单位分别是相邻草图pair与跨双方同对象，不能共享“similarity improvement”箭头。窄三面板各用自己的合理范围，点/区间不必零起；相关轴截取须保留刻度。用颜色/面板标题直接强调三个互补机制，不能把B/C反向数据镜像成统一向上。数据小数与误差区间从作者文件计算而非截图猜。

## F5 — shared history的三组性能对照（主文p6）

Acommunication深蓝、yoked浅蓝、shuffled绿色，三条95%CI阴影自然重叠，不加白描边抹除不确定性；B同一来源sketcher关联三组表现，不是三组相同真人同时完成全部任务。曲线展示exposure收益，communication/yoked较shuffled有更快增益。主实验与replication在communication-vs-yoked上不同：补充报告rep无显著交互；不能把主图与rep统计拼成一张“统一结论”图。深浅蓝在灰度可能近似，需要直接标签/点型。主趋势占据主要版面，caption写条件差别与CI，图内不塞完整控制说明。

## F6 — 诊断力的对象空间测量（主文p7）

A16椅子的灰度diagnosticity地图，2×8紧密排列；亮处是人类判为区分候选的区域，非残差/错误热图。B每行pre/post草图→对象对应区域→二值drawn mask；C同一个对象上binary mask与graded diagnosticity相乘得到加权区域，再在drawn区域内求均值。所有层必须同分辨率、同视点、同像素坐标。不要为好看把每张自动裁紧再叠合，不使用全canvas均值稀释诊断性。绿色覆盖和黑底灰度各自有明确操作含义，不是风格染色。TeX承载公式/定义，图内保留操作符、对象与区域。

## F7 — 两点交互的直接证据（主文p8）

pre/post两点repeated蓝上升、control灰下降；纵轴mean diagnosticity约.3–.4是点区间而非截轴柱。显示95%bootstrap CI、共用同一预后跨度，重点是phase×condition交互，不只挑repeated自身前后。图紧凑而不拥挤，两条线直接承担比较；可在TeX中写增益数值而不把尚未计算的百分比画上。标题和caption肯定表达诊断细节保留，统计口径留正文。

## F8 — resemblance到convention的概念谱（主文p8）

鸟照片、逐步简化线稿、古文字鸟形、漢字“鳥”沿双向维度并置。它是概念谱，不是实验追踪的进化史，也不是所有符号由同一路径演化。原字体字形/古文字图像就是比较对象，不能用系统fallback生成另一字形。漫画线稿可矢量重建，但照片/历史符号要保留原来源和精确形状。统一视觉中线和按形态所需的等视觉面积间距，使图紧凑；别把照片/文字符号全塞到巨大统一方框内。

## SF1 — 两种annotation界面（补充p2）

A左目标椅右当前stroke高亮绿色，下方8幅历史草图与选中第8框；受试可跨历史查看，不能复现成只有孤立stroke。B左target右foil，画最不同部分而非相同部分；continue/clear paint是实际界面证据，不应改成“AI训练”。白底、圆角画布用于操作区边界，细框不过度卡片化。两个界面足以解释方法，长指令可留截图，重绘概念版则由TeX caption承接原任务语句。

## SF2 — accuracy与logged RT的12面板（补充p3）

左右分original/internal replication，每组3列communication/yoked/shuffled×两行accuracy/logRT。重复实线、control虚线，control只有pre/post两个端点；灰/粉/绿的条件色不同主F5，跨图复现应明确重新统一映射或严格原样，不半改。accuracy随rep上升、logRT下降，纵轴刻度分original/rep有差异，不能不标尺就比较斜率。共用行标签和紧贴小面板提高密度；原字体过小，可在双栏全宽重排为2×6保留所有12项。logRT单位为毫秒的自然对数，不能改成秒或线性时间。

## SF3 — pairwise诊断图聚合矩阵（补充p4）

4target行×4foil列，对角空黑块是自比较缺项，不是零诊断力；每行只合并另三foils，右侧是灰度聚合。source图同一chair不同foil亮区不同，不能先按颜色rank聚合。上列小渲染与左行小渲染双索引非常节省空间，单一细竖线分隔aggregated，优于五张大卡片。彩色热图到灰度聚合是视觉编码变化，原caption无色条数值不补假定scale；复现应从标注计数确定norm并写入配置。

## SF4 — replication核心两图（补充p5）

左窄图8个stroke均值点与95%CI、下降拟合线，右较宽图relative efficiency和control pre/post对照。面积分配追随横轴/解释任务，左可窄但标签不能压扁。正文补充在静态呈现下也见stroke下降，这与实时实验提前停止因素构成实证区分。右图灰control线仍只有两实测端点，不能在每个中间repetition插入误差条。

## U1 — Reporting Summary双页表单与补充模型公式

Reporting Summary两页原扫描逐栏读：伦理StanfordIRB、MTurk随机dyad、2018/2019/2020各阶段收集、5个通信参与者和22识别者排除、11断线session；与主文逐实验数不直接机械相减。该表单不是可复现的论文结果表，计非编号listing。原表格式信息可用TeX文字记录，不必当主图素材。补充mixed-effects公式应在TeX展示并保留poly/随机效应/monotonic不同设定；不能画成同一统计流程而省略分析单位。

## 字体、密度与最终制作规则

本文主文/图多为期刊sans；正式补充用LaTeX衬线正文与sans图内，是混搭有效范例。图形不需要跟正文强制同一家族，数学记号应由论文TeX导出，图内功能标签使用可嵌入并测过字宽的字体。F1/F2/F6/SF3给出高密度而可读的四种真实布局：序列、角色漫画、像素对齐操作、双索引矩阵。关键空白是对象轮廓与箭头端点的可分离空间；整页空白不是图内优雅标准。验收同时看最终栏宽、同对象身份、实验边界和亮区含义。借鉴漫画必须保留动作中承载的信息差；卡通角色覆盖在普通流程框上不算这种风格复现。
