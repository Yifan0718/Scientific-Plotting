# 随包技术检查工具

本包`science_data`与`scientific_fidelity`检查成图和作者确定的主张、方法及数据的对应，含义见[作者主张与科学忠实性](../AUTHOR_CLAIM_FIDELITY.md)。门禁验证真实来源、身份、执行与审读证据，不把论文主张是否获绘图者认同设为通过条件。

这些工具为本次交接编写，负责检查文件、版本、覆盖范围和记录的一致性。它们不调用外部模型，不修改真实图像，不判断科学结论或审美水平。**`TECHNICAL_RECORD_PASS` 仅表示记录结构通过，不能改称“图已达到发表质量”。** 实际审读仍须按主手册执行。

## 环境与入口

- 完整绘图与验证环境推荐Python 3.12，锁定依赖要求Python 3.11及以上。仅使用标准库的独立门禁工具保留Python 3.10兼容语法。
- `verify_bundle.py` 与 `release_gate.py` 仅用标准库。
- `figure_preflight.py`：SVG 仅用标准库；PDF 需 PyMuPDF；PNG/JPEG/TIFF 需 Pillow。
- `examples/` 有自身的绘图依赖说明；使用本包不需要安装参考研究里的全部开源工具。
- 已交付的 `HANDBOOK.html` 可直接离线打开，阅读不需要 Node、Python 或联网。

以下命令均从包根目录运行。脚本不安装依赖，也不替你把待验项目写为 PASS。

## 1. 包完整性

~~~bash
python tools/verify_bundle.py .
~~~

逐项检查根目录 `sha256_manifest.json` 所列文件的存在、字节数和 SHA-256，并检查遗漏的额外文件。拒绝符号链接及越界路径；退出码 0 表示一致，2 表示不一致。

只有完成新版本制作并核查真实文件后才重建清单：

~~~bash
python tools/verify_bundle.py . --write-manifest
~~~

只有**根目录自己的** `sha256_manifest.json` 从清单排除；子目录内同名的历史清单仍被记录和校验。Python 缓存目录与 `.pyc` 不纳入内容清单。收到他人包时先校验，不先重写清单。根清单不能自证其身份，整体 ZIP 的哈希需要另外保留。

## 2. 可选结构化发布记录：schema 2

默认工作流使用设计卡、真实审读报告和自动文件索引。以下完整schema用于需要机器检查记录关系的项目；不要求一般制作任务先填写全部模板。它保留原严格逻辑，未填写模板的BLOCKED只描述该模板状态，不是已完成实图的审美判定。

~~~bash
python tools/release_gate.py templates/release_record.json --root .
~~~

未经填写的模板必须返回 `BLOCKED`、退出码 2。这是正确行为。所有实际证据路径都相对 `--root`，不得指向包外、绝对路径、符号链接或空文件。

对象身份按**已经验证的实际文件**统一：解析后转为规范的 root-relative 路径，再与 SHA-256 配对。`raw.csv`、`./raw.csv` 以及同一内部路径中多余的 `./` 或重复分隔符指向同一身份；这同时用于数据输入、最终对象、冻结快照和实际审阅对象，不能靠路径写法规避来源冲突或制造对象不一致。仍拒绝含 `..` 的路径、绝对路径、包外路径及任一级符号链接；规范化不会放宽这些限制。不对文件名统一转小写，在区分大小写的 POSIX 文件系统上不同大小写的真实文件仍不同。文件路径规范化不改变已有内部 `source_selector` 语义，例如 Excel 工作表名自身仍按其不区分大小写规则核对。

`review_record.json` 和 `release_record.json` 使用 **schema_version=2**；旧 schema 1 不会自动兼容。其他模板有各自的 schema，不因此统一改号。

### 2.1 逐图、逐版的最终对象

`figure_ids` 是完整待交付图集；`figure_versions` 为每张图指定唯一最终版本，例如 `{"Fig1":"v07","Fig2":"v04"}`。`final_artifacts` 每项需有：

~~~json
{
  "figure_id": "Fig1",
  "version_id": "v07",
  "kind": "publication_export",
  "path": "figures/Fig1_v07.pdf",
  "sha256": "填写该实际文件的64位小写SHA-256"
}
~~~

