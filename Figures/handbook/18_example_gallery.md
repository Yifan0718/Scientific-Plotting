# 18｜真实论文案例、源码与论文页导航

本流程以真实论文中的完整图作为制作与验证对象。原论文、精确版本、整图编号、图像或数值来源、可编辑源、图注、正文和实际TeX论文页连成一条链。入口是[103个完整图案例索引](../examples/real_paper_reproductions/CASE_INDEX.md)及[机器可读注册表](../examples/real_paper_reproductions/CASE_REGISTRY.json)：25个方法图、40个定量图、38个定性图。登记数量与冻结后终验通过数量分别记录；最终100图由第09章的严格门槛判定。

## 1. 按需要解决的问题选案例

| 需要制作的图 | 真实来源与入口 | 可以学习的制作关系 | 逐图核验的重点 |
|---|---|---|---|
| 密集编码—解码架构 | [Transformer M01](../examples/real_paper_reproductions/methods/M01_transformer/figure.pdf)、[U-Net M10](../examples/real_paper_reproductions/methods/M10_unet/figure.pdf) | 主干、残差、跨层连接、层级展开与独立线路通道 | 端点、重复层含义、维度与科学符号；完整保留实际路径 |
| 双路径自监督学习 | [I-JEPA M04](../examples/real_paper_reproductions/methods/M04_ijepa/figure.pdf)、[BYOL M05](../examples/real_paper_reproductions/methods/M05_byol/figure.pdf)、[DINO M08](../examples/real_paper_reproductions/methods/M08_dino/figure.pdf) | 对齐阶段突出predictor、target、teacher/student及梯度关系的真实差别 | 预测对象是表示还是像素、EMA与stop-gradient身份、loss接入位置 |
| token/patch对象变化 | [MAE M03](../examples/real_paper_reproductions/methods/M03_mae/figure.pdf)、[CLIP M09](../examples/real_paper_reproductions/methods/M09_clip/figure.pdf) | 可见patch、mask与恢复位置；图文配对、表征和分类候选 | token身份、完整原图各面板、共享编码器与训练/推理区分 |
| 对象驱动的简笔机制 | [PagedAttention M15](../examples/real_paper_reproductions/methods/M15_pagedattention/figure.pdf)、[GraphSAGE M17](../examples/real_paper_reproductions/methods/M17_graphsage/figure.pdf) | 页对象中的容量/追加/分配，图对象上的采样/聚合/预测 | 相同对象连续保持身份，变化发生在可见对象上，箭头有准确端口 |
| 真实语义手绘/漫画 | [视觉沟通实验 M26](../examples/real_paper_reproductions/methods/M26_visual_communication/figure.pdf) | 物件承担操作；角色的动作、视线、思考和状态建立机制 | 主体确有科学作用，整图风格统一，实验图像与精确层保持真实 |
| 多模态空间及动作架构 | [PerAct M22](../examples/real_paper_reproductions/methods/M22_peract/figure.pdf)、[Octo M23](../examples/real_paper_reproductions/methods/M23_octo/figure.pdf) | 空间输入、表征、注意力与动作输出的分组和层级 | 体素/图像/语言身份；读出token、动作头与输出绑定 |
| 效率—质量焦点 | [ReWOO Q07](../examples/real_paper_reproductions/quantitative/Q07/figure.pdf)、[EfficientNet Q30](../examples/real_paper_reproductions/quantitative/Q30/figure.pdf)、[MobileNetV3 Q35](../examples/real_paper_reproductions/quantitative/Q35/figure.pdf) | 直接标注本文位置与有依据的收益，保留完整比较对象 | 成本口径、坐标方向、数字化精度、收益计算、灰度身份 |
| 热图、消融与多曲线 | [SimCLR Q02–Q05](../examples/real_paper_reproductions/quantitative/Q02/figure.pdf)、[FlashAttention Q20–Q22](../examples/real_paper_reproductions/quantitative/Q20/figure.pdf) | 同尺度、共享图例、必要的数值标注与贡献焦点 | 颜色范围、全部系列、独立单位、误差定义和标签净空 |
| 真实图像与局部细节 | [3DGS V17](../examples/real_paper_reproductions/qualitative/cases/V17/figure.pdf)、[Mip-NeRF360 V18](../examples/real_paper_reproductions/qualitative/cases/V18/figure.pdf)、[InstantNGP V22](../examples/real_paper_reproductions/qualitative/cases/V22/figure.pdf) | 完整方法阵列、真实源像素、ROI与细节的紧凑排列 | 方法顺序、同场景与同ROI坐标、裁切比例、显示处理、原始分辨率 |
| 视频、跟踪与三维 | [XMem V25](../examples/real_paper_reproductions/qualitative/cases/V25/figure.pdf)、[CoTracker V34](../examples/real_paper_reproductions/qualitative/cases/V34/figure.pdf)、[TAPIR V35](../examples/real_paper_reproductions/qualitative/cases/V35/figure.pdf)、[DROID-SLAM V38](../examples/real_paper_reproductions/qualitative/cases/V38/figure.pdf) | 时间与身份贯穿帧列，轨迹/投影/几何与图像协同 | 帧号、同物体身份、可见性与遮挡、共同坐标系、实际视角 |
| 草图、线描与矢量输出 | [Suggestive Contours V01](../examples/real_paper_reproductions/qualitative/cases/V01/figure.pdf)、[CLIPasso V07](../examples/real_paper_reproductions/qualitative/cases/V07/figure.pdf)、[CLIPascene V08](../examples/real_paper_reproductions/qualitative/cases/V08/figure.pdf)、[NeuralSVG V11–V13](../examples/real_paper_reproductions/qualitative/cases/V11/figure.pdf) | 真实形状轮廓、层次与抽象程度在一致画布中比较 | 科学输出不被重新描美；线宽/边缘原样保持，按实际可见语法判定风格 |

