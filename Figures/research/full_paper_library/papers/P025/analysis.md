# P025 — InstructBLIP：指令条件化视觉抽取与多任务指令训练

Wenliang Dai et al., *InstructBLIP: Towards General-purpose Vision-Language Models with Instruction Tuning*, NeurIPS 2023。[正式入口](https://proceedings.neurips.cc/paper_files/paper/2023/hash/9a6a435e75419a836fe47ab6793623e6-Abstract-Conference.html)。完整主PDF18页SHA256 `8edbb803afc19738f921decc6e8da6eea7bc9731e3486cfb1f4d906c72251811`；[独立正式补材](https://proceedings.neurips.cc/paper_files/paper/2023/file/9a6a435e75419a836fe47ab6793623e6-Supplemental-Conference.pdf)6页SHA256 `eaadbfae5007d4d127245c25b3835620e2275e4047b6ae5c29fc84e294f60263`。两份共24个来源页的全部文本、参考文献均已读，所有图表逐页实际显示。

补材A–D与主PDF集成附录大部重复，编号不同：补F1/F2/F3对应主F5/F6/F7，补T1/T2对应主T4/T5；独立补材更短的A段和独立参考文献也已读。主PDF还含A末段及E推理提示。**独立科学项目7图、5表、1未编号提示清单，共13项；重复来源不增加项目数。** 每个重复来源的像素事件仍单独登记。

## 全文贡献、方法与比较范围

贡献是把任务指令同时送给Q-Former和冻结LLM，使32个可学习query从冻结ViT-g视觉特征抽取当前任务所需信息；基于BLIP-2两阶段预训练后，仅指令微调Q-Former。数据方面把26个任务/数据集条目分13 held-in与13 held-out，覆盖11任务类别；视觉推理、视频QA、对话QA、图像分类四整类不进入指令训练。图2重复使用VQAv2/OKVQA/A-OKVQA作问答与问题生成，LLaVA三部分拆列；附录T4只有21个唯一数据集名，故26不是26个完全不同原始数据源。Visual Dialog与训练集图像有重合，作者明确作为参考；不能画成所有held-out图像绝对未见。

数据采样先按sqrt(size)比例，再人工降低A-OKVQA、提高OKVQA权重，不是完全自动的平方根策略。视频每段均匀取4帧，各帧独立encoder/Q-Former后拼接，模型未做时序视频训练，不能画成训练了视频编码器。多数任务直接生成，多选/分类与Visual Dialog、MSVD、MSRVTT用候选词汇对数似然排名。不同任务beam1/3/5，OCR任务添加外部OCR token。各模型最长60K步、每3K验证，单一最佳checkpoint评估全部数据集；16×A100、1.5天指特定指令训练阶段，不包含底座预训练。

主文第1–2节任务/机制/平衡/推理/实现，第3节零样本、消融、定性、多任务对照及下游微调，第4相关工作，第5–6总结/致谢及全部引用均已读。附录A影响与局限，B三组对比，C数据拆分，D训练模板，E测试指令完整覆盖。任务微调仍224且冻结视觉encoder，与BLIP-2微调提高分辨率/更新encoder不同；188M对1.2B是此阶段可训练参数比较，不代表完整模型大小。

## F1 指令能力示例（第2页）

五个不同高度的案例卡对应灾后场景、Pearl Earring、沙拉多轮对话、宇宙门隐喻、科幻装甲狗。原图和实际生成文本共同构成证据，图标只区分用户/模型，不能把这种对话卡算作有科学动作的手绘方法图。左下多轮问答从图像理解到食谱/步骤，右侧按知识与推理组织，优势是展示相同接口容纳不同任务。生成文本里服装、发型、灾害推断等均是模型内容，不是已核验事实；只支持定性能力示例，不能从五例推成功率。复现保留所有五卡及轮次，不按卡增计原图数；原英文长答保持对应位置，图注说明Vicuna版本与选择性质。

## F2 任务与训练拆分图（第4页）

11个有色任务容器内共26个条目，黄色held-in、白色held-out；容器颜色和条目颜色编码两种不同变量。四整类全部白色，与只留出某些数据集的类别可直接区分。数据集名重复和LLaVA三个子集需按任务单元理解，不能把重复名称去重后声称图错，也不能声称26个独立数据集实体。颜色低饱和但黄色/白色对比弱，复用应加Train/Held-out符号，仍保留英文全称与类别包围关系。无箭头是合适的：它表达分类与归属，不是执行顺序。

## F3 指令感知Q-Former结构（第5页）

左侧烤箱图像→冻结image encoder→Q-Former→FC→冻结LLM；指令同时进入Q-Former与LLM。右侧放大共享self-attention，query通过cross-attention读image embeddings，instruction走单独feed-forward；外框虚线只表示放大关联。原图两个烤箱是具体空间关系题，输出left one，能够检验信息路径。必须保留两个instruction入口、32query语义和冻结边界，不能把右侧画成第二个独立Q-Former。与BLIP-2 VQA微调图相似，但这里是通用指令训练且encoder持续冻结，应从上下文区分。图注讲贡献，正文给采样和损失。

## F4 指令训练对多任务学习（第8页）

两组横条按相同五种方案排列：原BLIP-2、plain input训练+instruction测试、dataset-name训练+instruction测试、dataset-name训练/测试、InstructBLIP。大括号标三种multi-task，对齐便于看到held-in近似93.7/93.8而held-out46.8/52.9差距。**横轴分别从40和60开始，原图是截断条形图；条长不能用来表达倍数。** 忠实复现需显式保留/声明截断，推荐分析重绘用点图或从0开始并标数值。Held-in为全部训练条目平均、held-out为指定8个数据集，不能替换成T2的4个held-in平均或T1全部13个平均。混合指标均值不统一命名为准确率。没有误差条，禁止补显著性结论。

## F5 出租车熨衣跨模型回答（主第14页／补第1页Figure1）

一幅输入图、共同问题和四模型回复按垂直行对齐，虚线分输入图/指令/回复层。像素显示人在车后附加熨衣台上，原回复中的roof/trunk、衣服/背包描述均需保留作为模型输出；不得改写以制造某模型胜负。GPT-4/LLaVA来源为各自论文，MiniGPT-4来自当时demo，不是同一时刻统一参数重跑。优点是共同输入减少重复，缺点是大段文本比较费力；复用可在不删原文的前提下标出可核对的词，保持来源注释。作者对“更全面/更有逻辑”的评价属于该例，不代表总体排名。

## F6 Mona Lisa作者问答（主第15页／补第2页Figure2）

共同输入与who问句下，InstructBLIP只答Leonardo da Vinci，另两模型产生多句介绍。实际像素确认模型对应关系，不能按PDF文本抽取顺序错配三条回答。图的论点是按意图调整长度，不是回答越短总越好；另外两答也包含正确作者。等宽文本区域和模型名对齐让长度差异直接可见，原空白并非需要用装饰填满。忠实复现保留完整回答、英文和三行顺序；该图及补材对应图只计一次。

## F7 Pearl Earring详细介绍（主第16页／补第3页Figure3）

同输入长描述对比三个模型：InstructBLIP给画名/Vermeer/1665，LLaVA猜Rembrandt风格，MiniGPT-4长篇通用构图语言。图中本人回复也含“蓝裙/发髻”等视觉描述，不能因为作者强调知识优势就宣称所有细节正确。长短回应不是独立评价维度，需与问题要求详细说明联读F6。原图展示所有文字是其证据优势，复用应维持可读字号、换页或加宽而不是删除非优势内容。补图和主图同内容，保留双源映射不重复计数。

## T1 13个held-out结果（第7页）

列包括NoCaps/Flickr CIDEr、Visual Dialog MRR、HM AUC、iVQA专用accuracy及其他top1；列指标不同，不能一律标百分比准确率。按Flamingo、BLIP-2四底座、InstructBLIP四底座分组，空格横线保留。**VSR列BLIP-2 FlanT5XXL68.2高于InstructBLIP最高65.6**，与正文“all datasets SOTA/consistently surpasses”概括冲突，粗体只是InstructBLIP组最优。固定表值复算XL相对同底座13列平均提升17.089%，而正文写15.0%；Flamingo80B有7个非空共同比较列，XL七列平均相对25.772%，正文称6列24.8%，未说明排除条件，不能擅自选择列凑值。MSRVTT25.6对17.4相对47.126%与47.1%吻合。复用必须固定分母、列集和“百分点/相对百分比”，源问题作为注释保留，不凭摘要改数。

## T2 指令感知与采样消融（第7页）

FlanT5XL/Vicuna7B两个三行块，分别去掉instruction-aware或data-balancing；五held-out指标旁写绝对下降，支持把结构/数据两个贡献分开检验。指令感知全部给定列下降，iVQA Vicuna52.2→36.8下降15.4；去平衡IconQA43.1→43.5反而提高0.4，不能统一使用红色下降箭头。Held-in Avg仅COCO/OKVQA/A-OKVQA/TextCaps四数据集，含CIDEr所以100.8不是超过100%的分类准确率。复用保留局部上升、两底座块及平均列定义，避免把两个消融累加理解。

## T3 下游单数据集微调（第9页）

ScienceQA仅image-context、OCR-VQA、OKVQA和A-OKVQA direct/multiple-choice各val/test。同底座微调前后比较具体到七列，FlanT5XXL A-OKVQA direct val57.6→57.1下降，正文“all datasets”不是逐列全升。OKVQA最佳PaLM-E66.1仍高于Instruct62.1。不能把ScienceQA90.7写成全ScienceQA；它也不是T1零样本70.6。表头三级关系和previous SOTA不同来源在每列独立，适合精确表格而非把所有分数混合成雷达图。

## T4 数据集与划分登记（主第17页／补第4页Table1）

21行唯一名称，每行标是否held-out及test/val/test-dev、规模、任务描述。图2的26条由三种VQG复用和LLaVA三分支解释，不能拿这里的21行作遗漏。每列单位也不同：有图像数、问答对数、视频问答数，须保留文字单位。LLaVA子集23K/77K/58K合计158K为近似命名150K；COCO行82K/5K/5K是本文写法，不自动套其他Karpathy版本数。详细登记使测试来源可查，复用可分页但一表计一次；重复补表只登记版本号映射。

## T5 训练指令模板（主第18页／补第5页Table2）

caption13条、VQA10条、VQG6条全部阅读，按任务行组保留占位符<Image>、{Question}、{Answer}。正文说每任务10–15模板，但实际列示VQG只有6条；只能说表中展示这些，不能补出未提供条目。图注的OCR tokens添加位置是模型输入约束，排版换行不改变token顺序。保留原英语和短答案限制，不能把模板语句润色后当等价实验。它是提示清单表，不计为一幅“原论文图复现”。

## UL1 零样本推理指令映射（主第18页Appendix E）

未编号的8行映射覆盖13评测数据集：五个QA共享一条，两caption共享一条，TextVQA/IconQA/ScienceQA/HM/VSR/VisualDialog分别有OCR/选项/context/图中文字/真假/历史字段。ScienceQA与IconQA答案后缀不同，VisualDialog含显式换行，不能统一成单一模板。按字母排列选项决定标签映射，生成流程须保留。该清单在独立6页补材中没有出现，完整主PDF阅读才能覆盖；作为一个独立未编号科学listing登记，8行不拆成8图。

## 对流程包的可迁移结论

任务数据集图必须区分原始数据源、任务变体和held-out类别，颜色图例不能省。整图/重复正式补材的版本映射用于防止重复计数。论文最高值、摘要概括和正文平均值均回到表值及分母核验。柱图截断、不同平均列集和混合指标直接进入复现规格。长回答例图按共享输入和模型行组织，读取像素验证文字所属，科学内容优先于装饰头像。冻结边界在InstructBLIP与BLIP-2任务微调之间不同，不能机械复用相同结构图。