每图必须包含以下六种身份。一个真实文件可同时承担两种身份，但应各记一项；例如同一论文页包含图注与正文上下文。附加的最终对象也要列入，最后一轮必须检查其冻结字节。

| kind | 对象 |
|---|---|
| `editable_source` | 可编辑母版或实际构建入口及其已封装依赖 |
| `publication_export` | 实际投稿/排版使用的最终图 |
| `raster_preview` | 用于独立读图的实际渲染预览 |
| `manuscript_page_preview` | 图放回目标版面的整页预览 |
| `caption` | 对应版本的图注 |
| `manuscript_context` | 引用、解释该图的正文上下文 |

`spec_files` 指向已经填写的图规格、科学契约等依据。仅列一个入口不自动证明它的所有依赖齐全，仍须完成干净目录重建。

### 2.2 每图六维检查及六尺度适用性

`quality_checks` 是数组，每图一项，每项有 `figure_id`、`version_id`、`checks`、`scale_requirements`。`checks` 必须分别覆盖：

`science_data`、`reader_understanding`、`visual_style`、`actual_size`、`text_consistency`、`reproducibility`。

每一维为 `{"status":"PASS","evidence_paths":["qa/真实报告.md"]}`。只能根据实际完成的工作填写；上层六维通过还必须有对应最终版本的独立审阅覆盖，不能用一个包级别 PASS 代替某张图。

`scale_requirements` 必须显式列出全部六项：

~~~json
{
  "full_resolution": {"required": true},
  "detail": {"required": true},
  "actual_size": {"required": true},
  "manuscript_page": {"required": true},
  "grayscale": {"required": true},
  "color_accessibility": {"required": true}
}
~~~

前四项必须检查。灰度与色觉可达性若在具体项目中不适用，可设 `required:false`，但还要提供 `reason` 和非空 `evidence_paths`，记录独立审查的适用性判断。不能因为没有做检查而填 N/A。脚本只检查理由和证据是否存在，不判断该豁免是否科学合理。

`full_resolution` 看整体原生渲染，`detail` 看局部细节，`actual_size` 看实际使用宽度，`manuscript_page` 看整页关系；`grayscale` 与 `color_accessibility` 需在适用时查看相应检查视图。四/六尺度结构记录齐全也不等于画面已经可读。

### 2.3 审读记录如何覆盖图与版本

release 的 `review_rounds` 示例：

~~~json
[
  {"round":1,"records":["qa/reviews/r1_reader.json"]},
  {"round":2,"records":["qa/reviews/r2_science.json","qa/reviews/r2_visual.json"]},
  {"round":3,"records":["qa/reviews/r3_science.json","qa/reviews/r3_reader.json"]}
]
~~~

同轮多个角色放在同一个 `records` 数组。包中轮号从 1 连续编号；每张图必须至少被三个不同轮次实际审读。每张图按**自己最后一次受审的轮次**核对最终版本：Fig1 在第 3 轮结束，Fig2 修到第 4 轮，不要求未变化的 Fig1 机械追加第 4 轮。

每份 review 必须有唯一 `review_id`、`reviewer_id`、`context_id`、`role`、`round`、带时区的 `started_at`/`completed_at`、`evidence_note`。起止必须形成正时间区间。对同一张图，后一轮最早开始不得早于前一轮所有角色的最晚结束；不能把同时发生的三次审读写成三轮。这个次序只在同一张图内部检查，不要求不同图全局串行。如实填写 `fresh_context`、`uninvolved_in_creation` 与 `actual_viewing.images_seen`；跨轮不能复用同一 `context_id`。同一模型可在真正新的上下文中重新审稿，不要求购买三个不同模型。

`figure_ids` 列出该记录负责的图。`viewed_artifacts` 使用与上面相同的五字段对象，说明实际看过/读取的文件；历史版本也必须可取得并且哈希匹配。`figure_checks` 逐图逐版填写：

