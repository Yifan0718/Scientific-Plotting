# v1.4 · 62篇论文、113幅目标图研究扩展

本扩展新增 **62篇不同论文、113幅已完成逐图审阅的目标图**，其中每篇均检查Fig.1。研究覆盖语言模型与智能体、视觉语言与表征、三维与视频、图学习、世界模型与机器人、训练与推理系统。先看 [PAPER_ATLAS_62.md](PAPER_ATLAS_62.md) 可按领域或图的表达任务找到案例；完整逐篇观察在三个分组报告中。

本目录提供中文分析、书目与字体测量。按固定版本的 PDF 链接、页码和边界框可定位原图。

## 读者入口

| 需要什么 | 打开文件 |
|---|---|
| 按领域与图类型选参考，读每篇短评 | [PAPER_ATLAS_62.md](PAPER_ATLAS_62.md) |
| 在表格里筛选论文、图号、页码、字体、宽度 | [catalogue.csv](catalogue.csv)，113行，每行一幅选定图 |
| 完整结构化论文与图元数据 | [catalogue.json](catalogue.json)，62条论文记录及其113条图记录 |
| 引用所检查的具体论文版本 | [papers_62.bib](papers_62.bib)，62条UTF-8 BibTeX记录 |
| 追踪源PDF版本与字节身份 | [source_identity.json](source_identity.json) |

| 查综合字体指南的技术来源与输入 | [TECHNICAL_SOURCES](TECHNICAL_SOURCES.md)、[62篇输入快照](group_b/font_guide_inputs_62.json) |

## 62与113怎样计算

| 分组 | 新增论文 | 选定图 | 详细观察 | 字体证据 |
|---|---:|---:|---|---|
| A：语言模型、工具、检索与智能体 | 20 | 38 | [RESEARCH](group_a/RESEARCH.md)、[语义分镜规则](group_a/SEMANTIC_COMICS_RULES.md) | [FONT_FINDINGS](group_a/FONT_FINDINGS.md)、[spans](group_a/font_spans.json) |
| B：视觉、多模态、图形与视频核心条目 | 20 | 39 | [RESEARCH](group_b/RESEARCH.md) | [FONT_FINDINGS](group_b/FONT_FINDINGS.md)、[spans](group_b/font_spans.json) |
| B补充：GAT、GraphSAGE | 2 | 2 | [EXTRAS](group_b/EXTRAS.md) | 合入B组元数据与字体证据 |
| C：世界模型、机器人与系统 | 20 | 34 | [RESEARCH](group_c/RESEARCH.md) | [FONT_FINDINGS](group_c/FONT_FINDINGS.md)、[spans](group_c/font_spans.json) |
| 合计 | **62** | **113** | 62幅Fig.1，其余为51幅补充图 | 175个字体审计区域：62个正文区域与113个图区 |

论文以作品身份计数，版本不同不重复计篇；同时检查规范化标题、论文ID和PDF SHA256的唯一性。图以`paper_id:figN`计数，同一图不同裁剪、全页上下文和重渲染均不重复计图。每个最终目标图都具有成功的单图视觉审阅记录；未完成、被替换的裁剪和可选旧文复访不进入113。

## 页码、bbox与宽度

所有页码从PDF第一页起，以1开始。坐标采用MuPDF的页面左上原点，单位为 **PDF bp = 1/72英寸**，bbox顺序为`[x0, y0, x1, y1]`。主图注排除在图区外，图内标签和子图说明按原审计范围保留。C组同时保留人工完整裁剪框和细化后的可见墨迹框，两者不被合并或互换。

`native_visible_width_pdf_bp`是实际可见图形的宽度，不是作者源文件artboard，也不是逆向恢复的`includegraphics`宽度。复核字号缩放时，分母应使用实际被插入/裁剪的PDF页面框；只有插入框恰好等于可见图框时，才可直接使用这里的可见宽度。PDF bp与TeX pt也不同：1 TeX pt为1/72.27英寸。

## 字体证据怎样使用

113幅图中 **18幅`font_summary`为空**。这是“选定区域没有形成可用字体摘要”的计数，不是字体家族未知率。可提取文字也可能来自匿名Type3或`font000…`子集，部分图还混有栅格标签、轮廓文字或只剩子图标题。正文家族不用于填补这些未知值。

SAM2最终记录已采用Type3回退修正：Fig.2有6条可见标签、字号约7.8806 bp；Fig.3有10条、字号约6.5533/7.4894 bp，真实家族仍为未知。名称中的`18pt`、PDF bold位与视觉外观也不单独证明字号、字重或原始字体声明。

公共span严格只保留字体PDF名、字号、bbox、字符数与文本SHA256；来源全文和连续原文已去除。匿名/未知状态、粗斜体与提取范围保留在对应字体摘要、原始观察和审计区域记录中。字体方案应按普通说明、数学、代码、场景标签等职责选择，继续保留衬线、无衬线、CM、LM、继承正文及等宽代码等现有路线。

## 归纳的边界

每篇观察区分原图事实、方法职责与本研究提出的迁移规则。多标签索引帮助寻找同类信息任务，不把所有含图片、彩色节点或人物的图称为漫画。对象分镜需要可追踪的对象、操作和状态变化；清楚的数学架构、能力群像、结果图或接口对照同样是有效路线。完整图和方法段在所列一手来源中复核，本文不依赖摘要替代逐图观察。