逐图来源与完整列表以注册表为准。图号不同于案例ID：例如M04复现原论文Fig.3；方法类的“Fig.1型”描述论文职责，不改变原论文图号。

## 2. 语义手绘与对象动作版



M26对应视觉沟通论文的完整Fig.1。画者持笔作用于共享草图，观看者解读，思考泡表达画者对观看者的建模；近/远语境中的参与者草图及32对象识别板来自原论文真实实验像素。角色路径由`tools/method_scene_communication.py`生成，动作与身份记录在`object_actions.json`。此例把人物动作、对象关系和原始研究证据放在同一幅图中。

MAE、CLIP另有对象动作版，分别位于`style_variants/M03_object_action/`和`style_variants/M09_object_action/`。两版仍属于对象插画架构；图像容器或编码装置的外观不会自动获得“完整语义漫画”分类。它们分别与M03/M09共享科学案例，不额外计数。

风格分类需要指出实际图面中的动作与语义，见[分类依据](../HANDBOOK.html#method-styles)。作者分类用于开发分流，最终覆盖由冻结后的独立审读确认。

## 3. 数据图与图像阵列的源文件

定量案例保存`data.json`/`data.csv`、提取或转录记录、`sources.json`、`build.py`及独立`caption.tex`/`body.tex`。有作者精确数据时用其数据；从原PDF矢量恢复坐标时保存标定、路径和来源精度。来源说明留在制作档案，正式图文直接表达有证据的结果。

定性案例保存源图版本、整图裁剪、每块图像的原始像素身份和提取配方。完整多方法网格与局部放大从同一源资产和显式坐标构建；真实输出的内容保持不变。ROI、箭头、色条与残差图分别核对科学作用。有参考与无参考图像走不同流程，不能从没有参考图的论文构造误差热图。

V03组合完整保留原论文F3–F8，保守登记一个案例；这些原图不再进入另一条计数。多行、多方法、多帧和多个ROI也不拆成多张复现。

## 4. 五种字体模式与TeX协作

所有真实案例入口保留`paper-serif`、`coordinated-sans`、`computer-modern`、`latin-modern`、`manuscript`五种配置。前四种为可复现预设，第五种接入当前稿件自己的字体前导；普通标签、数学和代码角色分别设置。选择依据与字体实测见[第23章](23_font_decisions_from_literature.md)。

`figure.tex`或PGF控制图面，`caption.tex`写面板解码与具体结论，`body.tex`承接机制和证据。图号、浮动体、长公式、推导、参数说明和交叉引用由论文TeX管理。修改字体后实际编译各正式尺寸，检查字体嵌入、字形、基线、下标、对象净空、图例、公式层及整页；同一内容换字体不增加科学案例数。

## 5. 干净构建入口

从包根目录运行，先安装`requirements.txt`及[跨平台说明](15_portable_execution.md)要求的TeX依赖。路径支持空格与中文；命令按参数传递，不依赖shell拼接或临时缓存。

```text
python tools/run_real_reproductions.py --list
python tools/run_real_reproductions.py --cases M01 M26 Q07 V17 --output ../build_example --font-profile paper-serif
python tools/run_real_reproductions.py --output ../build_all --font-profile paper-serif
python tools/build_method_variant.py --case M03 --output ../build_mae_objects --font-profile paper-serif
```

输出目录必须为新目录。`RUN_REPORT.json`记录实际执行、平台、输入和产物哈希；构建成功不生成质量通过结论。正式基准在工作流冻结后运行同一入口，并传入`--workflow-freeze`，再锁定产物并完成三轮独立终验及原生Linux核验。Windows 的环境与依赖见[第 15 章](15_portable_execution.md)。

## 6. 历史接口示范的定位

`examples/fig1_paper_suite/`、`examples/semantic_comics/`与早期统计示例保留作为工程历史、接口演示和回归材料。其中构造数据、虚拟流程、风格变体不占150篇文献或100个真实复现名额。早期33节点实验闭环的有机框线与插画组合不能证明语义漫画已经成立。未来科学制作优先从本章的真实完整案例、原论文分析和精确源文件开始。