~~~json
{
  "figure_id":"Fig1",
  "version_id":"v07",
  "checks":{
    "visual_style":{"status":"PASS","evidence_paths":["qa/r3_visual.md"]},
    "actual_size":{"status":"PASS","evidence_paths":["qa/r3_visual.md"]}
  },
  "scales_checked":["full_resolution","detail","actual_size"],
  "actual_size_method":"填写实际宽度和查看方式；100%缩放字样本身不足以说明物理尺寸",
  "reader_restatement_without_caption":null,
  "reader_restatement_with_caption":null,
  "evidence_note":"填写该图的真实观察和定位"
}
~~~

上例只是字段说明，不是本包实际通过报告。每位审稿者只填写真正负责的检查。同一图同一轮可由多人合并覆盖六维、适用尺度和文件，不强迫一个角色包办全部专业判断。若一份记录跨多张图、各图实际审读时间不同，可在各 `figure_checks` 中成对提供 `started_at` 和 `completed_at`，区间必须在所属 review 的总区间内；否则沿用总区间。逐图时间用于轮次排序、最终冻结检查和 finding 时间，不让一个较晚完成的其他图人为阻塞本图。负责 `reader_understanding` 且判 PASS 的记录必须填写不看图注与看过图注后的两段实际复述。

最后一轮要求：该图所有审阅条目均针对最终版本；该图每项已分配检查均通过；六维与适用尺度合计完整；所有最终对象的路径和哈希实际被检查；每条最终检查至少关联一张最终哈希的图像。某个角色仍把本图检查判为 `BLOCKED` 时，不能用另一个角色对同一维度的 PASS 抵消。

共享多图 review 的总体 `result` 反映整份报告：其中 B 图失败会使总体为 `BLOCKED`，但 A/C 各自检查均通过、版本与证据完整且问题已闭合时，可以在这一轮完成它们自己的最终审读。B 图应继续后续轮次、修复并独立闭环。无需为使门禁通过而拆成多份内容相同的报告，也不要求已经完成的图陪同重复审读。早期 `BLOCKED` 记录可以保留，但问题必须进入缺陷闭环。`PASS` 记录不能内部同时包含 `BLOCKED` 检查；`BLOCKED` 记录必须至少有一项已分配检查为 `BLOCKED`，总体结论与检查状态应一致。

### 2.4 每条 finding 必须进入缺陷闭环

review 的 `findings` 每条至少含：

~~~json
{
  "id":"F03",
  "defect_id":"D008",
  "figure_id":"Fig1",
  "version_id":"v04",
  "severity":"P1",
  "description":"填写可定位的问题、影响和依据",
  "evidence_paths":["qa/r1_science.md"]
}
~~~

在每份 review 内，每个存在 `BLOCKED` 检查的 `(figure_id, version_id)` 都必须有该份 review 对应的 finding。另一张图、另一个版本或另一份 review 的 finding 不能代替它；一份多图 review 只要有某张失败的图漏记问题，也会阻止发布。多个失败维度可以合并描述同一图/版本的真实问题，无须为了满足记录结构拆成重复 finding。

release 的 `defects` 用 `source_findings:[{"review_id":"R1_SCI","finding_id":"F03"}]` 反向关联。多个审稿者观察到同一问题可以并入同一缺陷，但各自的 review 仍保留自己的 finding，每条 finding 都必须出现且只能映射一次；不能删除坏评、漏抄问题或将 P0/P1 降级成 P2。后续关闭缺陷不要求改写早期的 `BLOCKED` 结论。非阻断观察也可写入 `PASS` review 的 findings，但同样要完整跟踪、说明处置并独立核实。

每个 defect 还需：`id`、`figure_ids`、`severity`、`status`、`resolution`、`independently_verified:true`、`verification_paths`、关闭时间和 `verified_versions`。通常用 `verified_at`；跨图分别核实关闭时，改用完整的 `verified_at_by_figure` 映射，每张涉及的图一个时间，不能同时填写这两种方式。`verified_versions` 覆盖该缺陷涉及的每张最终图，例如 `{"Fig1":"v07"}`。

P0/P1 必须 `CLOSED`。P2 可 `CLOSED`，也可 `ACCEPTED_WITH_RATIONALE`，后者仍需明确质量取舍与独立核实。每张图的关闭时间都必须不早于该最终版本的冻结时间，并不晚于该图最终审阅完成时间。对于关联的每条源 finding，还必须不早于其可用/观察时间。

