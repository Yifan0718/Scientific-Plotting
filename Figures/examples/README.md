# 论文图件与示例

从[真实论文整图工作台](real_paper_reproductions/README.md)查看重建方式。[案例索引](real_paper_reproductions/CASE_INDEX.md)逐项列出图件、实际论文页、数据来源、图注与正文。按图型选择请参阅[手册第 18 章](../handbook/18_example_gallery.md)。

| 制作任务 | 可查看的文件 | 重点 |
|---|---|---|
| 方法总览与网络架构 | [MoCo 图件](real_paper_reproductions/methods/M06_moco/figure.pdf) · [架构组合的输入说明](architecture_compositor/INPUT_STRUCTURE.md) | 对象端口、科学关系与公式 |
| 多方法图像比较 | [超分辨率对照图](real_paper_reproductions/qualitative/cases/V24/figure.pdf) · [排版说明](qualitative_grid/README.md) | 同步选区、观察位置与显示尺度 |
| 数值与资源开销 | [时间与显存比较](real_paper_reproductions/quantitative/Q21/figure.pdf) · [贡献焦点说明](contribution_focus/README.md) | 比较对象、指标单位与数据来源 |
| 真实栏宽与整页排版 | [多尺度架构整页](fig1_paper_suite/compiled/standard_multiscale/paper.pdf) · [六种兼容版式的历史记录](fig1_paper_suite/compatibility_outputs/INDEX.md) | 图面、图注和正文在目标版面的分工 |
| 统计图教学示例 | [整图图注和正文](CAPTION_AND_BODY.md) · [单栏图注](SMALL_PANEL_CAPTIONS.md) | 数据定义与不同阅读尺寸 |

## 统计图与排版示例

以下内容记录早期合成数据示例的设计、尺寸、文件名与验证方式。原教学工程中的 `outputs/`、`history/`、数据和独立构建脚本未随本包分发。复现本包中的真实论文图件，请使用上方工作台列出的命令。

| 图件 | 历史文件名（位于 outputs/） | 目标物理尺寸 | 权威图注 |
|---|---|---|---|
| 四面板整图 | `quantitative_examples.pdf/.svg/.png` | 180×126 mm | `CAPTION_AND_BODY.md` |
| a：类别计数单图 | `single_column_category_counts.pdf/.svg/.png` | 90×72 mm | `SMALL_PANEL_CAPTIONS.md` → `category_counts` |
| b：配对观察单图 | `single_column_paired_observations.pdf/.svg/.png` | 90×72 mm | `SMALL_PANEL_CAPTIONS.md` → `paired_observations` |
| c：时间曲线单图 | `single_column_timecourse.pdf/.svg/.png` | 90×72 mm | `SMALL_PANEL_CAPTIONS.md` → `timecourse` |
| d：共同色标单图 | `single_column_common_scale_heatmap.pdf/.svg/.png` | 90×72 mm | `SMALL_PANEL_CAPTIONS.md` → `common_scale_heatmap` |
| 论文整页示例 | `manuscript_page_demo.pdf/.png` | A4，210×297 mm；图以180 mm原宽嵌入 | 同一份 `CAPTION_AND_BODY.md` 提供图前、图注、图后文字 |
| 四个单栏位置的论文整页 | `single_column_manuscript_page.pdf/.png` | A4双栏，四个90×72 mm原尺寸位置 | 每张图直接读取 `SMALL_PANEL_CAPTIONS.md` 中各自的图注 |

全部数值来自固定种子的**合成教学数据**。图注清楚表达这一身份，文件元数据和 `data/SYNTHETIC_DATA.json` 保存对应来源。图面保留科学内容：对象、面板、样本数、单位、配对差值、均值与SD、图例和共同色标。构建方式、尺寸及验收状态集中在本说明和QA记录。

单独使用某张90 mm图时，配套放置其专属图注。四张小图各自交代数据单位、统计定义、样本/运行数和读图任务；大图的整段图注用于四面板组合。单图中的a–d保持与整图的面板身份一致，可在实际稿件中连同图注统一编号。

## 大图与小图如何共享逻辑

`plot_examples.py`只读一次冻结CSV，先计算共同统计对象，再用同一个 `draw_panel` 绘制两种placement。初始布局槽在整图中为65×33 mm，在单栏图中为66×42 mm。a–c使用完整布局槽作为数据区；热图d将横向空间分配给数据区、间距和独立色条，实际尺寸如下。

| 版面 | a–c数据区 | d热图数据区 | d色条 |
|---|---|---|---|
| 180 mm组合图 | 65×33 mm | 52.65×33 mm | 2.60×33 mm |
| 90 mm独立单图 | 66×42 mm | 53.46×42 mm | 2.64×42 mm |

面板标题与副标题按固定物理间距摆放。单图具有更高的数据区域，文字和标记保持实际尺寸。以上是数据区与色条各自的实际几何尺寸，区别于完整图幅的180×126 mm和90×72 mm。

当前字体为DejaVu Sans。坐标/图例刻度为7 pt，关键统计副标题为7.1 pt，热图数值为7.2 pt，轴标签7.5 pt，面板标题8.5 pt，面板字母10 pt。两种布局共用这些字号。配对点面积15 pt²、最小中心间距5.2 pt；每种placement根据实际坐标区域重新计算横向避碰，纵轴测量与单位ID保持不变。

