# P053 · PaLM-E 全文与逐图表分析

## 来源、阅读范围与正式材料

Danny Driess、Fei Xia、Mehdi S. M. Sajjadi、Corey Lynch 等 22 位作者，*PaLM-E: An Embodied Multimodal Language Model*，arXiv:2303.03378v1，2023-03-06。固定版本：https://arxiv.org/abs/2303.03378v1；官方项目：https://palm-e.github.io/ 。PDF SHA256：`535cc3c7fe1ae7428b9ac7d6a3738a0529975aadc372b2229ea0cb2ce724576a`。

实际读完 PDF 全部 18 页：方法、实验、讨论、参考文献以及 A 数据混合、B 环境、C 语言评估、D failure/affordance、E 图像归属。实际显示图表所在 1、2、6、7、8、9、14、15、16、17、18 页，确认 8 图、10 表，完整多面板图计为一项。项目页核查到 paper、demo 与示例，未列出另一份正式补充 PDF；本记录覆盖主文内全部附录，未把网页视频称为已观看。图像归属包含篮球图片 CC-BY-2.0 与第一人称视频获作者许可；不能把下载论文等同取得全部照片的再发布许可。

## 全文机制、指标和结论边界

PaLM-E 将传感输入直接映射到已有 LLM 的连续 embedding 空间，与普通文本 token 交错组成 multimodal sentence；不是先把全部视觉内容变为自然语言再交给规划器。每个观测可以产生多个向量，位置编码沿用 LLM，图像向量可出现在句子不同位置。自回归输出仍然是文本；机器人执行依赖既有 low-level policy/planner，把语言子目标转为动作，再将新图像反馈用于重新规划。主图里的 Control 方块不能删除后把语言模型声称为直接输出末端位姿。

编码器包括状态 MLP、ViT/affine projector、带 GT instance mask 的 object-centric ViT，以及无监督新视角训练获得 object slots 的 OSRT；entity referral 用 obj_j 标签连接输入对象与输出决策，低层也要认识这些标签。OSRT 与 LLM 冻结时只训练接口 MLP；其他试验可能训练全部模块，冻结/非冻结不能混成一种配置。12B=8B+4B、84B=62B+22B、562B=540B+22B，是语言与视觉规模之和。损失只覆盖目标文本 token，不在输入图像 embedding 上定义离散 token 交叉熵。

full mixture 中机器人采样约 8.9%，余量主要视觉语言；“少量机器人数据”不等于模型只用少量总训练数据。TAMP、Language-Table 与 mobile manipulation 的监督、指标和真实/模拟范围不同。TAMP 少样本每个 p1/p2 各 320 个规划样例，实体表示尤其有效；全数据有 96,000 scenes。Language-Table 表 2 是模拟：task1 validation accuracy，task2/3 各 80 rollouts 的成功率，另有真实闭环定性序列。移动机器人 affordance/failure 用 F1，长程执行只有定性例示，不能借 F1 画成端到端任务成功率。全混合与预训练一起变化的总览不隔离单一因果效应；图 4 才拆出部分条件。

562B 在该版本所列 OK-VQA 上 66.1，不能推为所有视觉语言任务均最优；VQAv2 和 COCO 对 PaLI 仍较低。NLG 遗忘用相对原 PaLM 的比例下降，8B→12B 约 87.3%，540B→562B 约 3.9%；表 8 写 -3.8%，是版本内展示精度差异，复现需注明。模型输出中的“我搜索了”只是生成文本，不是工具调用证据；多图、CoT 和机器人主动性是选例展示，不提供这些能力的总体可靠率。

## F1 · 中心模型与五类用途（PDF 1）

中心横向 token 流使用橙色文本、蓝色图像、绿色其他 embedding，并用独立 ViT、未知模态 encoder 到同一 LLM；周边 mobile、TAMP、tabletop、VQA/caption、language 五类例子形成能力地图。下方文本输出连至 Control，保留高层语言到低层执行的层级。图内浅灰细字在双栏整宽已偏小，强项是颜色把异构输入统一到相同 token 排列，改进应增强文字对比与保留输出方向，而不是删掉低层接口。图注承担通用模型定义，正文给 embedding、loss、训练配置，照片只是任务示例不编码评估数量。

## F2 · 视觉语言能力案例拼版（PDF 2）

各圆角标题按笑话、CoT、机器人感知规划、主动性、物理预测、空间定位、多图关系、OCR-free 数学和第一人称问答分区；每区有实图和 prompt/answer，蓝色占位符把文本与图片连接。多图差异和带时间照片必须成组保留，不能裁去参照图。原拼版密度高、浅灰 prompt 与小照片难看清，适合通栏和另附全文转录；输出包括不确定语句与多余烘焙步骤，复现不应润色成更准确答案。优势是具体输入输出可核查，限制是精选样例不是统计成绩；图注应标模型、zero/few-shot 条件，正文解释何谓单图训练后多图输入。

## F3 · 跨域迁移总览（PDF 6）