finding 未填 `observed_at` 时，默认在对应图的该次审读完成后可用；若确实在审读途中发现并记录问题，可填写带时区的 `observed_at`，它必须落在对应图的审读区间内。不能写一个任意早年日期来绕过时序。这样既支持“先发现、在报告结束前完成修复核实”的真实过程，也阻止关闭时间早于问题发现。共享缺陷分别涉及 Fig1 和 Fig2 时，各图只对自己的源 finding、冻结时间与最终审读时间建立上下界。作者在审稿前发现的问题也可记录，`source_findings` 可为空，但不能据此漏掉审稿 finding。

### 2.5 数据验证范围：单图与混合图

`data_validation` 按最终图填写 `figure_id`、`version_id`。一张不分面的概念图可以直接使用 `scope:schematic`，不需要人为制造面板。具有不同证据类型的复合图必须使用 `scope:mixed` 容器，让每个面板分别声明核查范围，不能用整图一个“保守口径”隐藏不同分析是否真正完成。

#### 三种实际核查路径

普通单图记录或 mixed 容器的每个叶子都包含 `scope`、`frozen_inputs`、`verified_operations`、`unverified_operations`、`raw_observations_accessed`、`underlying_analysis_recomputed`、`evidence_paths`。每个输入至少有 `path`、`sha256` 和 `input_role`。

| scope | 必须具备的依据与状态 | 可以声称的验证 |
|---|---|---|
| `analysis_reproduction` | 原始观测输入 `raw_observations`；实际取得观测且完成相应分析复算；两个布尔标志均为 true | 从所列观测按分析定义重新计算统计/分析，再核对绘图 |
| `plot_reproduction` | 冻结且可定位的 `summary_table`、`source_summary` 或 `model_output`；`underlying_analysis_recomputed:false`；非空 `unverified_operations` | 忠实重画所列汇总值/模型结果，核对转录、单位、区间、坐标和表达；没有验证未取得的底层观测或原计算 |
| `schematic` | 科学定义输入 `scientific_definition`；`underlying_analysis_recomputed:false` | 按方法定义、公式和科学契约核对示意关系，没有声称统计复算 |

`raw_data` 等原始观测别名不能使原始数据绕入绘图复现路径。需要从原始数据重新算均值、筛选、拟合或其他分析时，应记录实际分析复现。只有已有汇总或模型输出时，不因能重画图而声称独立验证了原始分析或模型运行。

#### 已报告汇总和模型输出的来源身份

plot 路径的定量输入另需 `source_kind`、精确 `source_locator`、`source_version`（亦接受既有 `version` 字段）和 `provenance_evidence_paths`：

~~~json
{
  "path":"frozen_inputs/reported_values.csv",
  "sha256":"填写实际文件的64位SHA-256",
  "input_role":"source_summary",
  "source_kind":"source_summary",
  "source_locator":"填写来源URL或DOI，以及表/图/行/模型运行记录的精确位置",
  "source_version":"填写原来源版本或日期",
  "provenance_evidence_paths":["qa/input_provenance.md"]
}
~~~

`summary_table` 与 `source_summary` 视为同一来源类别；`model_output` 保留模型结果身份。`input_role` 不得与记录的原始 `source_kind` 冲突。同一冻结文件可能合法包含不同子源，例如 Excel 的 Raw 工作表保存原始观测，Reported 工作表保存已报告汇总。此时各输入必须增加稳定的文件内部 `source_selector`，并分别保留精确来源、版本和 `provenance_evidence_paths`：

~~~json
{"source_selector":{"type":"sheet","name":"Raw"}}
~~~

支持的内部定位为：`sheet` + `name`、`hdf5_dataset` + 绝对内部 `path`、`npz_array` + `name`、`json_pointer` + `pointer`、`csv_columns` + 非空列名数组 `columns`。不要在 selector 中夹带其他字段。Excel sheet 名按不区分大小写归一化，HDF5 内部路径进行明确的路径归一化，CSV 列集合不受排列顺序影响。来源报告说明各子源的真实身份和取用方式；文件整体 SHA-256 仍照常核验。

