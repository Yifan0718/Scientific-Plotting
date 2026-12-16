# 独立单栏面板：图注与读图任务

本文件是四张90 mm单栏图的权威图注源。单独使用某张图时，配套使用其对应图注；图中的a–d与整图面板身份一致。各图均采用合成教学数据，数据定义在各自图注中完整说明。

## category_counts

绑定：`outputs/single_column_category_counts.pdf/.svg/.png`。目标尺寸：90×72 mm。读图任务：在互斥类别间比较样本构成。

### English caption

**Category counts in a synthetic sample.** Counts in four mutually exclusive categories partition 134 items: A = 24, B = 37, C = 31, and D = 42. Bars start at zero, and labels give the item count in each category. Category D contains the most items (42).

### 中文图注

**合成样本的类别计数。** 四个互斥类别共包含134个条目：A=24、B=37、C=31、D=42。柱形从零起始，柱顶标注各类别的条目数。D类最多，共42个条目。

## paired_observations

绑定：`outputs/single_column_paired_observations.pdf/.svg/.png`。目标尺寸：90×72 mm。读图任务：同时理解平均配对变化与不同单位的变化方向。

### English caption

**Paired responses in a synthetic example.** The plot shows responses under conditions A and B for 12 paired units. Each grey line connects the same unit; horizontal offsets separate overlapping points while preserving their response values. The mean paired difference, B minus A, is +0.25 arbitrary units (a.u.), with decreases in four units.

### 中文图注

**合成示例中的配对响应。** 图中比较12个配对单位在A、B两条件下的响应。每条灰线连接同一单位；横向错位分开重叠点并保留响应值。配对差值B−A的均值为+0.25任意单位（a.u.），其中4个单位的响应下降。

## timecourse

绑定：`outputs/single_column_timecourse.pdf/.svg/.png`。目标尺寸：90×72 mm。读图任务：比较均值轨迹，并观察每个时间步的跨运行离散程度。

### English caption

**Mean trajectories and dispersion in synthetic data.** Each condition comprises six independent runs observed at 21 steps from 0 to 100. Lines show the mean response, and shading shows the mean ± 1 sample standard deviation across runs at each step (ddof = 1). Colour and line style jointly identify conditions A and B. Responses are measured in arbitrary units (a.u.). At step 100, the mean is 0.97 for B and 0.79 for A.

### 中文图注

**合成数据中的均值轨迹与运行间离散程度。** 每个条件包含6次独立运行，各自在0至100之间的21个时间步接受观察。曲线表示响应均值，阴影表示每步跨运行均值±1个样本标准差（ddof=1）。颜色与线型共同标识A、B条件，响应单位为任意单位（a.u.）。第100步B的均值为0.97，A为0.79。

## common_scale_heatmap

绑定：`outputs/single_column_common_scale_heatmap.pdf/.svg/.png`。目标尺寸：90×72 mm。读图任务：在同一零中心尺度上比较不同设置和读出的带符号差值。

### English caption

**Differences from matched baselines in synthetic data.** Each cell gives the condition value minus its matched baseline for one of four readouts and five settings. All cells share a colour scale centred at zero and spanning -0.6 to +0.6 arbitrary units (a.u.). Printed values give the signed difference in each cell. Differences range from -0.47 (R3, S5) to +0.51 (R2, S5).

### 中文图注

**合成数据相对匹配基线的差值。** 每个单元格表示一个读出和设置下的条件值减去对应基线，覆盖4个读出与5个设置。所有单元格共用以零为中心、范围为−0.6至+0.6任意单位（a.u.）的色标，格内数值给出带符号差值。实际差值从−0.47（R3、S5）到+0.51（R2、S5）。
