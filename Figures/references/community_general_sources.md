# 通用绘图社区补查：受众、媒介与可重建图件

核查日期：2026-12-08。主代理直接读取原文、作者在Matplotlib社区的发帖和对应官方作者仓库，并下载与实际显示原文Figure 3、4的高清PNG。原图保存在包外research/community_root，文件指纹见[community_general_visual_evidence.json](community_general_visual_evidence.json)。

## C-ROOT-01｜Rougier、Droettboom、Bourne的作者—社区—源码链

- 原始论文：[Ten Simple Rules for Better Figures](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)，2014，DOI 10.1371/journal.pcbi.1003833。
- 作者原帖：[Matplotlib-devel](https://discourse.matplotlib.org/t/ten-simple-rules-for-better-figures/18786)，2014-09-11。
- 作者配套源码：[rougier/ten-rules](https://github.com/rougier/ten-rules)。本次读取文件列表/README与图件，未运行其全套旧环境脚本。

**来源身份：** 这是同一作者工作的论文、社区传播和可复现代码链，不算三项相互独立的实验验证。原文围绕受众、主要信息、媒介、图注、默认样式和可重建性组织建议。

**实际图面观察：** Figure 3将密集论文轨迹图与面向报告的简化图并排；后者改了信息密度、文字和线条，并用局部区域突出读图目标。Figure 4用同一组三角函数比较软件默认输出与带语义刻度、曲线身份和关键点注释的输出。本次实际显示原始大图，不只读caption。

**本包采用：** 在开始绘图时明确受众/任务/最终载体；按目标尺寸重排内容与文字；默认主题经实际图验收；保留数据和构建源。这些是本包结合用户质量要求制定的执行动作。

**适用性判断：** 作者报告版使用减少示例轨迹的表达选择，不能变成论文图可以删除不利观测的通用许可。用户当前要求将科学准确、读者理解和视觉精修同时列为必过项，不能引用某来源将美观视为可选的措辞降低门槛。采用来源中的可迁移原则，不照搬其所有历史参数、字体或颜色。

**验收证据：** 记录每个最终placement的版面尺寸、文本/线条角色、数据或结构不变量、图注入口；独立审查者查看各尺寸的真正导出和论文整页，复述同一核心论点；源码与最后被审文件一一对应。

## 未取得正文的补检

Ten simple rules for typographically appealing scientific texts的PMC入口本次返回浏览器检查页。检索结果可用于定位原文，当前未将其作为已经全文读取或已目视的来源，也未据其新增独立技术结论。