明确的不同子源可以分别进入原始分析与绘图复现路径。同一子源重贴原始/汇总身份仍被阻止；存在身份冲突却没有内部 selector 时也被阻止。单纯换一个 `source_locator` URL 不会改变内部身份。程序不自动打开容器判断 selector 是否确实对应这些内容，不把子源命名当作数据真实性证明；独立科学审查仍须核对实际容器与来源报告。

程序能检查身份矛盾、缺来源和哈希变化，不能只根据 CSV 外形判定它究竟是原始观测还是汇总。若来源身份本身被虚构，仍须由独立科学审查揭示；本程序不认证数据真实性。

#### mixed 容器与完整面板覆盖

先在 release 的 `figure_panel_ids` 声明完整面板集合，或用 `figure_spec_files` 指向包含 `panels` 的具体 JSON 规格。不能从已经提交的 `panel_scopes` 反推出“应检查哪些面板”，否则漏项会自我掩盖。

~~~json
{
  "figure_panel_ids":{"Fig1":["a","b","c"]},
  "figure_spec_files":{"Fig1":"specs/Fig1.json"}
}
~~~

两种来源只给一种也可以；同时给出则必须一致。`figure_spec_files` 的 JSON 必须有匹配的 `figure_id`；其 `panels` 接受字符串 ID，或包含 `panel_id`/`id` 的对象。仅把规格路径放入一般 `spec_files` 不代表已经设置这个面板覆盖映射。

以下只展示路由骨架，各面板仍必须填写上面的全部叶子字段，否则 gate 会阻止：

~~~json
{
  "figure_id":"Fig1",
  "version_id":"v07",
  "scope":"mixed",
  "panel_scopes":[
    {"panel_id":"a","scope":"analysis_reproduction"},
    {"panel_id":"b","scope":"plot_reproduction"},
    {"panel_id":"c","scope":"schematic"}
  ]
}
~~~

每个面板按自身路径验证输入、原始观测/分析标志、已验证与未验证范围及证据。`panel_scopes` 非空，panel_id 唯一，必须恰好覆盖声明集合；漏面板、额外面板或重复面板均阻止。mixed 顶层不能再写一个总的 `underlying_analysis_recomputed:true` 或其他叶子结论，以免把部分复算扩张为整图复算。

若一张多面板图确实全部使用同一范围，可以保留普通 scope，并用 `panel_ids` 显式列出全部已声明面板。其操作与证据仍要覆盖每个面板。无分面的普通图无需这两个面板字段。发布结果会同时返回整图路由与逐面板 scope；这些记录不替代真实科学定义、数据和统计核查。

### 2.6 干净重建、冻结、最终审读、打包的顺序

正确顺序是：**干净目录重建 → 冻结最终对象 → 对这些字节做最终实图审读与缺陷复核 → 检查发布记录 → 只打包冻结对象。** 如果最后一次修图改变字节，更新版本并重新执行受影响的重建和审查，不能在发布时悄悄重绘。

`rebuild.figures` 每图一项，必须包含：

- `figure_id`、最终 `version_id`；
- `status:"PASS"`、`clean_directory:true`、真实 `evidence_paths`；
- 带时区的 `completed_at` 和稍后或相同的 `frozen_at`；
- `frozen_snapshot`：以 `{path,sha256}` 记录该图所有最终对象，和 `final_artifacts` 恰好匹配。

不同图可以分别重建、分别冻结。该图最后一轮审稿的开始时间必须在自身重建和冻结之后。`packaging.content_policy` 必须为 `FROZEN_ARTIFACTS_ONLY`，`regenerate_during_packaging` 必须为 false。脚本不生成 ZIP，也无法监视之后发生的写入；打包前重跑 gate，打包后校验 ZIP 与冻结文件。

### 2.7 输出与边界

成功结果为 `TECHNICAL_RECORD_PASS`，退出码 0；缺项、旧版、错误哈希、漏图/漏轮、未闭问题等返回 `BLOCKED`，退出码 2。输出包含逐图轮次、最终版本、各维覆盖、必需尺度与豁免。

