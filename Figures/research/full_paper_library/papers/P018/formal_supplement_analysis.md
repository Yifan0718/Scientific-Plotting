# P018 正式 Supplement：源码、配置及数据范围阅读记录

## 固定来源与完成范围

来源为 NeurIPS 2024 官方论文页所附 [Supplemental ZIP](https://papers.nips.cc/paper_files/paper/2024/file/5a7c947568c1b1328ccc5230172e1e7c-Supplemental-Conference.zip)，固定 SHA-256 为 `97f8d581830bd64459fbdc590f3e8b48f51a7f24e08759d86b63e25bc7846216`。该归档有 267 个目录/文件条目，其中 239 个普通文件，解压后合计 106,432,722 字节。包内没有另一本补充 PDF、科学图片或新增编号图表，内容为一个 SWE-agent 研究代码快照及基准数据。此份阅读不会新增论文或图表计数。

官方补充包涵盖 32 个核心 Python、说明、环境或启动文件，以及 184 个配置和命令文件。

其余 23 个 JSON 是原始 SWE-bench 数据表，完成全量解析、字段类型、ID/整行去重、分区覆盖和对应行差异校验；**没有宣称逐条人工精读其中所有 issue、patch 或测试样本**。实际执行限于归档、格式及数据结构校验，没有运行作者的模型、Docker 环境、API、测试基准或评测流水线。全部 18 个 Python 可解析为 AST，130 个 `.yaml` 可用安全 YAML 解析；这些是格式结果，不代表作者程序的运行验收。

## 1. 代码所呈现的方法闭环

`run.py` 把命令行的模型、成本上限、配置路径和数据路径组合为运行标识，逐个实例调用 `SWEEnv.reset` 与 `Agent.run`，保存轨迹和预测补丁。`intercode/swe_env.py` 克隆或复用目标代码库、切到指定 `base_commit`、恢复与清理工作目录，并按项目/版本安装环境。动作通过持久 shell 执行，观察返回 agent。提交由 git diff 提取补丁；到达终止状态并不等于通过正确性评测，环境步骤本身返回的奖励也没有承担功能判定。

`agent/agents.py` 负责系统/任务/下一步模板、命令注入、历史处理、模型调用、输出解析、格式重试、子程序及轨迹保存。`agent/commands.py` 从 shell 文件的注释/YAML 提取名称、签名、参数、文档及多行终止标记，再生成模型可见的命令说明。`agent/parsing.py` 区分 Thought/Action、XML 与 JSON 等输出协议；`agent/history_processors.py` 决定哪些旧观察保留原文。`agent/models.py` 封装模型适配、token/成本统计和退出异常。ACI 的可迁移设计由这几个可配置层共同完成：观察呈现、操作语法、反馈、历史压缩相互配合，不能只用一个“工具列表”代替完整交互机制。

`evaluation/evaluation.py` 是另一个离线阶段：筛选非空预测、调用 SWE-bench 评测、读取日志并输出结果/scorecard。其中保留生成、应用、安装失败、完全解决等不同状态以及 FAIL_TO_PASS/PASS_TO_PASS 详情。`evaluation/aggregate_results.py` 再汇总多个运行目录的解决实例集合、成本和其他统计。由此可见，方法图中应分清“agent 产生补丁”和“外部 harness 评测补丁”，保持作者的输入、处理、输出和评测关系。

## 2. 默认路径与历史压缩的准确含义

`run.py` 的实际默认配置是 `config/last_5.yaml`，默认数据为 Lite test，模型名 `gpt4` 映射到该快照的 GPT-4 API 标识；源码的默认单实例成本上限为 4、temperature 为 0、top-p 为 0.95。顶层 README 仍描述不同的早期默认值与 `config/default.yaml`。绘制配置示意时需注明选用的具体版本/运行参数，不能把 README 的示例等同于所有论文运行的确切参数，更不能根据今天的 API 状态重写历史实验。

`last_5.yaml` 提供 100 行窗口、2 行重叠、`ParseCommandDetailed`、`ThoughtActionParser` 和 `Last5Observations`；载入 `sweep-01/commands/defaults.sh`、`search.sh`、`edit_linting.sh`，并指定一份 demonstration 轨迹。实例模板呈现 issue、当前打开文件与工作目录，强调先复现、再修复、再检查。

`Last5Observations` 的“5”是近期非 demonstration 观察的保留规则，不是只保留全部对话的最后五个消息。实现保留系统/assistant 内容和 demonstration，也保留首个非 demonstration 用户内容；更旧的观察以带行数的占位描述替代。因而流程图适合将“历史观察压缩”和“仍保留行动/讨论链”分别表达，不能画成整段历史被统一删除。`ClosedWindowHistoryProcessor` 又是按文件窗口去除旧观察的另一种机制，应与 Last5 分开。

默认实例模板只插入 issue。`run.py` 可生成文件和测试相关元数据，而 `edit_files_v3/v4` 等 oracle 子任务配置明确插入对应信息。应把 oracle 定位/编辑实验标为该实验的设置；不能把辅助元数据的存在本身归成默认 agent 输入。

## 3. 配置族及实验可视化映射

| 源码配置族 | 实际改变的机制 | 可迁移的呈现方式与必须保留的信息 |
|---|---|---|
| `last_5`、full-history、closed-window 等 | 历史观察保留及删除规则 | 用相同轨迹的保留/压缩区段展示差别，注明观察而非全部消息的单位 |
| window 30/100/200/400/10000、cursor 系列 | 可见窗口、定位方式、选区边界 | 显示明确行号与窗口边界，区分当前位置和被编辑区间 |
| edit/no-edit、lint/no-lint、copyline、exclusive/inclusive、function-scope | 改写范围、命令协议、是否检测并回滚 | 明确区间端点是否包含、提交前后状态以及失败编辑是否真正写入 |
| search v1/v2/v3/v4、no-search、fuzzy | 检索单位、输出密度、大小写/模糊匹配、结果导航 | 不把按文件计数、逐行匹配与逐个窗口导航画成同一反馈 |
| detailed command、bash-only、XML、JSON、demo-as-messages | 模型可见命令格式与演示组织 | 分离 ACI 命令说明、模型输出格式和解析器；模型提示文本不是强制验证器 |
| localize、edit subroutine、summarize | 子任务范围与调用/返回 | 明确返回文件列表、替换文本或总结，不把这些结果等同于最终修复补丁 |
| remove demonstration / no-output-template | 示例与空输出反馈 | 保留示例是否存在、是否整段嵌入或分消息表示、命令成功但无输出时的反馈 |

配置名不能自动证明实验仅改变一个因素：多份 YAML 同时更换模板、命令集合或 demonstration 路径。具体图的比较组应忠实对应作者实际选定的实验记录，不凭文件名补造控制变量。包内保留早期及实验变体，并不意味着每个变体都是论文主设置。

## 4. 文件编辑与反馈的科学不变量

`edit` 存在多种历史语义：最早的 `edit.sh` 使用 `[n,m)`；`inclusive_edit.sh`、默认 `edit_linting.sh` 使用 n 到 m 的包含端点区间；`exclusive_edit_lint.sh` 使用 `(start,end]`；cursor 版本从显式开始/结束光标取范围。作者界面截图或流程的区间含义应与使用的工具版本一致，不能为了简短统一成不明含义的“replace n:m”。

默认带 lint 的版本先保存当前文件、写入候选修改，再对 Python 文件检查指定的 flake8 错误类别（F821/F822/F831/E111/E112/E113/E999/E902）。没有诊断时保留修改；有诊断时展示候选与原文上下文、恢复备份，并明确告知修改未应用。这正是 Appendix D 的 Django 案例中 F821 编辑被拒绝的机制。图中必须把“候选 edit”“lint 反馈”和“已保存的代码状态”区分开，不能把错误反馈中的候选片段画成实际已落盘版本。

这个工具检查的是指定语法/名称错误，功能测试仍是另一个动作。源码中没有把所有 lint 成功都转换成任务解决标签。早期 `inclusive_edit_lint.sh` 与后期回滚版本也不同：前者在修改后报告 `py_compile` 错误，不执行回滚。不同版本的反馈机制必须按源配置分别表达。

检索工具默认采用 grep/find，并对结果过多提供收窄建议。`search_v2.sh` 及默认 `sweep-01/commands/search.sh` 向 grep 传查询串时没有独立的 `--` 选项终止符，与 Appendix D 的 `--notes` 被解释为选项这一观察相符。这里只用源码解释作者展示的交互，未重跑该案例。

## 5. 格式纠错、退出及轨迹字段

`forward_with_format_check` 先调用模型，然后在 `format_fails + blocklist_fails <= 2` 时解析；每次失败累加并继续取得重试输出。因此该快照会出现三次解析/禁用命令失败后退出，且第三次失败后仍请求下一次输出，但循环结束前不再解析该输出。它是两类失败的合计，不是单纯计数格式错误。此源码有助于记录论文 Figure 26 与相关正文描述的对应版本，不能据此自动覆盖作者图中的标签。

`ThoughtActionParser` 在非严格模式中取最后一个闭合顶层代码块；提示要求一次只发一条命令，与解析器实际接受范围不是同一层。绘图时应分别标记“要求的响应协议”及“解析/纠错步骤”，不把文字指令误画成完整语义验证。

`SWEEnv.step` 处理 `exit_*` 时尝试提取已形成的补丁，非空补丁可对应 `submitted (exit_*)`；正常 `submit` 也可能产生空补丁。这说明“有提交”“因何退出”“最终解决”是相互关联但独立的状态字段。`OpenAIModel.query` 在此快照把 `BadRequestError` 转成带 context-window 消息的 `CostLimitExceededError`；`exit_cost` 字段不能仅凭名称还原每次具体异常原因。

`Agent.run` 先取得 state，再执行动作并记下 observation；记录中的 state 与 observation 因此处于不同时间点。该机制可作为 Appendix D 某些打开文件状态文字与代码窗口不一致的解释线索，但轨迹渲染器没有包含在 ZIP 中，不能把这一推断写成已验证的渲染因果。复现图仍须忠实保留作者公开展示的状态，另将

## 6. 正式 ZIP 的文件闭合范围

读取源码并逐路径核对后，确认命令文件及子程序 `agent_file` 引用均存在。配置中的 demonstration 出现 99 个引用、对应 47 个唯一外部 `.traj` 目标，这些轨迹未包含在 ZIP 内；默认 `last_5` 引用也在其中。`agent/agents.py` 顶层导入 `inspector.static`，归档中没有相应模块。顶层 README 还提及归档未提供的 `setup.sh`、`run_single.py`、`config/default.yaml` 等早期入口。

这些观察界定“当前正式补材提供了哪些文件”，不否定作者结果。代码快照足以阅读 ACI 的模板、命令及控制机制；若要独立运行同一实验，还需取得它引用的具体演示轨迹、入口/渲染模块和环境版本。Docker 使用浮动基础镜像及若干未固定依赖，环境安装还取决于外部 SWE-bench 的项目版本配置。本工作没有把一次源码阅读表述为原实验已重跑。

包中不含论文每个运行的原始轨迹、预测补丁结果集、harness 日志、scorecards 或汇总绘图数据。故不能从这 23 份题目数据表反推出各论文图的模型成功样本数、行为频率或成本分布；这些题目数据也不能替代 Figure 14/23/26 等结果图的原始观测。

另有 `docker/tools/run_test.py` 的辅助报告只依据解析结果里的 FAILED 数量决定成功信息，没有把 ERROR、空解析结果或进程返回码一起纳入判断。默认 `last_5` 并不载入这个 `run_tests` 工具。此观察仅标明这一个辅助命令的静态判断范围，不推断论文主结果曾受该路径影响，也不等同于离线 SWE-bench harness 的评测逻辑。

## 7. 原始数据全量结构校验

| 数据文件族 | 实际行数 | 已核对的范围 |
|---|---:|---|
| Full test 总表 | 2,294 | ID 唯一、字段及类型、整行重复 |
| Full test 五分区 | 459 / 459 / 459 / 459 / 458 | 分区 ID 两两不重叠，合并覆盖总表；逐对应行比较 |
| Lite test 总表 | 300 | ID 为 Full 子集，300 个对应行与 Full 完全一致 |
| Lite 五分区 | 各 60 | ID 两两不重叠，合并为 Lite 300；逐对应行比较 |
| Lite 两分区 | 各 150 | ID 两两不重叠，合并为 Lite 300；逐对应行比较 |
| Dev 总表 | 225 | 与 Full/Lite 的 ID 交集均为 0 |
| Dev-easy 八个文件 | 40 / 37 / 40 / 5 / 10 / 5 / 26 / 22 | 各自 ID 唯一、均为 Dev 的 ID 子集 |

23 份文件均为对象列表，各文件内部没有重复 instance_id 或完全相同的重复行。共同字段为 repo、instance_id、base_commit、patch、test_patch、problem_statement、hints_text、created_at、version、FAIL_TO_PASS、PASS_TO_PASS、environment_setup_commit；两个测试字段为字符串列表，其他共同字段为字符串。较早的 22 行 easy 文件另有 query/task_id 字符串。必需的 ID/repo/commit/issue 非空校验没有异常。每份 JSON 的 SHA、完整字段计数、类型分布、仓库计数与关系校验保存在结构报告。

“ID 集合完全覆盖”与“整行完全相同”在这个归档中需要区分。Full 五分区共 20 个实例的测试标识字段与总表不同：18 处是 PASS_TO_PASS、2 处是 FAIL_TO_PASS，表现为参数化测试名称中的具体路径与简化路径差异，各对应测试列表长度相同；Lite 的五分区/两分区各包含同一个 `pylint-dev__pylint-7080` 的 PASS_TO_PASS 差异。各差异的字段和值已保留，原始数据没有改写。这里不推断不同测试名对作者报告结果的影响，也不擅自选一个文件来“修正”论文数据。

`swe-bench-dev-40-seed24.json` 的实际数量是 37，不从文件名推定 40。`data/dev-easy/generate_data.py` 在 seed 参数非空时调用 shuffle，但没有在该代码中用这个参数调用 `random.seed`；因此文件名中的 seed 不能独立确定精确重建顺序。这是数据来源管理事项，不改变文件里已固定的 37 个实例或作者的叙述。

## 8. 离线评测与汇总的阅读边界

`evaluation.py` 的输出分别记录未生成、已生成、应用、安装与测试解决状态，读取 harness 的 FAIL_TO_PASS/PASS_TO_PASS 结果，并记录修改文件/行等 patch 统计。汇总程序按路径名称筛选运行、读取结果文件并合并解决 ID；其中所谓 Pass@K 是多次运行的解决集合并集大小这一统计量，图中是否换算为比例还需要对应论文绘图数据。成本来自轨迹，而非题目表。目录筛选及运行命名参与汇总，不能脱离具体输入集解释某个分母。

本次记录没有得到论文所有模型运行的原始日志，因此主文图表中的样本口径与总和若需要进一步对齐，应保留为来源问题，而不能编造排除原因或补造成功数量。复现图采用作者确定的主张与源数值；明确的转录错误可以更正，源文件间的语义或样本口径歧义则保留待定，不自动降低主张。

## 9. 对应的论文附录

官方补充包包含 216 个代码、配置及说明文件，另有 23 份原始数据表。论文附录 D 的四条任务轨迹（F33–F36）见[逐例分析](appendix_D_analysis.md)。
