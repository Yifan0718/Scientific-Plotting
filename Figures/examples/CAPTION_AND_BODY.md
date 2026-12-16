# 图例—图注—正文的完整协同示范

本例配合 quantitative_examples，用四组独立合成数据演示计数、配对、跨运行离散程度与共同色标的图文协同。下列图注和正文与随包数据、面板及统计定义逐项对应。四张单栏图各自的图注见 SMALL_PANEL_CAPTIONS.md。

## 英文图注

**Figure 1. Statistical structure in four synthetic plotting examples.**
(a) Counts in four mutually exclusive categories partition 134 items.
(b) Responses under conditions A and B for 12 paired units. Each grey line connects the same unit; horizontal offsets separate overlapping markers while preserving the measured responses. The mean paired difference, B minus A, is +0.25 arbitrary units (a.u.).
(c) Mean response across six independent runs per condition at each of 21 steps. Shading shows the mean ± 1 sample standard deviation across runs (ddof = 1). Colour and line style jointly identify the conditions.
(d) Differences between each condition and its matched baseline across four readouts and five settings. Every cell uses the same colour scale, centred at zero and spanning -0.6 to +0.6 a.u.; printed values provide the signed differences.
Pairing exposes unit-level changes; the trajectories and shared colour scale make temporal and signed differences directly comparable.

## 中文对应写法

**图1｜四类合成绘图示例中的统计结构。**
(a) 四个互斥类别的计数，合计134个条目。
(b) 12个配对单位在A、B两条件下的响应，每条灰线连接同一单位。横向错位分开重叠点并保留原测量值；配对差值B−A的均值为+0.25任意单位（a.u.）。
(c) 两条件各6次独立运行，在21个时间步上的逐步均值。阴影表示跨运行均值±1个样本标准差（ddof=1）；颜色与线型共同标识条件。
(d) 四个读出、五个设置下，条件值相对对应基线的差值。所有单元格共用以零为中心、范围为−0.6至+0.6 a.u.的色标，格内数值标明带符号的差值。
配对连线呈现单位层面的变化；轨迹和共同色标使时间变化与带符号差值可直接比较。

## 正文怎样使用这张图

图前读图目的：

> Figure 1 shows how visual encoding preserves the statistical structure of four comparisons.

图后推进解释：

> In the paired example, the mean response increases by 0.25 a.u. across 12 units, while four units show decreases (Fig. 1b). Connecting matched observations makes this variation visible. The time-course panel shows the mean trajectories and between-run dispersion at each step (Fig. 1c).

图注定义配对、n、SD、单位和色标；正文选取配对变化与跨运行离散程度，说明两种视觉表达各自保留的信息。四个单位下降与配对均差由 paired.csv 逐项计算得到。

## 图例与文字的逐项关系

| 可见对象 | 图内/图例 | 图注提供 | 正文对应的读图任务 |
|---|---|---|---|
| b面板左右散点与灰线 | A/B类别和response轴 | 同一ID配对；n=12；横向避碰保留y | 比较均值变化与单位间异质性 |
| c面板蓝实线/橙虚线 | A/B两条图例样线 | 每组6次运行；逐点均值±样本SD，ddof=1 | 同时阅读均值轨迹与跨运行离散程度 |
| d面板红蓝格和数值 | 色条Δ response及单位 | condition−matched baseline；共同范围和零中心 | 在共同尺度上比较各条件与其对应基线的差值 |

## 版面绑定

outputs/manuscript_page_demo.pdf从本文件读取英文图注及两个正文引用段，并嵌入当前quantitative_examples.pdf的矢量图。版面尺寸、重建方式、单栏使用规则与实际检查记录见README.md及EXAMPLE_VALIDATION.md。
