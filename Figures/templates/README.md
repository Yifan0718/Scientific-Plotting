# 模板选用与填写规则

这些模板记录[作者主张与成图的对应](../AUTHOR_CLAIM_FIDELITY.md)。`supported_answer`、`claim_alignment`和表达强度字段承接作者决定；不授予绘图者审判、降调或自动添加限制的权限。研究核对与执行状态留内部记录。

**默认从[一张设计卡](DESIGN_CARD.md)开始。** 已有论文、数据、图源与TeX提供权威内容，程序导出节点/边、数值、尺寸和文件身份；每轮独立审读集中写一份实际报告。下面的细化模板用于具体问题或结构化协作，不是每次任务必须全部填写的表单。

选用的模板是工作记录，不是通过证明。被选用JSON中的null、PENDING、DRAFT和空列表按实际任务处理；工作记录CSV初始只有表头，不能把“没有填写问题”解释为没有问题。逐图质量和最低三轮独立审读标准保持不变。

- figure_spec：逐图建立问题、受众、版面、路线与不变量。
- data_contract：定量图和图像证据的数据/统计/变换约定。
- nodes、edges：机制/架构图的可审计对象和连接；非因果分组不能伪填因果箭头。
- labels、legend：文字与视觉编码的校对或导出表；已有TeX宏/源码为权威来源时不再手填第二份。
- caption_body_crosscheck：把真实图、图注、正文与源定义逐项对齐。
- reference_study：必须填写实际看的版本/页码，观察与借鉴分开。
- asset_manifest、tool_run_log：资产身份和实际工具执行，不记录密钥。
- defect_log：每个问题的发现、修复、回归和关闭证据。
- review_record：一位审稿者在一轮对某些图的真实记录；不同角色可以各建一份。
- release_record：汇总三轮以上独立审查及最终六维通过；需要显式指向真实文件。

字段语义和机器检查要求见 tools/README.md。允许为领域增加字段，但不能删除必需科学信息或质量门槛。某字段不适用时使用明确的N/A与理由，而不是用无意义值让脚本通过。

style_tokens的画幅、字体、线宽、色图只是可调起点，不是通用期刊标准；asset_entry.example不是已存在资产。可运行且有实际数据的示例在examples目录，各示例明确记录数据/照片身份、生成或处理过程。

新增review_coverage记录逐图×检查×版本，revision_impact记录修改后证据失效与沿用理由，domain_checks记录专项科学核查的来源和实际动作。data_contract.upstream_sources记录最上游实际来源，input_role必须写明原始观测、已报告汇总或其他真实身份；verification_scope.mode选analysis_reproduction、plot_reproduction或schematic，不能把绘图复现写成底层分析复现。nodes用entity_id保持实体身份，以occurrence_id/state区分不同阶段的真实状态。

## 可选机器门禁：审读与发布记录 schema 2

`review_record.json` 与 `release_record.json` 已升级为 schema_version=2；其他模板保留自身版本，不统一改号。两份 JSON 是未执行的空模板，直接运行发布 gate 必须 BLOCKED。完整字段说明、允许的值及结构示例见 `tools/README.md` 第 2 节。

