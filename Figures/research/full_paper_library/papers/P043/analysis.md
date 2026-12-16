# P043 · Mastering Diverse Domains through World Models（DreamerV3 初版）

## 固定版本与真实阅读范围

已精读 arXiv:2301.04104v1（2023-01-10）38页全部文本、参考文献、附录A–W；实际显示全部19幅编号图、12张编号表及p9未编号DMLab比较图，共32项。Atari 200M的55个任务与4个汇总面板另外分四块以216dpi显示核查。PDF SHA-256：`e7c75128590e5558b6eb88b225c5d3da7953ced4de31eb2e775150960e114d94`。本文件物理页码对应该固定PDF。

来源：[固定版本](https://arxiv.org/abs/2301.04104v1)；[现作者项目页](https://danijar.com/dreamer3)。当前项目页已改为Nature版本，标题也改为Mastering Diverse Control Tasks through World Models；本次没有将后版数据、网页的未剪辑Minecraft视频或当前代码冒充已读v1补充材料。v1全部正式附录在38页内，已完整阅读。

## 科学问题与机制

论文研究如何用一套稳定的学习目标跨连续/离散动作、视觉/低维观测、稀疏/密集奖励训练世界模型智能体。它对每个任务分别从头训练，**不是一个联合训练的多任务通用模型**。表W.1的学习超参数跨域固定，但表A.1的模型大小、训练比例、并行环境数、步数预算因领域不同；附录C明确先在视觉控制和Atari200M共同调参，再迁移至其他域。

RSSM有确定性递归状态h和32组32类的离散随机状态z；后验q读取真实观测，先验p预测后续z。重建、奖励、continuation三头提供学习信号；KL balancing通过两个方向不同的stop-gradient分开训练先验与后验，并将KL低于1 nat的部分截平。分类分布混入1%均匀概率防止过度确定。symlog在零附近近似恒等、压缩正负大值；观测向量采用symlog编码/重建，奖励和critic实际用255桶的twohot symlog分类回归，不能只凭p5的简化叙述写成所有头MSE。图像观测不适用“NoObsSymlog”消融的向量变换。

actor/critic在世界模型想象出的抽象状态序列上学习；交互时直接采样actor动作，不进行在线树搜索。critic的λ-return使用当前critic，另向自身EMA输出正则化；actor用5–95百分位范围的EMA缩小大回报，分母至少1，避免放大小回报噪声。γ约0.997、λ0.95、熵系数3e−4；连续动作以随机反传估计梯度，离散动作用REINFORCE。不同网络不共享优化梯度，不能画成所有模块共同反传的单端到端损失。

Minecraft使用MineRL0.4.4/Minecraft1.11.2，64×64 RGB外加库存、历史最大库存、装备、生命/饥饿/呼吸状态；25类任务特定动作和100倍破坏速度。12个科技树里程碑每回合首次给+1，还存在生命变化±0.01塑形。40个种子各100M步，24个至少一次完成全里程碑，共50个满分回合；最早29.3M步，不能把24/40写成单回合60%成功率。17GPU天是表中的单智能体训练量级，不是40种子总实验成本。

## F1 · 多域总览与Minecraft里程碑（p1）

左侧六个小柱图以独立纵轴比较各基准，蓝色固定突出DreamerV3；右侧Minecraft以对数环境步数展示最大和平均回报，并将物品小图标放在里程碑附近。这样的首图将“广度”与“困难任务进展”结合，物品图标具有科学语义。Proprio/BSuite纵轴不从0开始，不能跨面板比较柱高倍数；各基准也不是同一个指标。Minecraft的最大曲线不代表典型回合，平均曲线明显较低。迁移应将mean/median/category mean及置信带定义写清，并保留平均与最大差异。

## F2 · 四类视觉环境（p2）

Control Suite、Atari、DMLab、Minecraft各由九个真实截图组成，观测外观由低纹理机器人到2D游戏再到3D第一视角。图承担定义任务域的作用，不是成功率图，也没有覆盖所有七个基准。小图统一尺寸和紧凑网格让域内/域间差异可比较；迁移需给小任务名或索引，避免把任何游戏截图当算法成功证据。真实场景拼图比抽象“机器人卡片”更能交代观测复杂度。

## F3 · 世界模型学习与想象学习（p3）

两部分使用相同h/z时间网格：左边每时刻有真实输入和重建，右边只有起始观测编码，此后按模型先验展开，并从抽象状态输出动作、奖励和价值。蓝encoder、紫decoder、青色递归、棋盘状分类z共同区分角色。右边第三时刻仍标r2/v2，与h3/z3不一致，是原图标签错误；迁移应依据时间索引更正并说明来源，不能照搬。图未显式画continuation头与各loss/stop-gradient，详细实现应在TeX正文或补充局部图说明，不用长段文字塞入图面。

## F4 · symlog函数（p4）

蓝symlog、青log、紫identity在同坐标系比较；负半轴与零附近行为同时可见，说明保持符号和近零尺度、压缩大值。log只定义在正值区，图中陡降不是数值不稳定的实验曲线。此图适合用精确函数代码生成，禁止用手绘近似替代数学关系。迁移应加x/y轴名、使近零区域清楚，颜色之外用线型区分。

## F5 · 开环多步预测（p5）

DMLab与Control Suite各有真实/模型两行，前5帧上下文与后45步开环预测以空隙分隔，显示时刻0、5…50。DMLab能大致维持墙面和视角变化但纹理变糊，机器人动作拓扑大致连贯；这是已知动作序列条件下的预测，不是无人提供动作的自由视频生成。迁移必须标清context与prediction边界、上下同时间列、动作条件，避免用重建帧充当远期预测质量。

## F6 · 训练比例与模型容量（p8）

左侧四任务在对数步数轴比较ratio1–64，右侧在普通步数轴比较XS–XL；相同任务排列便于横向对照。更大模型大体更快、更好，尤其DMLab Goals Small与Crafter；不同曲线终止预算不同，不能将每条末点直接当同预算比较。图注定义ratio为replayed/env steps，表A.1却明确为replayed/policy steps，二者在action repeat>1时不同，需登记而不混用。迁移应将算力成本另列，数据效率提高不等于GPU时间降低。

## U9 · DMLab均分效率小图（p9）

对数横轴从百万到百亿步，蓝色DreamerV3在约50M到达约54%，青色IMPALA需更久；水平箭头标13100%。此图是同一DMLab证据的摘要，不增加独立实验数。该比例与附录K中分母/倍数不一致，不能原样充当已核算增益。迁移应从明确的目标分数交点计算步数比，再标“倍数”；百分比提高与速度比应分开表达。

## TA1 · 各域训练配置（p18）

列出任务数、环境步数、action repeat、并行实例、train ratio、GPU天和模型大小；DMC使用S、比例512，Minecraft使用XL、比例16与16环境，BSuite是468配置各一个种子。该表是解释“固定超参数”的关键限定，而非附带信息。DMC proprio排除两个quadruped任务，因此18与20不是任意漏报。迁移应将共享学习超参数与按预算选择的运行配置分表，并明确GPU天为每个智能体。

## TB1 · 模型尺寸（p18）

XS/S/M/L/XL同时改变GRU256→4096、CNN倍率24→96、dense宽度256→1024、MLP深度1→5，参数8M→200M。F6的规模收益是整套结构缩放，不能解释为单纯加宽一层的消融。编码器stride2直至4×4，decoder逆向恢复，表与正文共同定义结构。迁移以尺寸为列是有效对照，增加参数来源范围能防止把actor/critic和world model计数混为一谈。

## FD1 · 世界模型消融（p20）

六面板依次Breakout、Montezuma、PinPad Five、稀疏Cartpole、视觉Humanoid、低维Reacher；去KL balance橙线在Breakout/Montezuma明显落后，去free bits绿线在Cartpole先学会后退化。去obs symlog红线在低维Reacher前期落后，视觉环境本来不受该向量变换影响。TargetKL紫线接近默认但引入调节机制。迁移要保持所有任务和独立纵轴，阴影的统计含义原图未完整写明，不擅补“95%CI”。

## FD2 · critic与奖励头消融（p20）

仍用六任务/相同位置，对比reward norm、连续回归、sqrt变换、slow target；PinPad的连续回归与reward norm有长期平台，默认很快到约300。slow target在不少任务近似默认，所以不能把EMA正则写成独立巨大提升；sqrt在Humanoid/Reacher早期慢。分组件分图让读者知道改动发生在哪个学习目标，迁移保持与FD1相同任务网格、只更换图例，避免图例色复用造成跨图语义误读。

## FD3 · actor归一化消融（p20）

去分母max、advantage std、return std、target entropy与默认同列；PinPad中默认约300，去max约100，其他部分接近0，稀疏Cartpole也显著分离。Humanoid等密集任务差异较小，支持该机制对稀疏探索的针对性。Reacher纵轴720起，不能与从0开始的其他面板按视觉面积比优劣。迁移应直接标注“仅缩小、不放大近零回报”的机制，并把阈值1留在公式/图注。

## FG1 · Minecraft十二种物品计数（p23）

3×4小图按科技树列出log/planks/stick/crafting table、wooden pickaxe/cobblestone/furnace/stone pickaxe、iron ore/ingot/pickaxe/diamond。木板/棍先增长后部分减少，石块/炉/石镐后期上升；铁镐/钻石仍非常稀少，钻石平均计数只有百分之几量级。纵轴是每回合物品数，不是统一成功率，不能把12面板合成同尺度排行。负方向阴影不意味着负计数。迁移应注明平滑、种子汇总与阴影定义，保留晚期里程碑稀疏性。

## FH1 · Minecraft六组开环预测（p24）

六组真值/模型配对，分别覆盖水岸夕阳、草地坑洞、夜间水岸、伐木、地下挖掘、草地动物。每组同样5帧上下文后45步预测；几何/主色和视角大体连续，动物等小物体与纹理在模型中丢失。作者“理解3D结构”的说法应限定为这些定性现象，不能证明显式三维地图或精确物体保持。迁移时保留失败细节，不用后处理锐化生成出原模型没有的结构。

## FI1 · DMLab预算内曲线（p25）

八任务加Human Mean：Apples Small/Large、Objects Few/Many、Goals Small、Nonmatching、Watermaze、Natlab Large。蓝线多数上升，Watermaze后期反而降低且波动大，不能称每任务单调学习；橙IMPALA在50M预算内多数接近初始水平。这里的Objects Few/Many/Watermaze与同页TJ1的Goals Large/Deferred Effects/Keys Doors Puzzle不同，属于明确图表任务名单不一致。迁移应先统一来源任务ID，不能仅因同页就把每个曲线末点对应到表里。

## TJ1 · DMLab分数（p25）

列同时给random/human、IMPALA50M、Dreamer50M和IMPALA10B，均分54.2%与51.3%。表支持同目标域的高数据效率，但Dreamer并未在所有任务超过IMPALA10B，如Goals Large68.1<83.1、Natlab23.1<34.7。10B/50M=200的总预算比例与达到目标分数的效率是不同量。迁移把“等预算比较”和“最终基线比较”分开列组，同时与FI1核对任务名。

## FK1 · 长预算IMPALA曲线（p26）

八格橙色曲线到10B，蓝星是Dreamer50M端点，灰水平虚线使达到同分所需步数可视化。线性横轴让50M点挤在左边，是正确数量级但不便细看，插图或对数轴可改善。原图图注说100倍，10B/50M实际200；部分曲线末值还与TJ1的IMPALA10B列不吻合，例如Goals Large曲线约30而表83.1。迁移不能把蓝星连成未经测量的完整训练曲线，数据需从版本一致的原记录重建。

## TK1 · DMLab达到目标分数的比例（p26）

表给Dreamer50M目标和IMPALA到达步数；8.0B/50M应160而印80，9.7B应194而印97，4.1B应82而印41，3.7B应74而印37，明确存在二倍分母错误。未达到目标的行标>200是删失下界，不能当精确200平均。图注称排除Nonmatching，但131.87与八行把四个>200按200代入所得131.875相符；这只是对矛盾来源的核算，不是修复后的正式结果。迁移只保留可核验步数与下界，不复用该平均效率宣称。

## FL1 · BSuite总体与能力雷达（p27）

左柱图category mean突出0.627，右雷达有basic、credit、exploration、generalization、memory、noise、scale七轴。Dreamer的credit较强，但Bootstrap DQN在exploration明显突出，因此均分优势不等于所有能力领先。多层填充遮挡且“Museli”拼写有误，迁移可改能力×算法热图/点图以保持精确比较；不根据雷达面积计算总体能力。

## TL1 · BSuite23任务（p27）

任务名与多重类别并列，再比较Muesli/Dreamer；umbrella_distract0.217→0.957、umbrella_length0.173→0.783支撑credit提升，memory_len0.609→0.478与bandit_noise0.721→0.602显示退步。deep_sea两者0，deep_sea_stochastic0→0.341，不能笼统写“解决深海探索”。一任务可属多类，category mean不等于23任务简单均值。迁移用明确多标签映射与汇总公式。

## FM1 · Crafter三层证据（p28）

上方分数柱图与奖励学习曲线，下方22项成就的对数成功率柱图；Dreamer总体分数/奖励领先模型基线，仍远离奖励图的optimal虚线。细项中收铁、造石镐/石剑/炉等更好，钻石和铁工具仍无柱；Eat Plant低于DreamerV2，不能从总分推全技能胜出。零成功无法在对数轴显示，迁移用零值符号并说明下限0.01%，避免把空白误作未测。

## TM1 · Crafter分数与奖励（p28）

Human50.5±6.8%/14.3±2.3，Dreamer14.5±1.6%/11.7±1.9；二者奖励较接近但成就覆盖分数差很大，说明单一累计回报不足以描述能力广度。LSTM-SPCNN12.1、OC-SA11.1为额外强基线，不能只看图中DreamerV2。表中未提供奖励的项为缺值而非0；±未在此固定版给出完整统计定义，分析不擅认CI。

## FN1 · 低维控制18任务曲线（p29）

18任务加median/mean，所有任务实际显示：Finger Spin/Turn、Hopper Hop和Walker Run蓝线优势较明显；Cartpole Balance/Reach类接近饱和；稀疏Cartpole和Hopper Stand的D4PG更强；Cheetah和Pendulum无一致大优势。统一配色、共享横轴500K以及末尾灰底汇总便于查阅。原图聚合曲线的部分基线末值与TO1汇总存在视觉差别，分析不由图片反推精确修正数。迁移保持每任务纵轴范围显式、不要只抽表现最好几格。

## TO1 · 低维控制分数（p30）

18行精确值加均值/中位数：Dreamer743.1/845.5最高，但稀疏Cartpole468.1低于D4PG739.6、Hopper Stand573.2低于755.4。Finger Turn Hard841.0对379.2是较大优势，指示不同任务收益不均。多处近优值都加粗，原表未解释阈值，不能将粗体直接读作统计显著或唯一最优。迁移宜显式给最优容差/区间规则。

## FP1 · 视觉控制20任务曲线（p31）

加入Quadruped Run/Walk并用1M预算，蓝线在Finger Turn、Hopper Hop、Walker Run显著较好，Quadruped两任务则橙DrQ-v2更高；Cup Catch/CURL较早达到高分，Finger Spin也不是Dreamer最好。图展示视觉输入不自动导致所有任务相同难度。底部灰底median/mean突出总体，迁移可统一任务顺序与FN1、用空格标明不存在的proprio任务，避免错配18与20的汇总。

## TQ1 · 视觉控制分数（p32）

20任务中Dreamer均值739.6、中位数808.5优于DrQ-v2的677.4/734.9，但Quadruped Walk352.6<660.3、Reacher Hard499.2<572.9。Finger Turn Hard810.8与基线220.0是主要贡献之一。表将输入模态/预算写在标题与列首，有利独立引用。迁移不要把这20行与500K proprio分数直接作模态因果对照。

## FR1 · Atari100K全26游戏曲线（p33）

26任务加Gamer Median/Mean，全格实际核查。Freeway一直0；Chopper Command从约1000下降到420；Breakout波动，Private Eye少量尖峰；Bank Heist、Pong、Qbert在有限预算出现突破，Crazy Climber/Krull较高。横轴400K环境帧=100K策略步，不是多用了4倍预算。原图最后一行Seaquest/UpNDown与汇总同为灰底，灰底不完全等于统计汇总。迁移需保持完整任务清单并统一面板背景语义。

## TS1 · Atari100K结果（p34）

表给随机/人类和五类方法，Dreamer median49%、mean112%，Freeway0而IRIS31，Assault706<1524、Demon Attack303<2034，突出有限预算的差异。**本表只有25个游戏，缺UpNDown，而FR1展示26个**；分析不虚构缺行或从图估精确值补入。表中SPR mean62/median40与TT1的70/41也不同。迁移首先验证任务集合、版本与汇总定义，再生成汇总行。

## TT1 · Atari100K协议与复杂度（p35）

将GPU天、在线规划、增强、非均匀replay、额外超参数、分辨率、生命信息、早重置与独立评估列成二元矩阵。EfficientZero190/109高于Dreamer112/49，论文没有声称本基准绝对最优；优势是较简单协议与跨域一致学习目标。GPU天依据P100慢2倍/A100快2倍换成V100，是估计而非全方法同机计时。迁移保留假设，不将勾选越少机械等同更高科学价值。

## FU1 · Atari200M全55任务与4汇总（p36）

已显示完整页并按行四块放大，全部55任务均核查。首三行：Alien接近领先；Amidar、Assault、Asterix、Asteroids更偏V2/其他基线；Atlantis/Berzerk/Bowling/Centipede的V3突出；Bank Heist/Battle Zone接近，Beam Rider后期V3/V2近，Chopper Command明显低于Rainbow，Crazy Climber/Demon Attack V2较高，Double Dunk普遍学会。中三行：Enduro/Freeway接近，Fishing Derby/V3较好；Frostbite、MsPacman、NameThisGame、Phoenix提升明显；Gopher/Gravitar/Jamesbond/Krull更偏V2，Hero偏Rainbow；IceHockey/KungFuMaster V3较强，Kangaroo接近；Montezuma突破到约2500，Pitfall仍近0，Pong饱和。末四行：PrivateEye偏Rainbow；Qbert后期V3较高但方差大；Riverraid偏Rainbow；RoadRunner/Robotank偏V2，Seaquest V3提升；Skiing均仍负且V3波动大，Solaris噪声大；SpaceInvaders/TimePilot/Tutankham/WizardOfWor/YarsRevenge有收益，StarGunner偏IQN；Tennis V3/IQN相近；UpNDown/Zaxxon偏V2，Venture V3/V2始终0，VideoPinball远落后IQN/Rainbow。

四汇总面板中V3 gamer median领先，但gamer mean和record mean低于V2，clipped record mean略优。这个完整分布直接限制“所有任务、所有统计量领先”的说法。迁移可保留小倍图作可审计附件，正文选择少量机制相关任务并附完整索引；不要用平均柱图替代全部失败证据。55格在一页使原图刻度约5.5bp，最终交付应拆页或提供可放大矢量。

## TV1 · Atari200M精确分数与不同聚合（p37）

55行、随机/玩家/纪录参考和四算法，明确200M预算。DreamerV3 median302%高于V2 219%，但mean920%低于1149%，record mean41%低于44%，clipped29%略高于28%。Centipede240525与V2 11816、Montezuma2512与79展示巨大收益；Asteroids3829与40120、RoadRunner78005与249230体现代价。各游戏奖励尺度差巨大，不能对原始分数直接平均，也不能把“纪录归一化”与“玩家归一化”互换。迁移保留参考分数、归一化公式、截断约定及精确任务集合。

## TW1 · 固定学习超参数（p38）

General、World Model、Actor Critic三块分组，符号与值并列：FIFO1e6、batch16×64、32×32离散latent、loss1/.5/.1、模型lr1e−4；想象H15、λ.95、EMA.98、actor/critic lr3e−5。正文把预测序列写T16，表H15可能为15次转移含16状态的计数区别，未查实现前不宣称确凿矛盾或擅改。统一设置不含表A.1的模型size/trainratio；迁移把两张表交叉引用，否则会误导读者所有运行预算都相同。

## 原文缺陷、阅读边界与设计决定

本固定初版存在多处直接影响复现的符号/排版问题：Eq.11将目标写成正回报减熵、又包stop-gradient，与“最大化回报并鼓励熵”及连续随机反传叙述不能直接组合成可最小化代码；附录E的NoKLBalance写成βdyn=βdyn而不是两个不同权重，TargetKL又写βpred/βrep为KL权重，NoFreeBits引用Eq.4而常数在Eq.5。它们在此明确登记，本次不将疑似正确形式冒充作者实现。F3重复r2/v2、FI1/TJ1任务名单、TK1倍数、TS1缺任务和跨表SPR值也均保留证据。

学习曲线阴影与多数表的加粗规则在此版缺少完整统计定义，不能自行赋予95%置信区间或显著性。软件图中应增加梯度边界、posterior/prior、真环境/想象的边界；通俗图用任务截图与必要数学标签解释机制，不用装饰机器人。字体提取为正文Nimbus Roman约12bp，图线/刻度DejaVu Sans，密集Atari格约5.51bp；迁移保留正文数学字体协调、提高最终面板可读字号。数值图应程序化生成，表格及任何省略任务必须由来源数据清单自动核对。