三个单域组各一根柱，full mixture 组三色并列，底部机器人缩略图辅助定位；蓝/红/黄分别 TAMP、Language-Table、SayCan affordance。纵轴写 success rate or accuracy，实际 affordance 来源是 F1，必须按原表补清，不能把三色算一个同质平均值。对比同时包含从零训练与 PaLM/ViT 预训练、数据混合变化，图上底注提示这个条件差异。可迁移是“环境图标+配对比较+对应原表”，不应将高度差全部归因于一个变量。窄栏标签及底部说明过小，宜加宽或减少重复文字但不删条件。

## F4 · TAMP 少样本训练消融（PDF 7）

五条水平蓝柱从 0 到 100%，数值直接写柱内，finetune/full mixture 94.9%、single 48.6%、no pretrain 42.9%、frozen/full 74.3%、frozen/single 31.8%。嵌入式折线括号说明 without pretraining 归属 single-robot 对照，文字缩进不能在重排时丢失。指标是 p1/p2 均值，1% 指 TAMP 数据比例而非所有 mixture 只有 640 条。统一色只让长度编码性能，做图时保留 0 基线和全部条件文字；没有误差条不代表零方差。图注给任务和样本量，正文解释冻结/微调差异。

## F5 · 两机器人定性执行（PDF 8）

上行 kitchen 按 start→goal 排列，灰框子指令、红字/红箭头外部干扰、绿框成功终态；下行分别 one-shot 聚合积木与 zero-shot turtle，采用放大框显示最后目标。干扰后重复取物是闭环恢复证据，不能剪掉失败/干扰帧变成无扰轨迹。箭头指物体运动不是控制向量实测；帧间距不代表均匀时间。可迁移用统一帧宽、独立干扰样式和终态细节，完整图三段一起计数。图注说明同一高层模型和两个底层策略，不应被解释为同一个 low-level controller。

## F6 · 语言生成能力保留（PDF 9）

三个规模组，各一橙边 PaLM 和蓝边 PaLM-E 柱，粉色箭头表示相对损失，8/12、62/84、540/562B 明确配对。纵轴是 NLG 四任务平均分，箭头的 87.3/61.6/3.9% 是相对降幅，不能读为绝对百分点或总体语言 benchmark。原图渐变填充和过淡注释可以减弱，关键是基线同组配对和损失箭头明确终点。表 8 最大模型 NLG delta -3.8% 与此 3.9% 的展示差异应保留注记。图注范围仅 NLG，全文同时讨论 NLU 与冻结模型路径。

## F7 · 桌面规划完整案例与闭环（PDF 14）

a/b/c/d 四组：50 demonstrations 排色、one-shot 聚合、zero-shot 新对象配对、zero-shot 未见 turtle；a–c 都包含红色干扰及恢复。右下小流程把长期目标和机器人图像输入 PaLM-E、输出 language commands 到 policy，再反馈图像，标 1 Hz replan/5 Hz actions。图内闭环频率属于这组真实展示；附录采集/模拟协议为 10 Hz、4 秒块，不可混成统一实时频率。多帧连续性和正面/局部放大终态解释成功条件，省略号允许省帧但不能删除关键干扰。图 5 重用了部分案例，不能两个图都视为独立实验或重复计复现。

## F8 · TAMP 训练/测试几何（PDF 15）

两张模拟图左六物体、右四物体，白色机械臂、彩色方块和灰桌保持一致；图注明确训练为 3–5 物体，左图展示数量分布外。颜色和遮挡是关系推理的一部分，重绘不能任意改堆叠、位置、物体数。图片本身没有成功率，优势在低信息成本定义环境；应加独立 (a)/(b) 标签提高图注关联，但不要添加原实验未提供的轨迹。正文解释 q2/q3/q4 与 p1/p2，图只提供几何上下文。

## T1 · 输入表示与少样本 TAMP（PDF 8）

左侧方法及 object-centric/LLM pretrain，右侧 q1–q4 VQA、p1/p2 规划的两级列头，使表示先验与结果并排。GT 标记在 state/分割输入不可删除，OSRT 不需要 GT masks，非 object-centric 无 q1 结果是不可评而非零。ViT-4B full mixture 规划 74.1/74.6 相比单域 30.6/32.9；OSRT 82.5/76.2 与去 VQA 71.9/75.1 用于另一个迁移论点。小表塞八列以上非常密集，可通栏重排并用明确 ✓/✗，但不得让 bold 改变最高值规则。图注的末尾 q2 应是 p2 的笔误，记录原文，不把错号扩散成新任务。

## T2 · Language-Table 任务与样本数（PDF 9）

大表列出模型、训练数据、scratch/pretrain/frozen/task-finetune 四条件，再按三任务嵌套 10/20/40 或 10/20/80 demos。条件列是解释性能的核心，不能只截最后分数。84B 非 task-finetuned 在 task2 53.8 低于 12B task-finetuned 58.8，模型更大并非逐条件单调优胜。task1 是 held-out accuracy，task2/3 是 80 rollouts；不同 demo 量不是试验次数。横线分 baseline 与模型、粗体突出列最高，较小密度适合整宽；图注过短，改进应补指标分母与训练条件来源。