它能发现自相矛盾或不完整的记录，不能判断审稿者是否诚实、是否真看懂图、统计输入是否真实、科学结论是否成立、风格是否精致，亦不自动认定 N/A 合理。真实审稿、技术观察和结构校验分别保留，不能互相替代。

## 3. 图件技术预检

~~~bash
python tools/figure_preflight.py examples/outputs/quantitative_examples.pdf --width-mm 180
python tools/figure_preflight.py examples/outputs/quantitative_examples.svg
python tools/figure_preflight.py examples/outputs/quantitative_examples.png --width-mm 180
~~~

PDF 报告页面物理尺寸、给定宽度下的提取字号、出页文字、字体嵌入和位图有效 dpi；SVG 报告文字/图像节点、外链、视图框和可提取字体名；栅格报告像素、色彩模式、实际宽度对应 dpi、alpha 范围。

这些输出不证明语义正确、文字能读清、没有遮挡、原生细节真实或图片可信。字形可能提取正确却渲染错误，也可能因转轮廓而没有 text 节点；要结合可编辑母版与实际渲染查看。

## 4. 可选重建离线阅读版

需要 **Node.js、`marked` 包与 Pandoc**。已经提供的 HTML 不需要这些依赖；只有编辑 Markdown 后重建阅读版时使用：

~~~bash
node tools/build_handbook.mjs
~~~

