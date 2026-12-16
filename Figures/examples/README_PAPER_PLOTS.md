# 论文用定量图与定性图：TeX协作入口

这组 v1.3 示例把图面、数值计算与论文表达分开维护。图内保留坐标、方法身份、局部比较标注和紧凑收益锚点；论文标题、图注、指标定义与正文解释由 TeX 维护。六个纸面版式均由真实 pdfLaTeX 编译，PNG 是这些 PDF 的实际渲染。

## 输入和职责

| 来源 | 负责内容 |
|---|---|
| 原始CSV／图像、配置 | 数值、配对、方法身份、同源坐标、ROI、公共归一化、残差定义 |
| `build_paper.py` | 布局、矢量标记、精确裁剪、PGF图层、计算后数值宏、自动构建记录 |
| `paper/<版式>/caption.tex` | 人工精修的正式图注；脚本不会覆盖 |
| `paper/<版式>/body.tex` | 自然论文论述、定义与交叉引用；脚本不会拼接或追加句子 |
| `paper/<版式>/title.tex` | 论文样页标题；不进入图形 |
| 共享`paper_fonts.tex`与`figure_typography.tex` | 正文/数学配置与图内字号角色分开；默认图字继承roman，PGF测量和论文编译读取同一契约 |

`qualitative_grid/paper_configs/`提供三份纯科学输入配置，完全不含标题、图注和正文。`paper_outputs/metrics.tex`或每个定性输出目录中的`metrics.tex`只含数值宏。图注和正文使用这些宏，避免反复手填同一个结果；科学解释仍在TeX中编辑。

## 构建

在`examples/`目录运行（也可使用绝对脚本路径从任何工作目录调用）：

```text
python contribution_focus/build_paper.py --output-dir contribution_focus/paper_outputs_new
python qualitative_grid/build_paper.py --config qualitative_grid/paper_configs/with_reference.json --output-dir qualitative_grid/paper_outputs_new/with_reference
python qualitative_grid/build_paper.py --config qualitative_grid/paper_configs/without_reference.json --output-dir qualitative_grid/paper_outputs_new/without_reference
python qualitative_grid/build_paper.py --config qualitative_grid/paper_configs/single_column.json --output-dir qualitative_grid/paper_outputs_new/single_column
```

Python需要NumPy、Matplotlib、Pillow、PyMuPDF；TeX需要pdfLaTeX、PGF、standalone、PSNFSS与AMS字体。使用TeX Live或MiKTeX正常安装并把`pdflatex`放入PATH。参数采用路径对象和参数数组，文件使用UTF-8。生成目录必须是新目录，已有输入和输出都受保护。

字体配置与主论文一致时，PGF直接进入主论文TeX排版；示例使用`times,mathptmx,helvet`。生产项目可在`examples/paper_fonts.tex`这一个权威源中替换字体组合，然后重新构图与编译。当前图宽为双栏174.625 mm，单栏83.34375 mm；单栏图独立排版。

## 直接插入TeX

```tex
% Preamble: graphicx, pgf, catchfile; load the shared font source once.
% \input{examples/paper_fonts.tex}
\CatchFileDef{\ContributionCaption}%
  {examples/contribution_focus/paper/contribution_focus/caption.tex}%
  {\endlinechar=32}
\begin{figure*}[t]
  \begingroup
  \input{examples/contribution_focus/paper_outputs/metrics.tex}
  \centering
  \def\PaperPlotAssetPath{examples/contribution_focus/paper_outputs/contribution_focus}
  \input{examples/contribution_focus/paper_outputs/contribution_focus/figure.pgf}%
  \caption{\ContributionCaption}
  \label{fig:overview}
  \endgroup
\end{figure*}
```

`PaperPlotAssetPath`让定性图的栅格图层随项目迁移；具体路径相对主TeX工程根目录。PGF外层的注释符号`%`消除无意插入的TeX空格，真实编译时检查图宽与刊物的`\columnwidth`或`\textwidth`。也可将已编译PDF按原物理宽度用`\includegraphics`插入。正式样页由包内TeX工程编译，图号由`\label`和`\ref`管理。

### 多图、正文回引与合法 ID

每个生成目录的 `metrics_index.json` 保留原始 case/method/ablation ID、无损编码后的正式宏名、可读别名和被省略的歧义别名。`a-1`、`a_1`、`a1` 与大小写不同的 ID 各有独立正式宏；脚本不会用去标点或删数字后的名字覆盖另一个结果。当前示例中的 `\QualCameraReduction`、`\FocusQualityGain` 等无歧义别名继续可用。

单图可在图环境内载入 `metrics.tex`，让数值作用域同时覆盖图面和图注。正文若沿用这些局部别名，也在自己的组内重新载入对应文件。跨图交错引用时，使用独立绑定，数值不依赖最近载入的是哪一张图：

```tex
% Preamble, after the manuscript's font packages.
\input{examples/figure_metrics.tex}
\SFWBindMetrics{\ResultsA}{figures/A/metrics.tex}
\SFWBindMetrics{\ResultsB}{figures/B/metrics.tex}

% Caption or body text; each accessor keeps its own input set.
Set A improves quality by \ResultsA{FocusQualityGain} percentage points.
Set B improves quality by \ResultsB{FocusQualityGain} percentage points.
```

自定义 ID 的正式键从 `metrics_index.json` 的 `macro` 字段原样传入，例如 `\ResultsA{SFWValue...}`。重新绑定同一个访问器会创建新的数值集合；旧集合中已删除的字段会明确报错，旧值不会残留。`tools/check_tex_isolation.py` 真实编译两张图、图注、正文回引与宿主 TikZ 哨兵，并读取 PDF 的数字、字体、颜色和像素验证这一接口。

## 六个版式的设计决定

| 版式 | 第一眼焦点与论文版面处理 |
|---|---|
| 贡献焦点组合 | Ours菱形、Baseline到Ours的变化、+2.1 p.p.和3.2×紧凑锚点；顶部只留两个面板短名。 |
| 单栏Pareto | 独立排成83.34 mm宽，保留所有方法身份、前沿与方向；数据结论写入TeX图注。 |
| 单栏消融 | 同一完整模型竖参考、三个正向收益、精确文字净空；无新闻式标题。 |
| 带参考定性 | 完整参考提供场景，宽ROI列比较细节，窄残差列比较误差；全图只有一条共享色条。 |
| 无参考定性 | 两案例并排，完整图与匹配ROI对应，Ours列连续强调；正文解释可见结构。 |
| 单栏定性 | 一个案例、两个方法重排；维持局部证据面积与箭头可见性。 |

定性有参考版把版面集中在相同局部：左侧只保留完整参考图作为场景定位，其余图像列展示方法ROI。原始各方法全图仍保留在输入中；无参考和单栏版展示各方法全图与ROI。残差和MAE用同一公共尺度，图上/TeX中MAE均采用四位小数。

## 如何迭代

先在设计卡确定比较对象、图宽和主要收益，再编辑构图或TeX文字。改变数据时重算数值并核对科学含义；改变版式时重建受影响图件并放入真实论文页查看。图注/正文只在TeX中修订，不回填JSON。审读依次看图、读图注、检查完整论文页；同时保留源数据复算、共享ROI、灰度与实际尺寸检查。

`PAPER_CASES.json`列出六例的PGF、PDF、TeX文本和数值宏路径。`paper_checks.json`记录本组实现者核查；独立审读由整包验收另行执行。原v1.1源码与输出继续提供教学／slides路线，位于各模块原入口；旧报告仍对应其原始文件身份。