PDF与SVG保留可编辑文字、路径、热图格和色条。PNG为300 dpi；整图为2125×1488像素，单图为1062×850像素。物理尺寸以PDF页面和SVG画布为准，栅格像素采用导出程序的取整。PDF的Title/Subject、SVG的Title/Description、PNG的Description均记录数据身份与目标尺寸。

## 四种比较及验收重点

| 面板 | 冻结数据与统计单位 | 绘制决定 | 对应核查 |
|---|---|---|---|
| a：类别计数 | 134个条目，类别互斥 | 单色零基线柱、精确计数 | A=24、B=37、C=31、D=42；计数完整 |
| b：配对观察 | 12个单位，各含A/B响应 | 同ID连线；类别内确定性避碰 | 平均B−A=0.25113752583333343，显示+0.25；4个单位下降；每种布局验证测量、ID和物理点间距 |
| c：时间曲线 | 每条件6次独立运行，各21步 | 每步跨运行均值与样本SD，ddof=1；颜色与实/虚线共同识别条件 | 42个condition-step组分别复算均值与SD；曲线终点100；两种布局统计相同 |
| d：共同色标 | 4个readout×5个setting | condition−匹配baseline；统一−0.6至+0.6、中心0；格内带符号值 | 20格实际范围−0.47至+0.51；全图同一尺度；灰度下用带符号数值读取差值 |

图注用“均值±1个样本SD”完整说明阴影身份，正文解释均值轨迹与运行间离散程度。内部统计核查分别维护估计量、误差身份和检验依据。

## 构建方法

早期教学工程用 `generate_synthetic_data.py` 按固定种子 271828 生成数据。`plot_examples.py` 负责出图，`manuscript_demo.py` 按原尺寸生成两类整页，`verify_examples.py` 检查统计量、字体、位置及图文对应关系。整页使用 180 mm 宽的组合图或四张 90 mm 宽的单栏图。当前版的论文排版方法见[手册第 16 章](../handbook/16_tex_collaboration.md)。

## 图文唯一来源与caption绑定

- `CAPTION_AND_BODY.md`：当前整图中英文图注、图前目的、图后解释。整页脚本直接读取其中英文图注和两个正文引用块。
- `SMALL_PANEL_CAPTIONS.md`：四个单栏caption ID、独立中英文图注、目标尺寸和读图任务。
- `outputs/build_report.json`：每个placement的caption源与ID、源文件SHA、尺寸、配对显示位置、统计对象和导出SHA。
- `outputs/manuscript_demo_build.json`：整页实际图幅、放置区间和输入/输出SHA。
- `outputs/single_column_page_build.json`：四个90 mm位置的图源、位置、源/目标尺寸、对应caption全文及输入/输出SHA。

`SMALL_PANEL_CAPTIONS.md`的四个二级标题即caption ID，必须与四个单栏layout的`caption_id`一一对应。每个ID保留一个`### English caption`块，块中包含非空的加粗标题及图注正文。ID章节可调整顺序，图件仍按ID匹配。排版脚本在创建任何论文页面前检查这些约束；重复/缺失ID、重复绑定、重复/缺失/空英文块会明确报错并停止。

整页脚本从源PDF读取实际高度，以180 mm原宽放置；当前图高126 mm。文本框溢出会停止构建。此示例采用A4内容页，具体期刊排版从目标稿件规定另行设置。尺寸改变后重新布局并核查，而非静默缩图。

四个单栏位置的左边界分别为10 mm与110 mm，图顶分别为13 mm与151 mm；每张图后以6 mm间距放置对应caption。caption为8 pt。整图内容页的caption为8.5 pt，图前与图后正文为9 pt。这些正文页提供实际图文结合的阅读检查，页面中的科学文字始终来自两份权威Markdown。

## 实际尺寸与灰度辅助图

每个PDF都有对应的以下检查图，文件名前缀与其图件相同：

- `*_pdf_render_check.png`：144 dpi的PDF渲染。
- `*_96dpi.png`：按目标物理尺寸生成的96 dpi校样；90 mm单图约341像素宽，180 mm整图约681像素宽。
- `*_grayscale_96dpi.png`：同一96 dpi校样的灰度版本。

两种整页也有这三种校样。`pdf_render_check.png`、`print_size_96dpi.png`、`grayscale_check.png`是当前整图的兼容入口。校样像素尺度便于检视；屏幕实际物理尺寸受显示设备影响，正式尺寸由PDF页面定义。

## 迁移到真实研究

先把当前论文的研究问题、术语与已成立结论映射到图件，再替换数据源、统计单位、指标和caption。原始数据核查、统计复算与逐图独立审读随新研究重新执行。新的图注以具体身份、条件和范围正向说明读法；图面不承载构建日志或验收宣言。

修改 `style.json` 时同时维护画布与源代码中的物理布局。目标期刊规格、文字密度和数据结构决定真实placement；本例的180 mm与90 mm是两个已经明确实现的教学布局。
