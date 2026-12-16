# 视觉优势、组合母版与跨环境补充来源

调研日期：2026-12-08。本文件补充原包的跨学科论文、社区与开源工具研究，重点解决本文优势的可见性、定量收益锚点、同步局部图像以及可运行组合模板。下列论文图页均下载了指明版本的原PDF、渲染后实际查看；网页截图仅返回占位符的请求未计作查看。

## 1. 原论文图页：直接观察与转化

| 一手来源与版本 | 实际查看 | 可迁移的设计动作 | 对本包的落地 |
|---|---|---|---|
| Zamir et al., **Restormer**, CVPR 2022，CVF正式PDF | PDF第1页Fig.1；第3页Fig.2；第6页Figs.4–5 | Fig.1以统一突出色/形标记本文方法；方法图用整体流程和核心模块展开；图像比较使用同位置局部裁剪并在图注直接说明结果 | 贡献焦点、核心架构展开、同步ROI；每种读图任务使用相应的优势编码 |
| Cai et al., **EfficientViT**, ICCV 2023，CVF正式PDF | 第1页与第2页Fig.1 | 数据集×设备分面保持方法身份一致，本文系列始终突出，图注连接结果与设置 | 同一方法跨图/跨分面保持视觉身份；单位、硬件、协议与比较相邻 |
| Cai et al., **EfficientViT**, arXiv v3，2023-04-06，MIT托管PDF | 第2页Fig.1 | 直接标注速度与mIoU收益，读者无需自行从两点估算差距 | 自动从源数据生成收益标题、差值、比值和方向箭头 |

正式 ICCV 版本与 arXiv v3 的 Fig.1 布局不同。带直接倍数/差值标注的是这里列明的 v3；不能把它归给正式版本。Restormer 的这些定性图用同步局部细节完成比较；误差热图应由当前研究问题、参考真值和诊断量决定，不能把三件套机械套到每张图。

本包抽取的是表达机制：第一视觉焦点、对应对象、收益锚点和文本配合。现有论文中的密集小字、版面拥挤、个别渲染缺字不作为照搬标准。实际图页研究与论文全文精读分开记录。本次仅将这些补充图页加入来源链，不重复统计作者仓库、项目页和论文镜像为多篇独立论文。

原始链接：

- [Restormer，CVF PDF](https://openaccess.thecvf.com/content/CVPR2022/papers/Zamir_Restormer_Efficient_Transformer_for_High-Resolution_Image_Restoration_CVPR_2022_paper.pdf)
- [EfficientViT，ICCV正式PDF](https://openaccess.thecvf.com/content/ICCV2023/papers/Cai_EfficientViT_Lightweight_Multi-Scale_Attention_for_High-Resolution_Dense_Prediction_ICCV_2023_paper.pdf)
- [EfficientViT，MIT项目页](https://hanlab.mit.edu/projects/efficientvit)
- [EfficientViT，arXiv v3 MIT镜像PDF](https://cap.csail.mit.edu/sites/default/files/research-pdfs/2205.14756.pdf)
- [EfficientViT，作者仓库](https://github.com/mit-han-lab/efficientvit)（项目/版本入口查阅；本包没有声称复现其模型）

源PDF身份、页数和实际查看页绑定在 `visual_focus_source_identity.json`。包中保存来源与原创制作规则，不转载整篇论文PDF。

## 2. 工程规则的一手依据

| 资料 | 读取内容 | 采用的规则 |
|---|---|---|
| [Python pathlib](https://docs.python.org/3/library/pathlib.html) | 纯路径、具体路径及平台路径语义 | 包内清单使用规范相对路径，运行时按当前平台解析；显式检查Windows驱动器与UNC形式 |
| [Git gitattributes](https://git-scm.com/docs/gitattributes) | text属性与add/checkout换行转换 | 冻结数据、代码和语言指导使用`-text`保留既有字节 |
| [Python subprocess](https://docs.python.org/3/library/subprocess.html) | 参数序列、shell与文本编码 | 子进程参数数组、默认不经shell、显式UTF-8、保留退出码和stderr |
| [Matplotlib字体](https://matplotlib.org/stable/users/explain/text/fonts.html) | 随包字体、字体嵌入、SVG文字/轮廓 | 编辑版与稳定展示版各有用途，最终PDF与渲染一致性独立验收 |
| [Matplotlib savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html) | 输出格式、dpi、元数据和bbox | 物理尺寸与dpi明确，避免意外紧边裁剪改变目标版面 |
| [GitHub矩阵](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations) | OS和解释器组合 | 三系统×两个Python版本分别保存真实结果 |
| [checkout](https://github.com/actions/checkout)、[setup-python](https://github.com/actions/setup-python)、[upload-artifact](https://github.com/actions/upload-artifact) | 官方README当前v7调用 | 复制后可运行的矩阵配置、独立任务产物名、只读权限 |

实现方式见[跨平台运行](../handbook/15_portable_execution.md)和[开源绘图工具](open_source_tools.md)。

## 3. 对用户意见的吸收结果

本文优势要显眼，已直接写成制作任务与P1验收：清楚的Ours身份、核心改变、自动计算的收益、图注结论、正文对应。同步ROI是图像比较的默认可复用机制；误差图根据任务选择有科学含义的诊断量。无真值场景用可核对的细节比较，任务并不需要的热图不占用版面。标准架构与手绘共享精确关系层，手绘资产可以替换而不破坏端口、公式和术语。

这些动作共同服务同一个目标：让已有证据充分、准确、有力度地表达论文价值，并让接手者能重建和核验每个正式文件。