## T3 · 三个任务的精确语言要求（PDF 9）

三行文本表描述角落最近物体与同色配对、按颜色分角落、只移动左右指定侧物体；花括号表示可替换指令参数，不是可随意删的注释。Task3 的 without bringing over 条件是排除另一侧物体的科学约束，简化句子时最易丢。加粗 Task 与斜体方向变量能区分索引和实例，保留换行提升单栏阅读。它是表 2 的任务定义，不是额外定量结果；正文说明低层不能单独理解这些长任务。

## T4 · 移动机器人两项分类指标（PDF 9）

failure detection 和 affordance 两列均为 F1，baseline 的横线和 PaLM-E 条件行让不同训练设置可核。冻结/full mixture 的 failure F1 0.91，解冻后 0.77；affordance 则 0.87→0.91，显示训练取舍，不能称全面提升。CLIP/QT-OPT 的空栏为未报告。原表用第二表头复用前三个条件列，改图应保留或拆为清晰长名，不能把每行简写成同一个 PaLM-E。精确 P/R 分解在表 9–10，不宜推导部署成功率。

## T5 · 通用视觉语言任务（PDF 9）

三块是一个 checkpoint 的 generalist、各任务分别微调、frozen LLM generalist；VQAv2 test-dev/test-std、OK-VQA val、COCO Karpathy test 的 split 不能合并。PaLM-E-562B OK-VQA 66.1 是当时表内最高，COCO 138.7 低于 PaLI 149.1；指标量纲不同，不做跨列平均。Flamingo † 指 32-shot 而非同样微调。表格清晰块结构比艳色更有效，但小字和多层表头需保证印刷字号；正文给通用性结论，表注必须保留同 checkpoint/不同 checkpoint 和 split。

## T6 · full mixture 组成（PDF 15）

数据集、sampling frequency、百分比三列，WebLI 为100/52.4%，robot mobile/language-table/TAMP 分别6/8/3和3.1/4.2/1.6%。频率是相对抽样权重，不是百万样本或 epoch 数；四舍五入后百分比不能当精确原数据占比。机器人三行显式 (robot) 标注，也区分 sim/real，适合迁移为有范围标签的配方表。长来源名与右对齐数字保持可比较性，图注说明训练 mixture，不直接支持测试集分布。

## T7 · 全数据、对象数及 OOD（PDF 16）

四行块分别3–5、6、8 objects、6+OOD tasks；q1–q4/p1/p2 同表 1，额外 OOD 指训练用 obj_j、测试用颜色的引用形式变化。预训练 state 对8物体规划91.3/89.3，scratch24.6/6.7；不是所有视觉 encoder 都做了数量外推。原表 object-centric ViT+TL 的 p1=9.2、p2=94.5 差异很大，应原样保留，不能自行改成99.2。分组横线有效，建议给训练分布/测试变化明示列并保留 entity referrals 开关；图注负责 OOD 定义，不把所有“外推”混成未见任务。

## T8 · 全部语言基准（PDF 17）

21 个 benchmark 行、六个成对模型列及 NLG/NLU 类别，底部分类均值和 relative delta。表内只有4项 NLG，其余17项 NLU，平均口径不能写成21项 NLG；1-shot 是 eval 设置，unfrozen 说明所列 PaLM-E。大模型有逐任务下降也有上升，平均 NLU 78.2→78.5 不表示每任务都不遗忘。页面留白充足，可增大字而不减数据；严格保留 EM 等指标名、下方分类与负号。图 6 只抽取 NLG 摘要，不新增实验。

## T9 · Failure detection 精确率/召回率（PDF 18）

三列 P/R/F1 揭示 CLIP-hindsight 的1.0/0.80/0.89与 PaLM-E frozen/full 0.89/0.93/0.91 不同取舍。解冻/full 后 precision 0.66、recall0.91，解释F1下降，不能只保留高 recall宣称改进。基线与训练条件分组重复表4并增信息，适合用同列宽便于读者来回比对。图注注明failure检测，不能自动假设正类定义与成功检测完全同义；空缺与n/a按原文保留。

## T10 · Affordance 的 P/R 分解（PDF 18）

同样布局使与表9对照容易，但判别目标换成技能当前能否执行；解冻/full precision0.92、recall0.88、F1 0.91。scratch recall0.35是低分主要原因之一，冻结/full precision0.95、recall0.80展示更保守选择。横线不意味着数据独立重复，表4是此表F1摘要。可迁移同构表格但标题必须显著不同，避免复制后标签沿用；正文给 prompt模板、图注给指标，不能转换成规划端到端成功率。

## 绘图工作流可复用结论

PaLM-E 的最佳证据组织是“交错 token 机制→训练条件拆解→按环境严格区分指标→闭环真实轨迹→完整附录配方”。图中必须保留连续 encoder 到 LLM 的路径、语言输出和低层控制分工、反馈回路、对象引用机制，以及不同训练条件的 trainable 范围。浅灰小字、极密双层列头和多类指标共轴是可改进之处；改善应增加结构与字号，不删 baseline、失败情形或数据条件，也不将定性示例包装为定量能力评估。