该脚本根据已存在的 Markdown 和所列预览生成根目录 `HANDBOOK.html`，不是科研图生成器，也不会给图做验收。依赖通过正常 Node 模块解析寻找；当前托管环境还可使用其已经提供的运行时模块目录。普通电脑在工作副本中安装 `marked`，并按 [Pandoc 官方安装说明](https://pandoc.org/installing.html) 安装命令行工具。缺依赖时先安装或使用现成 HTML，不修改已交付的科学图文件。

公式在构建时由 Pandoc 转成内嵌 MathML，并保留原 TeX annotation。成品阅读页没有公式 CDN 或在线渲染脚本；代码块中的 TeX 保持代码。构建器根据已安装 Pandoc 的选项选择 `--math-method=mathml` 或兼容的 `--mathml`，转换警告或失败会阻断生成，不静默把失败公式当作已排版公式。参见 [Pandoc 官方数学输出说明](https://pandoc.org/MANUAL.html#math-rendering)。

重建 HTML 会改变文件哈希；因此应在该手册的最终版面检查与整包清单冻结之前运行。科研图的 release gate 与交接手册自身的阅读版制作是不同的检查对象。

## 5. 如何运行工具测试

在独立临时目录中使用合成样例测试发布检查工具。

~~~bash
python tools/tests/test_release_gate.py
~~~

测试覆盖版本、文件映射、来源、逐图判断、时间顺序和未关闭的问题。

## 6. 可选色觉模拟校样

`color_vision_proofs.py`为已经确认使用sRGB的PNG生成protan/deutan/tritan模拟及四格并排校样；默认severity为100，按colorspacious官方教程使用`sRGB1+CVD → sRGB1`转换。它保留输入、不缩放像素，记录依赖版本、源/输出哈希、参数、灰阶控制和显示裁到色域的比例。校样生成成功后仍需实际判断类别、顺序、正负与关键标记能否解码。

~~~bash
python -m pip install -r tools/requirements-color-vision.txt
python tools/color_vision_proofs.py examples/outputs/quantitative_examples_96dpi.png --output-dir color_vision_review --assume-srgb
~~~

先按来源和色彩管理确认输入是sRGB，再传`--assume-srgb`；该开关记录调用者的确认，不自动转换未知ICC色彩配置。透明图在白底合成后模拟，适用于本包白底论文示例；其他背景须先生成实际背景校样。模拟是读图诊断之一，其生成报告不输出科学/视觉PASS，也不替代有实际读者参与的可访问性审查。正式图不使用模拟后的颜色作为新数据源。方法依据见[官方教程](https://colorspacious.readthedocs.io/en/latest/tutorial.html#simulating-colorblindness)。

## 7. 旧版跨平台统一重建

v1.3论文默认路线见`examples/fig1_paper_suite/README.md`和`examples/README_PAPER_PLOTS.md`；使用实际TeX生成论文页。以下运行器保留为v1.1教学母版的重建入口。

`run_examples.py`将示例输入复制到包外新目录，从独立cwd重建并保存命令、环境、日志、输入不变性和产物哈希。

```text
python -X utf8 tools/run_examples.py --output-dir "../figure rebuild 中文" --verify --independent-svg
python -X utf8 tools/tests/test_portability.py
```

安装、PowerShell 7、macOS/Linux命令和原生CI矩阵见[第15章](../handbook/15_portable_execution.md)。`--groups`可选择statistics、architecture、qualitative、focus。正式交接以实际用到的全部图和版本为重建范围。清单统一使用相对POSIX路径，文本明确UTF-8，现有文件保留，重建输出使用新目录。


## 原生图件边界测量（v1.3）

`audit_figure_geometry.py`读取单页原生PDF，用声明DPI与白底阈值测量可见内容四侧留白，记录物理画幅、文字span和文件/渲染身份。不给最小值时只测量；给定值时按当前项目合同检查，不把它当通用期刊规范。内部节点间距、端口、连线路由与论文caption仍需实图审读。

```bash
python tools/audit_figure_geometry.py --compiled examples/fig1_paper_suite/compiled --output geometry_report.json --minimum-outer-mm 1.0
```

也可重复使用`--pdf path/to/figure.pdf`检查指定文件。整页论文PDF应走对应的页面审读，不传入此单图测量入口。声明full-bleed的图按自己的合同另检。

## 8. v1.5真实案例：冻结与最终证据链

当前正式入口为 `run_real_reproductions.py`，注册案例见 `examples/real_paper_reproductions/CASE_REGISTRY.json`。该运行器复制明确输入到包外新目录，从无关cwd调用各类构建器，并记录实际执行、输入不变性与产物哈希。未传冻结记录的运行是开发构建，最终复现计数为0。

完成全文研究、流程集成和候选修复之后，按以下顺序执行；路径和epoch名使用本次尚不存在的新名称：

```text
python tools/workflow_freeze.py freeze --record qa/V1_5/freeze/FREEZE_epoch01.json --epoch epoch01
python tools/workflow_freeze.py verify --record qa/V1_5/freeze/FREEZE_epoch01.json
python tools/run_real_reproductions.py --output ../build_final_epoch01 --font-profile paper-serif --workflow-freeze qa/V1_5/freeze/FREEZE_epoch01.json
python tools/audit_native_outputs.py --run ../build_final_epoch01 --output ../build_final_epoch01/NATIVE_OUTPUT_AUDIT.json
```

实际环境需要指定TeX时使用 `--engine` 和 `--tex-env`，主稿字体使用 `--paper-fonts`。记录本机平台、Python、TeX及实际工具版本作为 `NATIVE_ENVIRONMENT.json`。审计会实际打开并解码每例图PDF、PNG和论文PDF，核对嵌入字体、编译记录、来源稳定性及SHA；它不填写视觉判断。

将本次不可变构建目录和环境证据完整保存到包内 `qa/V1_5/final/<epoch>/`，保留运行报告原件及其内部相对路径。中间记录应留在项目自己的工作目录。

随后对同一锁定产物完成R1、R2、R3三个新的独立上下文实际审读，逐图记录科学忠实、九项原图同宽比较、风格、全部正式尺寸、图文与灰度等检查及真实起止时间。科学忠实的定义见本文件开头及作者主张规则。开发自检、脚本解码、旧视觉报告均不抵扣这三轮。

最终benchmark记录引用同一个工作流冻结、完整论文分析、发布记录、各case构建/比较和原生执行证据，并增加：

```json
{
  "delivery_scope": {
    "path": "DELIVERY_SCOPE.json",
    "sha256": "填写当前冻结文件的实际SHA256"
  }
}
```

按实际项目选择平台和报告范围。缺少单独约定时，正式验证按 Linux 和 Windows 两个平台执行。

```text
python tools/validate_frozen_benchmark.py qa/V1_5/final/<epoch>/BENCHMARK_RECORD.json
python tools/workflow_freeze.py verify --record qa/V1_5/freeze/FREEZE_epoch01.json
```

`FROZEN_BENCHMARK_RECORD_PASS` 是证据链、身份、时序、范围和计数通过；独立审读的具体图面依据仍保留。统一冻结后若修改生产输入，建立新epoch并重新构建最终全套案例及三轮终验。打包只复制已经锁定的字节，交付前校验压缩包与冻结产物一致。


## 9. 完整原图身份与最终案例选择

`FINAL_SELECTION.json` 明确选择 101 个最终候选（25 方法、40 定量、36 定性）；V05/P109 与 V14/P115 保留历史记录但零计数。`build_real_case_registry.py --require-resolved` 要求每个入选案例的固定源 PDF SHA、该版本本地图号、完整阅读对象及实际读图事件能够闭合。正式版与预印本编号变化由显式 `source_figure_identity_map.json` 映射；被替换的旧版整图保留独立版本名，不以同号猜测等价。

最终 `workflow_freeze.py freeze` 固定这份选择及全部输入。`run_real_reproductions.py --workflow-freeze FROZEN.json --output NEW_OUTSIDE_PACKAGE_DIRECTORY ...` 自动仅构建这 101 项，并拒绝不完整或额外的最终选择。没有 `--workflow-freeze` 的 `--cases` 构建仍是开发构建，不能转记为最终三轮验收。

构建与 native output audit 完成后，把整个 run 目录原字节复制到 `qa/V1_5/final/epoch_001/native_linux/`，逐文件核验 SHA。不能重新生成或修饰已审图件。`build_frozen_review_packet.py --run qa/V1_5/final/epoch_001/native_linux --output qa/V1_5/final/epoch_001/review_packet` 生成盲读、完整原图同宽比较、细节、整页、灰度/色觉诊断和空白 R1/R2/R3 表单。它不生成实际看图事件、独立性声明或质量结论。其依赖与 `color_vision_proofs.py` 相同，见 `requirements-color-vision.txt`。

每轮每例的 reviewer 必须先盲读图，再读取 figure.tex、caption、body、完整稿件页与原图，并实际打开该例的六类 final artifact；表单中的路径/哈希只是可用材料，不代表已经阅读。科学忠实规则以根目录 `AUTHOR_CLAIM_FIDELITY.md` 为准。


实际三轮表单分别填完并关闭全部确认缺陷后，运行：

```bash
python tools/assemble_frozen_benchmark.py \
  --packet qa/V1_5/final/epoch_001/review_packet/PACKET_MANIFEST.json \
  --reviews qa/V1_5/final/epoch_001/reviews/R1_methods.json qa/V1_5/final/epoch_001/reviews/R1_quantitative.json qa/V1_5/final/epoch_001/reviews/R1_qualitative.json qa/V1_5/final/epoch_001/reviews/R2_methods.json qa/V1_5/final/epoch_001/reviews/R2_quantitative.json qa/V1_5/final/epoch_001/reviews/R2_qualitative.json qa/V1_5/final/epoch_001/reviews/R3_methods.json qa/V1_5/final/epoch_001/reviews/R3_quantitative.json qa/V1_5/final/epoch_001/reviews/R3_qualitative.json \
  --output qa/V1_5/final/epoch_001/assembled
```

若实际审阅记录有 finding，额外传入 `--defects 已完成独立闭环的缺陷JSON`。装配器逐字搬运实际审核的6项检查、9项比较、两次阅读复述、风格和尺度观察；它拒绝 PENDING、缺失实际查看、缺失可见依据、跨轮复用上下文或轮次时间重叠。`RELEASE_GATE_RESULT.json` 与 `FROZEN_BENCHMARK_RESULT.json` 都由既有门禁真实执行产生，不能用装配动作代替质量审阅。

最终文献记录同时绑定 `catalogue.json`、`formal_material_scope.json` 与 `source_registry.json`。补材用何种历史字段名不影响固定源身份；实际事件仍必须匹配该论文登记的源 SHA 与合法页码，未知源、错页、未闭合补材继续阻塞。
