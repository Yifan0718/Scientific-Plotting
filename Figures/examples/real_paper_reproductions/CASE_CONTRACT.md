# 真实论文复现的单案例协议

版本 1.5。一个案例对应一篇固定版本论文的一幅完整原图及其完整科学任务。原图的多个面板合计一例；字体、大小、风格变体归在同例。原表转图另行登记，不计原图复现门槛。

## 目录与唯一来源

methods/M01_short_name/、quantitative/Q01_short_name/、qualitative/V01_short_name/ 分别拥有独立 case。

- sources.json：case_id, paper_title, authors, year, source_url, pdf_url, pdf_sha256, version, original_figure, pdf_page_1based, original_crop_pdf_bp, source_kind（original_figure / table_to_figure）, style, source_assets, attribution。未核实字段明确记录，不猜许可。
- scientific_brief.md：实际研究问题、图的职责、原文方法/实验位置、科学对象和关系、原图信息与重绘信息的逐项对应、重点与布局选择。
- caption.tex、body.tex：人工编写的自然 TeX；图注解释可见机制/结果，正文拥有完整公式和实验定义。
- data.csv / data.json / scene.json：数据或精确科学结构。抽取数据时附 extraction.json，记录原始数组、作者仓库 commit 或 PDF 轴标定、路径/像素取值和精度。
- assets/：真正参与信息表达的图像/插画。每个像素来源、裁切框、变换、hash 可追溯。论文真实输出不经生图或美化重算。
- build.py 或共享 renderer 加该例源：离线可重建。无外部绝对路径；UTF-8、空格路径可运行。
- figure.tex / figure.svg 等可编辑组合源、figure.pdf、figure.png、paper.pdf、original_reference.png（或可精确复取的配方）。
- build_report.json：依赖、输入/输出 hash、实际尺寸、嵌入字体、原生放置、编译结果。
- comparison.md / comparison.json：真实查看的原图与重绘文件、尺寸、科学完整性、阅读路径、重点、字体、留白、各类风格和廉价感检查。首次生成状态为候选；独立验收和修复后才放行。

公开资料保留版本与精确来源；完整第三方 PDF 留作研究输入。引文和许可管理放在来源台账，正式图文保持准确、肯定、清晰。

## 统一质量门槛

1. 先读原图图注和相关方法/结果段落，再制作。不能只照着框名临摹。
2. 真实关系、数值、条件、单位、统计语义、实验图像与身份全部准确，原图的重要信息全部有去向。
3. 同尺度比较原图与新图，评估贡献焦点、阅读路径、信息密度、字级、线条、图例、空白、局部和整页。
4. 手绘风格进入科学对象和实际动作；简笔线稿保留辨识结构；框图用清楚层级/端口；定量坐标及真实图像保持精确。风格不改论文字体与数学。
5. 不用无关贴纸、泛化机器人、机械等大卡片、过重阴影、无意义透视和色块制造“完成感”。
6. 字体/大小变体和独立审读不增加案例数。原表转图与真正原图复现分开统计。
7. 至少 21 幅完整方法图、51 幅完整其他原图通过逐例真实比较及独立复核后，整体门槛才成立。

## Renderer 接口

各组可使用独立实现；必须保留自然 TeX 图文、可重建源和上述 schema。共享 tools/method_renderer.py 面向方法图提供 Canvas.node/text/edge/group/raw 与 build_case。原生尺寸以毫米声明，标签角色读取 examples/figure_typography.tex，字体读取目标论文或 examples/paper_fonts.tex。颜色、样式和宏仅在各图局部有效。
