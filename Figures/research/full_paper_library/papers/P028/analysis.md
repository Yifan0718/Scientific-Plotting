# P028 · iBOT: Image BERT Pre-Training with Online Tokenizer

## 文献及全文范围

Jinghao Zhou、Chen Wei、Huiyu Wang、Wei Shen、Cihang Xie、Alan Yuille、Tao Kong，ICLR2022。[固定arXiv 2111.07832v3](https://arxiv.org/abs/2111.07832v3)（2022-01-27），29页全文、参考文献及附录A–G全部阅读，源SHA-256 `fdfe7d26e8721c160cde5b4105975fb7baa3133669d2145857eeaf4b863c463f`。[官方仓库](https://github.com/bytedance/ibot)核对会议、权重和可视化方法。19幅编号图、20项编号Table（T17实为示意图）、1算法、8无编号表，共48项逐项实际显示分析。F8内表属于该整图，不另算。

## 机制与实验协议

iBOT将masked image modeling写成teacher在线tokenizer与student之间的自蒸馏。每张图两种增强视图u/v，student接收masked view，teacher接收完整view；CLS在跨view间交叉熵，patch在同view同坐标对齐且仅对masked位置计算交叉熵。teacher由student EMA并停止梯度。teacher与student各自的CLS/patch projection head共享参数，跨网络并不共享当前权重。head为带L2 bottleneck的3层MLP、8192输出维，输出soft distribution不是one-hot id。online指训练中EMA更新，不能画成每次外部检索更新的独立预训练词典。

两种loss直接相加；student及teacher的CLS/patch有独立centering与temperature配置。带multicrop时student有2个224² global与10个96² local，teacher通常仅global；local只参与CLS。随机MIM按图有.5概率不mask，有.5概率r均匀采样[.1,.5]，避免一直masked global与unmasked local分布失配。blockwise是固定论文主体的mask空间形状，“random MIM”指随机选择mask比例/是否mask，不能把它误画成后来官方更新的random spatial masking。Swin /7、/14指window而ViT /16指patch，标签必须不同。

ImageNet1k训练S800、B400、L在正文250epochs、附录T15的L为300epochs；T2的effective1000对应250×4，T1的1200对应300×4。主文报告与附录版本存在身份差异，分表保留，不能选一个偷偷覆盖另一个。IN22k B80、L50epochs。effective epochs按总crop面积估算：2+10×(96/224)^2≈3.84，再约为4；不是实测GPU时间或严格FLOPs。高分辨率87.8来自IN22k L再512 finetune，不等于224的分类点。

下游冻结kNN/linear、finetune、少标签、无监督cluster的监督阶段均明确。fine-tune S/B/L使用200/100/50epochs、不同layer decay，部分表取是否DeepSpeed中较高值。COCO Cascade Mask R-CNN 12epochs，来自ViT层4/6/8/12后接不同上下采样构成层级特征；ADE线性冻结特征与UPerNet全量finetune分开。part-wise probe以最后层多head平均CLS attention给patch排序、取top-k特征均值，并移除末LayerNorm，不能与默认CLS probe视为同一读出。

论文叙事是F1用参数—精度先给优势，F2给MIM概念小图，F3完整解释双view、双loss、在线tokenizer，表1–7给迁移强度，F4–6让局部语义可见，附录用大矩阵检查样本丰富性与训练选择。图内仅保留网络角色、端口、损失身份；全公式、mask采样、训练更新与downstream配置留TeX。

## 代码及原稿冲突闭合

官方当前main_ibot.py已逐段读iBOTLoss，文件SHA-256 `f38aebe459cd5b1c0733be30c6f42831d10b8d3a865e5e5d25f4b4a283db2625`。实现softmax/logsoftmax沿dim=-1，patch mask分母clamp(min=1)，crossview CLS与sameview patch分支清楚。A1的通用H写dim=1对[n,S²,K]不适用，零mask分母也未展示保护；新可运行模板按实际shape及官方实现修正，不能把原伪码照抄当执行验收。

源文多处数字/引用错位以原表和画面闭合：T5的32.8是ARI，NMI为78.6；T10正文79.4模型应为ViT-B，非S；附录dense matching的+0.6/+1.2是kNN，linear实际+0.9/+1.7。F14 caption把实际四行写成四列，F18 caption把实际行/组误称列且额外样本数不符；本次按画面确认布局。T15并不能支持“IN1k所有linear均好于IN22k”，L实际81.0→82.3。

## F1 · 首屏参数—线性精度优势

**观察（p1）。** 单列右侧小图，红iBOT三点连线处于上方，蓝DINO、绿MoCov3与浅蓝ResNet基线；circle/triangle区分架构，各点短方法名，x25/50/100/200/400呈对数刻度。

**迁移。** 红主线与直接点标签清楚传达小模型也强，保留同参数B的79.5vs78.2 +1.3pp锚点；图可贴正文侧边，不做空旷全页。

**核验。** 横轴参数不是FLOPs/延迟；81.0是IN1k L而82.3为IN22k L，不能把最高数移入本曲线。不同家族仅连接真实配置，不能补拟合点。

## F2 · MIM的极简概念小图

**观察（p2）。** 右侧窄图中I分两路：完整tokens进Tok.，maskedtokens进ViT，右边橙虚箭头在对应两个token位置蒸馏。

**迁移。** 把复杂算法先浓缩为一条可读关系，保留mask斜线纹理和同位对齐；后面的F3才展开双view，不让小图背负完整训练细节。

**核验。** Tok.此处泛指tokenizer，不能自动标固定DALL-E或在线iBOT；示意token数量非实际196。标准框图，不因标题机器人icon而计手绘。

## F3 · 双view双loss的完整方法图

**观察（p4）。** x分u蓝/v橙，交叉送到student/teacher token列，两个backbone各分CLS/patch head；右侧同view弯线MIM与跨view灰虚线CLS，teacher区域浅灰，EMA竖虚箭头、stopgrad斜杠。

**迁移。** 视图用蓝橙，学习角色靠位置/灰组框，loss靠线型，形成三种互不冲突的语义编码；原布局密而有层级，可保留约30计算对象而不靠巨大留白。

**核验。** 共享head必须加明确权重关系，两个head盒子不代表独立参数。MIM同坐标、CLS跨view，teacher不反传；EMA方向student→teacher。图形可独立SVG，变量由TeX层渲染，Cambria符号提取已乱码不能当可复制文字。

## F4 · 局部语义与纹理簇

**观察（p7）。** 横向4个6×6 patch-context矩阵：车灯、狗耳、条纹、卷曲表面；每个中心16²patch有橙标，周围5×context可见。

**迁移。** 统一真实context矩阵能让局部语义自己说话；每组补短标题与同尺寸示例放大，避免读者翻caption才能分辨。

**核验。** top36按该cluster confidence排序，不是随机代表性抽样；不人工替换不相似样本。展示的是patch head分布聚类而非GT语义类别。

## F5 · 局部特征收益曲线

**观察（p8）。** 两蓝线分别DINO圆点/iBOT三角，橙星为右轴Δ；x top-k 1–196的非等距log样式，左accuracy、右gain，k56附近最优。

**迁移。** 主色给iBOT、基线灰色可更明确；将Δ直接标+17.9pp at1与+5.9pp at56，或放共享x的下方差值面板，减少双轴读数负担。

**核验。** Δ是同k两方法差，不能把橙线和accuracy同轴比高低；top-k是attention选择而非GToracle。左右轴单位及k坐标真实，不能均距排后仍装数值轴。

## F6 · 多head分解的三组可视化

**观察（p8）。** 鸟、餐盘、卡车三列，上input下黑底多色attention，图块紧贴。

**迁移。** 输入/输出垂直对应无需连线，减少多余框；可以精准标鸟与枝、车轮部位，但应指向真实响应。

**核验。** 颜色表示不同heads，不能写每色一种监督类别；图中没有DINO对照，不给此图虚构横向性能声明。

## F7 · 四种multicrop计算关系

**观察（p14）。** 四面板(a–d)，浅蓝student/深蓝teacher竖条，实线CLS跨view、虚线MIM同view，local以y1…yn表示，共用底部key。

**迁移。** 相同节点位置及共享legend便于只看边差异；将线束分层走线，维持必要跨边但不加曲线装饰。

**核验。** 最终为(b)+randomMIM，不是直接(d)，也不是(c)给全部local做MIM；(e)只在F8表说明缩放设置，不伪造第五幅已存在的架构。

## F8 · 训练稳定曲线与末值表

**观察（p14）。** NMI学习曲线5条，(c)中段骤降、randomMIM顶部橙线；下表六设定kNN，71.5列浅蓝。

**迁移。** 动态曲线说明稳定性、末值表说明结果，组合有互补信息；统一突出最终策略，减少重复的(a–d)查找。

**核验。** 曲线指标NMI，表指标kNN不可混接；表(e)56.6没有对应曲线，不能按邻点捏造。横轴100训练epochs非有效crop epochs。

## F9 · 三种遮挡鲁棒性

**观察（p18）。** 一行Random/Salient/Non-salient三曲线图，iBOT橙星、Sup蓝加、iBOTlinear橙虚圆、RN50绿加；x0–1却标Information Loss(%)。

**迁移。** 同方法共享色、读出方式用线型，三面板共享legend可增字号；用可追溯的指定遮挡率优势标注。

**核验。** 0–1应标fraction，或将tick转0–100再标%；不同drop规则不同实验，不能选表现最好的一条当统一遮挡结果。曲线单次未给CI，不加显著星。

## F10 · 打乱结构的鲁棒性

**观察（p19）。** 单图延续F9四种编码，x1/4/8/16/32/64/196按非线性间隔，y0–.8，最后高打乱率急降。

**迁移。** 方法颜色/marker延续全稿，直接点注保持可读；需要明确shuffling grid定义，别用装饰拼图替代轴信息。

**核验。** grid1是不打乱，196是全部patch，保留原算法定义而不是把grid称每边196块。未报告中间值不插成密集假曲线。

## F11 · mask比例与采样区间

**观察（p21）。** 蓝kNN/橙linear两折线，部分点上标±.1/.2，其位置表示随机采样策略；中间比例表现好、.5下降。

**迁移。** 将固定ratio与随机区间分为线型或单独离散组，必要短标签直接体现采用0.3±0.2。

**核验。** ±是采样范围而非标准差/置信区间，严禁画误差棒并标不确定性。0.3±0.2对应.1–.5；不从小图估值冒充原始训练日志。

## F12 · 模型训练长度的效率证据

**观察（p21）。** 六条不同方法曲线，iBOT红圆最高，DINO蓝方、MST粉三角等；ResNet与ViT混合但legend逐一注明。

**迁移。** 主曲线红色与marker提供强焦点，可直接说300epochs77.4高于DINO800epochs77.0，随后用T19把epochs转换为实测时间。

**核验。** caption笼统写models ViT-S不覆盖ResNet基线，重写时保留各legend架构。有效epochs与actualepochs不混，时间效率不能只靠此横轴宣称。

## F13 · 高层语义的1200个patch上下文

**观察（p24）。** 4行×3大组，各10×10，共12簇1200patch-context；人发/肩臂/肘、狗耳/鼻、鸟翅、蜻蜓、车窗、建筑窗、室内与瓶等。

**迁移。** 主文选少量可读簇，完整矩阵放附录；组内0缝、组间细白线形成密度层级，保留可缩放PDF与原context资产。

**核验。** top100 confidence规则一致，中心橙patch和5×5context同规范；不能用生成图补足100张或挑掉低相似度项。整幅矩阵为1案例。

## F14 · 纹理形状颜色的补充矩阵

**观察（p25）。** 实图4行×3组，各10×10；前两行纹理，第三行曲率/直线，最后行蓝/绿/白，共1200上下文。

**迁移。** 低级与高级特征分图避免把texture全写semantic；每行短标签可提升定位，版面不需要额外背景底纹。

**核验。** 原caption将row写成column，实际按本次显示布局描述。texture来自真实cluster，不人工用色彩筛选重新组图冒充模型输出。

## F15 · 同一图像到四个代表pattern

**观察（p26）。** 上下Samoyed/Library两样本；每样本左大图4白ROI编号，右2×2 pattern矩阵标rank|cluster ID，簇内6×6。

**迁移。** 大对象+局部ROI+真实近邻族把概念解释得直接，是可借鉴的语义证据布局；两个样本共享尺寸与编号语法。

**核验。** rank0–3按attention，cluster ID不同不等于空间bbox互不重叠。中心patch匹配真实索引，右侧不是ROI放大，而是该cluster的其他样本；不要标Zoom。

## F16 · 其他tokenizer的局部模式

**观察（p27）。** 上BEiT下DINO，每行3个10×10矩阵，共600context，组名置行底；BEiT低级颜色/纹理，DINO混合细节。

**迁移。** 相同context尺度与排序规则体现对照，而不只给本文大图基线小图；真实无标签聚类比大文字断言更有说服力。

**核验。** BEiT来自DALL-E encoder，DINO用CLShead65536维处理patch；两个tokenizer空间不同，不能把cluster ID视为跨方法同类。

## F17 · CLS的整图语义簇

**观察（p27）。** 2行×3簇，每簇6×6整图，杯、钟、食物、建筑、象、龟类，共216图；无橙patch点。

**迁移。** 整图cluster与patchcluster用不同层级排版，保留同样紧凑网格但标CLS可避免误读。

**核验。** 该性质在DINO同样存在，是CLS self-distillation产生，不能当MIM独有优势。数据是图像而非网络手绘图。

## F18 · 成套attention的真实方法对照

**观察（p28）。** 上8行，左DINO右iBOT同8输入；各组1input+1合成多head图+6单head；下8行左右两组为16额外iBOT样本，总256tiles。

**迁移。** 完整矩阵保存稳定head顺序、sample ID与共享归一化，是定性复现manifest必须覆盖的密集实例；主文可只取成对几例并加同位ROI。

**核验。** 原caption称“前8列/后10列”与实图不符，按行和组修正。颜色合成与单head热图不是GTmask，不能生成残差图；同一方法不同head不能交换到最漂亮布局后不记排序。

## F19 · 两种关系的稀疏对应拼图

**观察（p29）。** 上3×3共9pair为同图增强，下4×3共12pair为同类不同实例；每pair红直线匹配，组内密排，仅两块中间共享标题。

**迁移。** 按同图/同类分组先界定任务，12条稀疏连接比密集毛线清楚；可用小端点增强定位且不覆盖特征。

**核验。** 对应来自top12 attention与feature matching，最多14×14候选；跨实例的纹理匹配不同于物理GT。保留真实增强与同类标识，不把人工选线做成模型结果。

## A1 · 双loss训练伪代码

**观察（p13）。** 整页上部TeX algorithm，蓝注释、黑公式，明确输入centers/temperatures、两view前向、teacher EMA与center更新。

**迁移。** 算法留TeX环境，方法图不用塞所有softmax和均值；公式符号与SVG变量由共同manifest约束。

**核验。** patch张量[n,S²,K]须最后维softmax，零mask要保护分母；官方实现dim=-1及clamp已核对。不可把此简化伪码当未经检查的可运行Python。

## T1 · 参数资源与冻结分类主表

**观察（p5）。** 左列大表分bigResNet/Transformer，本文多行浅蓝；Par/im/s/effectiveepoch/kNN/linear同列，IN22k用‡。

**迁移。** 本文组高亮与真实最高bold分工，突出B79.5相对DINO78.2 +1.3pp、85M对794M约9.34×少参数的具体条件。

**核验。** epoch已按crop面积折算，不是实训epochs；不同L行1200/200不可混为同数据预算。21M/Swin28M等参数不能用主文近似“10×”写精确倍数10.00。

## T2 · IN1k微调按骨架分组

**观察（p5）。** S/B/L三组，本文行浅蓝，B84.0最优；L的BEiT85.2高于iBOT84.8并正确bold。

**迁移。** 突出同骨架优势，蓝底指本文不是意味着全组最高；保留源表真胜负。

**核验。** pretrain与finetune训练长度分清，L1000effective与T1L1200不是同记录。不要把IN22k87.8写到IN1k组。

## T3 · IN22k预训练及512输入

**观察（p5）。** B83.7→84.4，L86.0→86.6与512L87.8三组关键结果；分辨率写成下标512。

**迁移。** 把224相同输入的+0.7/+0.6pp与512的最终成绩分层显示，直接短标分辨率。

**核验。** 87.8相对86.0有+1.8pp但含分辨率变化，不能归为纯算法收益；其训练数据不与T2混合。

## T4 · 少标签分类

**观察（p6）。** 6方法行、1%/10%两列，iBOT61.9/75.1浅蓝且bold，DINO60.3/74.3相邻。

**迁移。** 用+1.6/+0.8pp两条直读差值即可，不必复杂误差区；百分比标签与准确率列区分。

**核验。** 此表使用保留projection第一层的finetune协议，对照T12；不能用frozen logistic65.9替换同表61.9。

## T5 · 无监督cluster评价

**观察（p6）。** ACC/ARI/NMI/FMI四列，iBOT43.4/32.8/78.6/35.6，DINO41.4/29.8/76.8/32.8。

**迁移。** 多个聚类指标各有独立列，不画无定义综合面积；NMI +1.8pp与ARI +3.0pp均可精确直接标。

**核验。** 正文称32.8NMI错误，32.8是ARI；图注与数据表必须schema核验而不是按句子抄数。

## T6 · COCO/ADE跨任务主表

**观察（p6）。** 左右S/B骨架分表，APb/APm/mIoU明确；B额外linearseg列，本文51.2/44.2/38.3/50.0。

**迁移。** 一表展示全局与稠密能力，方法蓝底跨子表一致；B UPerNet50.0对DINO46.8 +3.2mIoU有直接锚点。

**核验。** linear frozen与UPerNet finetune不同，不能都写“无需任务训练”；监督baseline淡灰仍需可读，不可低对比隐藏。

## T7 · 六数据集的迁移

**观察（p7）。** S/B左右并排，同列CIFAR10/100/iNat18/19/Flowers/Cars；本文蓝底，多项近饱和。

**迁移。** 等列宽方便读同任务跨骨架，强点iNat18 S+1.7/B+2.0pp写短标签。

**核验。** 同模型samefinetune才算差值，99.1与99.2不能夸成大百分比改善；top1accuracy不是错误率相对降低。

## T8 · 背景遮挡域外鲁棒性分组

**观察（p8）。** 全宽两方法表，7背景变体、cleanIN9、两遮挡、IN-A/IN-C↓、cleanIN；本文多格bold，OnlyBG-T17.4低于DINO18.4。

**迁移。** 类别上层组头压缩13列仍易查；caption先写background/occlusion/shift三方面，不堆全部缩写。

**核验。** IN-C为mCE越低越好，其余accuracy向上；clean两列对应不同dataset。保留O.BT原数，不把原作者“except”防御句塞进优势caption。

## T9 · tokenizer组件矩阵

**观察（p9）。** 7行LMIM/LCLS/SH开关与kNN/linear/finetune，变动开关浅蓝；DINO/DALL-E tokenizers用○/△图例。

**迁移。** 只着色变化格有助比较，符号固定且解释贴表；MIM+CLS共享的74.2对BEiT+DINO62.7 +11.5pp突出。

**核验。** standaloneDINO tokenizer的81.7finetune高于iBOT81.5，不能把所有列标iBOTbest。无CLS29.8linear是该recipe结果，不推成一切MIM不学语义。

## T10 · multicrop拆组比较

**观察（p15）。** 左无MC、右有MC，本文S/B两行各浅蓝，w/o S76.2、B76.0；w/ S77.9、B79.4。

**迁移。** 明确MC实验因素，paired slope或紧凑两表都可；本文行高亮与最优数值区分。

**核验。** 正文79.4写S错误，应B。w/o B76.0低于MoCov3 B76.7，不能因蓝粗体当最高；此表B79.4不擅自替换主表79.5。

## T11 · 微调recipe与混合精度

**观察（p16）。** 十行编号橙字，S/B分段，epoch/layerdecay/DeepSpeed与三方法数；不同最优分布不同。

**迁移。** 编号给正文精确引用，短调参表比细节点网有效；训练时间可以另用真实walltime图。

**核验。** DS开关影响略不同，结果选best的协议要保留，不能把.1pp写统计显著。300epochSGD与100epochAdamW包含多因素，不说仅减少epochs造成增益。

## T12 · 少标签评估方式

**观察（p16）。** frozen features六行、end-to-end四行；kNN/linear/logistic与Proj.开关分明，1%最佳65.9、10%最佳75.1来自不同方式。

**迁移。** 用同方法按protocol分组直接解释选择，不能聚合出一行虚构最佳模型。

**核验。** 文字行号有误，61.9为row10不是row7；frozen65.9与finetune61.9身份固定。低标签只用于downstream，不等于pretrain只有1%图。

## T13 · 小模型稠密任务细项

**观察（p17）。** 4方法行、COCO六AP列与ADE mIoU/mAcc，S iBOT所有列bold；主表结果细化而非新独立实验。

**迁移。** 多层表头把AP50/AP75区分，不把所有列改成容易误读的雷达；参数列说明Swin/ViT不同。

**核验。** APb49.4与APb50 68.7不同，不能从较高AP50做主文总AP；分母任务不同不求平均成“overallaccuracy”。

## T14 · B模型稠密任务细项

**观察（p17）。** 4方法×10指标，linearseg/UPerNet各mIoU/mAcc，本文最后行浅蓝。

**迁移。** 与T13完全一致编码，直接突出细粒度恢复与任务头差异，不改palette。

**核验。** 所有B400pretrainepoch，51.2APb/44.2APm/50.0mIoU与T6一致；同图重复主表不能视为新增独立复现案例。

## T15 · 预训练数据与评估读出

**观察（p17）。** 每S/B/L成对IN1k/22k，epoch明显不同，L1k300与22k50；kNN在1k高，Llinear在22k82.3更高。

**迁移。** 用成对表强调数据域与模型能力交互，突出Llinear+1.3pp但不盖过kNN下降。

**核验。** 正文全称1klinear更好不成立，按每列逐值；300与正文250版本分开，不假装已确认同checkpoint。

## T16 · 检索和视频分割

**观察（p17）。** 两方法行，Oxford/Paris M/H与DAVIS三指标；DINO检索略好，J&F61.8相同，iBOT J60.4略好。

**迁移。** 同一浅蓝方法身份可以用于非最优表，可靠呈现与主论点相容的能力范围；不需要贬低本方法的尾句。

**核验。** 标“comparable retrieval”需具体数，不能宣称全任务最佳；GT首帧mask传播协议不省略成无任何监督的segmentation。

## T17 · head权重共享示意（源编号为Table）

**观察（p19）。** 实际不是数据表：vanilla/shared/semi-shared三行，每行student/teacher各CLS和patch，橙A/B/C/D颜色与字母表达同权重。

**迁移。** 字母与颜色冗余编码清楚解释参数关系，应接到F3共享头标记；标准框图可以精细紧凑，不需卡通化。

**核验。** 源正文误引Fig17，真正F17为CLS图像聚类；本库保留T17源编号防引用串图。S/T各自共享，不能让A跨teacher/student导致取消EMA。

## T18 · soft/hard与center

**观察（p19）。** 6配置+DINObaseline，centering开关、softmax/hardmax/低温softmax，本文69.1/74.2蓝底。

**迁移。** 把低温与离散分配分开两设计维，适合小matrix；直接示softmax低温比hardmaxlinear+0.9pp。

**核验。** 无center低温kNN69.4高于默认69.1，默认选择不是每指标最高；hardmax非softmax τ=0的可执行除零实现。

## T19 · 实测训练时间显存

**观察（p21）。** 5recipe行，100/300/800epochs三个time列、memory、linear300/800与finetune800；iBOT两row浅蓝。

**迁移。** 真正工程锚点：iBOT300 73.3h/77.4相对DINO800 180h/77.0，为2.46×训练时间比且+0.4pp；比effectiveepochs更直接。

**核验。** 两台8V100、batch1024；memory19.5 vs15.4实际+26.6%，不是精确25%。800time193.4vs180 +7.44%。这是训练而非推理速度。

## T20 · 离线与在线tokenizer对照

**观察（p21）。** Rand/MPP/PatchClustering/BEiT/standaloneDINO/iBOT，kNN/linear/finetune三列；本文70.3/74.8/81.5。

**迁移。** 同骨架对比tokenizer机制，冻结linear从24.2到74.8可直接读收益；fullfinetune不同逻辑保留单独列。

**核验。** MPP3bitmean、patchkmeans4096/10%data、DINOargmax token各身份不同；standalone81.7finetune仍高于本文，不硬标全优。T9不同固定/随机mask的数字不混。

## UT1 · S模型crop尺度

**观察（p14）。** s.25/.4/.32对应74/74.3/74.6，.32浅蓝；S300epochs。

**迁移。** 小表嵌正文，按s数值重新有序也需保留数据对应。

**核验。** s是面积采样界，local(.05,s)、global(s,1)不是空间区域严格不重叠。

## UT2 · B模型crop尺度

**观察（p14）。** 同三s值对应70/70.1/70.4，B50epochs，与UT1并排。

**迁移。** 同表形态表示跨规模一致选择，不需两个大型曲线。

**核验。** B50与S300不能直接当同训练长度跨骨架比较；官方readme示例s.25与附录默认.32需checkpoint args固定。

## UT3 · 末LayerNorm对线性分割

**观察（p16）。** DINO33.7→34.5、iBOT37.8→38.3四值小表，with LN两值bold。

**迁移。** 小消融直接放方法说明旁，统一LN符号。

**核验。** 这是segmentation读出，part-wiseclassification反而移除LN；不能全局把“使用LN”作统一开关。

## UT4 · 共享head的定量选择

**观察（p19）。** vanilla/shared†/semishared/semishared†/shared五列，kNN68.9/68/68.4/68.4/69.1，linear73.9/73.7/73.7/73.8/74.2。

**迁移。** 与T17架构一一对应，†只共享前2/3层用短脚注，默认浅蓝。

**核验。** 共享是网络内部CLS/patch，不能跨S/T。不同head维或初始化需固定，不能把DINOv2 untied新结论回写此版本。

## UT5 · dense matching与MIM

**观察（p20）。** DINO、pos、feat、iBOT四列，红正差蓝负差，本文+1.2kNN/+1.7linear。

**迁移。** Δ直接给强收益，符号提供灰度可读；正负不必仅靠红蓝。

**核验。** 正文将.6/1.2误说linear，按表分别为kNN；feature matching argmax应cosine similarity，文字distance不按字面选最大距离。

## UT6 · patch center与温度

**观察（p20）。** 6组合列，m′.8/.99/.999/.9等及τ′ schedules；默认.9、.04→.07为69.1/74.2。

**迁移。** 把schedule写短箭头即可，不把这些参数塞入主方法图全部端口。

**核验。** 只调patch参数，CLS参数固定DINO，teacher EMA动量与center m′是不同变量。

## UT7 · loss比例

**观察（p20）。** 三档.5/2/1对应kNN68.7/69.4/69.1与linear73.8/74.1/74.2，默认1蓝底。

**迁移。** 直接展现无需缩放也达最佳linear，避免把三点做大型花图。

**核验。** 文字说固定CLS1缩放MIM而表头写LCLS/LMIM，比例方向有符号歧义；重制可运行实验用明确L=LCLS+λLMIM，与代码lambda2一致，不颠倒标签。

## UT8 · 输出维度K

**观察（p20）。** 4096/16384/8192，kNN68.3/68.8/69.1，linear74.5/74.0/74.2，默认8192浅蓝。

**迁移。** 将选择与显存开销叙事相连，保留最小Klinear略高事实；以离散表避免乱序折线。

**核验。** K是prototype维不是类别数，8192并非两个指标都最优；未给memory原数不能自动画推测显存柱。

## 字体、密度与跨TeX组装

PDF字体实测：正文Nimbus Roman9.96bp；F1 CMR12与CMTT12约6.78bp；F3主体Cambria Math9.44/7.08，部分下标5.16、stopgrad/EMA Times New Roman4.72，在线tokenizer斜体5.31；F5仅5.14bp；F7 Cambria Math/Times8.97，变量下标6.48；F10约CMR5.75；F11约5.59，F12更小4.79。源论文用TeX正文+办公数学字体的常见混搭，不能照此宣布字体已匹配。新流程由目标TeX控制math/font，SVG保留独立文字层，尤其fs/ft、上下标、mask和CLS保证数学字形一致；保留所有字体切换，但以成稿尺寸可读性验收，不用软件默认尺寸当标准。

F3密集框图没有大面积无意义空白，带分支也保持统一主方向；F7是固定节点位置的变化对照。二者都是标准几何结构，机器人logo不改变风格。F4/F13–19的研究图密度来自“组内紧贴、组间细缝、组名共享”，是可借鉴的矩阵安排。超过千tile的大附录图需要原分辨率与可缩放PDF，主文应用更少但更大的真实代表样本，不把所有内容缩到不可辨认。F18需保持head顺序和input重复，不能为减空白把方法对照错位。

图注用动作/效果主题起句，随后给模型、数据和协议。原稿很多“not unique”“not further push”等讨论语句可留在正文对应解释，图注无需复制防御性尾巴。与TeX协同规则为：长训练recipe、loss求和、指标定义、采样规则保留正文/表注；图内只放即时可读的短变量、方向、方法名和有据收益。优势锚点必须从固定数据直接计算，图内和caption/body共享同源值，粗体规则、数据划分、crop和supervision身份都要自动核对。

真实复现需要官方checkpoint、data ID、augmentation/crop、head编号、confidence排序、matching坐标及热图归一化等资产记录；没有GT时不生成error heatmap。每幅完整编号图为一个复现单位，F13的1200patch不是1200案例。当前论文的示例输入都不是语义漫画的方法图，风格库不混淆科研输出、卡通数据与手绘说明。