- `release.figure_versions` 给每张图指定唯一最终版本；`final_artifacts` 每项含 figure_id、version_id、kind、相对路径与 SHA-256。每图包含可编辑源、投稿图、栅格预览、论文整页预览、图注和正文上下文；同一真实文件可承担多种身份。
- `release.quality_checks` 改为逐图逐版数组，每项 `checks` 覆盖 science_data、reader_understanding、visual_style、actual_size、text_consistency、reproducibility 六维；不能只写一个包级别 PASS。
- 每项 `scale_requirements` 显式说明 full_resolution、detail、actual_size、manuscript_page、grayscale、color_accessibility。前四项必须，后两项不适用需 reason 和 evidence_paths；缺少检查不能写成 N/A。
- `review.figure_checks` 逐图逐版记录其实际负责的 checks、scales_checked、actual_size_method、evidence_note。读者理解检查通过时还须有不看图注与看过图注后的复述。不同角色同一轮可以合并覆盖，不要求每个人包办六维。
- 每张图至少三轮干净上下文审读。每份记录有 context_id、开始/结束时间与真实文件哈希；按每张图自己的最后一轮核验最终版本，不以全包三轮掩盖某图漏验。
- `review.findings` 每条带 defect_id；`release.defects.source_findings` 反向关联 review_id 与 finding_id，保证所有问题进入闭环。关闭记录指向最终图版本、独立核实和证据；不允许丢弃坏评或降级规避。
- `release.data_validation` 对无分面的普通图可直接选 `analysis_reproduction`、`plot_reproduction` 或 `schematic`。混合图必须用 `scope:mixed` 与非空 `panel_scopes`，每个 `panel_id` 独立选一条真实核查路径，分别填写输入、实际复核标志、已验证/未验证范围和证据。mixed 顶层不写总括统计复算结论。
- `release.figure_panel_ids` 声明每张复合图应核验的完整面板集合；或由 `figure_spec_files` 映射到 JSON 规格的 `panels`（接受 panel_id/id）。两处同时给出时必须一致。实际 panel_scopes 必须与该独立集合完全相符，漏项、额外项与重复项均 BLOCK。多面板全部统一使用同一 scope 时，用 `panel_ids` 明确覆盖所有面板。无分面的概念图无需人为拆分。
- `plot_reproduction` 接受冻结的 `summary_table`、`source_summary` 或 `model_output`，必须保留 source_kind、精确 source_locator、source_version 和 provenance_evidence_paths；underlying_analysis_recomputed 必须为 false，unverified_operations 必须说明未复核的底层观测/统计/模型计算。原始观测不得改名为汇总来降低门槛，input_role 与来源身份冲突以及同一冻结输入跨面板矛盾标签均被阻止。程序不能仅从 CSV 判断数据真实性，仍需独立来源核查。
- `release.rebuild.figures` 为每张图记录最终版本、干净重建、完成时间、冻结时间、证据及完整 frozen_snapshot。干净重建和冻结必须先于对应最终实图审读；packaging 只使用冻结对象，禁止在发布时重生成。

`review_coverage.csv`、`revision_impact.csv`、`domain_checks.csv` 与其他模板用于组织内容和判断；发布 JSON 必须如实映射实际证据，脚本不会自动把 CSV 转成 PASS。结构校验通过仅表示填写内容自洽，不能替代科学、审美、读者与具体领域的独立审查。

多面板单位、估计量或验证范围不同时，按 [MIXED_PANEL_FILLING_GUIDE.md](MIXED_PANEL_FILLING_GUIDE.md) 为每个panel_id映射独立data_contract；使用data_contract_map.csv保存对应关系，禁止把不同面板的n和误差口径折叠为一个图级字段。

可运行 `python tools/tests/test_release_gate.py` 重做随包门禁回归。代码在TemporaryDirectory内生成并删除明确标记为SYNTHETIC_TEST_ONLY的夹具，只验证程序逻辑；这些测试不计真实科学/视觉审读。

## 审读与问题关闭时间

同一张图的不同轮次必须按时间先后：下一轮最早开始不早于前一轮所有角色的最晚结束。同轮多个角色允许并行，不同图可以交错推进；不能把同时进行的三次审读写成三轮。review 起止须形成正时间区间。若一份 review 涵盖多个实际时间不同的图，可在各 `figure_checks` 中成对填写 `started_at`/`completed_at`，且在 review 总区间内；未填则沿用总区间。

finding 可选 `observed_at` 表示审读途中已经真实发现并记录问题的时间，必须落在该图该次审读区间内；未填时默认到该图审读完成才可用。缺陷的 `verified_at` 必须不早于对应源 finding 的可用/观察时间、不早于最终图版本冻结，也不能晚于对应最终审读完成。跨图共享缺陷可改用 `verified_at_by_figure`，逐图填写不同关闭时间；该字段必须恰好覆盖所有受影响图，不能与总 `verified_at` 同时填写。各图分别核对自身 finding、冻结和最后审读，避免其他图的迭代造成错误阻塞。

## 同一容器内不同子源

同一 Excel/HDF5 等文件可以合法包含原始观测与已报告汇总。每个输入使用明确 `source_selector` 表示实际文件内部子源，并保留来源定位、版本与来源证据。示例：`{"type":"sheet","name":"Raw"}` 和 `{"type":"sheet","name":"Reported"}`。支持的类型及精确字段见 tools/README.md 2.5。

门禁以实际校验文件的规范路径/hash和稳定内部selector区分来源；raw.csv与./raw.csv具有同一文件身份。同一子源被重贴成不同性质仍BLOCK，没有selector的冲突仍BLOCK，仅换来源URL不能规避。程序不自动证明内部子源真实性，仍要检查实际容器和来源记录。

## 失败检查必须进入问题闭环

每份review中，只要某个figure_id/version_id的任一已分配检查为BLOCKED，同一份review就必须有对应图与版本的finding，随后进入release.defects并完成独立关闭。别图、别版本或别review的finding不能替代本处失败。review.result表示该份报告实际负责范围的结论：PASS不能含BLOCKED检查，BLOCKED也不能在所有已分配检查均PASS时凭空填写。早期失败报告保留真实失败和问题记录，不会因最后版本通过而删除。

一份报告可同时记录已通过的A图与需要继续修改的B图。最终逐图检查依据各自的已分配检查；B的失败继续闭环，不把同一报告总体BLOCKED错误传给已完成的A。本图最终轮中仍有BLOCKED时，其他角色的PASS不能抵消。

## 风格、尺寸与论点映射

新增四张表用于实际任务，初始仅含表头，不预填完成状态：

- `placement_inventory.csv`：每个正式用途的内部图ID、论文图号、placement_id、角色、实际毫米尺寸、不变量、导出、caption和审查入口。
- `style_size_acceptance.csv`：按图—面板—版式—检查项绑定真实文件、哈希、查看方法、具体观察、状态和证据。大图整体、小图、inset分别填写；不只填“好看”。
- `claim_alignment.csv`：当前正文主张、图中对象/面板、实际证据、必要条件和肯定式文案的对应。正式图文使用研究语言，内部状态留在这类工作表。
- `icon_semantics.csv`：关键图标的实体、阶段、实际角色、正文术语、读者应理解的含义和来源资产。图标的视觉语气也参加图文联检。

`figure_spec.style_family`记录视觉语言，`placements`逐项给出placement_id、role、width_mm、height_mm、content_version、scientific_invariants、output_paths和caption_binding；相应manifest字段指向上述表。`style_tokens.placement_profiles`按各正式尺寸设置布局，`minimal_line`保存简笔画的辨识特征和精确不变量。数值示例仍只是可替换的起点。

多种正式布局使用门禁逐版结构校验时，按第09章给每个独立placement一个内部figure_id，如F1_main和F1_single，并将`paper_figure_label`记录为论文中的同一图号。相应spec和release记录的figure_id必须一致，不能只改文件名。共享数据/定义证据可重复引用，新的版式必须实际查看。当前门禁不会自动读取这四张CSV或识别新的placements字段，不能将人工覆盖表存在宣称为程序已验证其内容。

新增图型/风格/尺寸与肯定式写作标准见第11、12、07章。acceptance_checklist当前共112项；各项作为按图型检索的专项检查库；选用项记录真实观察与被审版本。默认设计卡/报告不要求为所有不适用条目逐一制造表格记录。

CQ01–CQ12为统计默认行为、配对/分布身份、分面及ROC/PR、校准、生存、地图、网络等专项入口。按数据契约的实际来源层级核查：能复算原始分析时复算；只有已发表汇总时忠实核对来源与表达。缺少所需材料不得填N/A或伪造复算。

## 图文交接与贡献表达

`publication_brief.json`直接沿用写作 02 的图表清单，传递已定主线、入选证据、标准术语、核心改变、焦点、收益锚点和正式placement；图注结论引用已有 `figure_spec.supported_answer`。完整内部台账、原始意见和处置理由留在内部工作区，按角色分配阅读材料。

`claim_alignment.csv`补充experiment_id、元素职责、证据层级、主张范围、陈述类型、正文关键证据位置和caption结论。`benefit_anchors.csv`记录比较对象、数据、公式和图上位置；`qualitative_roi.csv`记录共享裁剪与误差定义。`internal_feedback_triage.csv`保留原始意见和四问、分类、处置与独立关闭。`cross_platform_matrix.csv`记录真实运行平台和日志。

VP01–VP06为优势表达关卡，L01–L05为语言协作关卡，X01–X06为跨平台交付关卡。各项按图件职责判断适用性。机器gate维持六维schema；优势检查落入reader_understanding、visual_style与text_consistency。新增CSV需要实际检查，文件存在本身不构成通过。

全部finding保留。CLOSED可以是修复完成，也可以是凭具体来源、当前版本和独立核实确认无需改动；resolution写清实际处置。仍成立的P0/P1继续修复。


## v1.4 语义漫画与字体专项卡

- [SEMANTIC_STORYBOARD_CARD](SEMANTIC_STORYBOARD_CARD.md)：逐格对象、动作、状态和优势焦点。
- [SEMANTIC_OBJECT_LEDGER](SEMANTIC_OBJECT_LEDGER.md)：持续身份、各格出现、转移和确切关系。
- [FONT_DECISION_CARD](FONT_DECISION_CARD.md)：稿件文字/数学/代码、现有模式、有效字号和实际资源。

与一张总设计卡联用，按需要引用已有JSON自动生成的科学和几何字段。
