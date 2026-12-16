# 真实论文整图复现工作台

[案例索引](CASE_INDEX.md)连接103个已登记的完整原图制作案例：25方法、40定量、38定性。`CASE_REGISTRY.json`锁定原论文PDF身份、原图编号、源码与TeX路径。注册表负责去重和导航；最终质量与计数由同一冻结版本之后的独立验收证据决定。

[正式选集](FINAL_SELECTION.json)包含 25 张方法图、40 张定量图和 36 组定性图。V05、V14 作为两个附加案例单列。可从 [案例图集](../../CASE_GALLERY.html) 查看每幅图及其论文页。

## 从 Figures 目录构建

```text
python tools/run_real_reproductions.py --final-selection --list
python tools/run_real_reproductions.py --cases M01 Q07 V17 --output ../build_selected --font-profile paper-serif
python tools/run_real_reproductions.py --final-selection --output ../build_selected_101 --font-profile paper-serif
```

以上全量命令使用`--final-selection`精确选择本次101例；去掉该参数可查看或构建全部103个登记案例（含2个历史候选）。`--output`必须为新目录；入口只复制明确输入，不复制既有图件。可选字体为`paper-serif`、`coordinated-sans`、`computer-modern`、`latin-modern`、`manuscript`。使用主稿字体时加`--font-profile manuscript --paper-fonts PATH_TO_YOUR_PREAMBLE.tex`；使用指定TeX程序时加`--engine PATH_TO_TEX`。依赖、原生系统要求与实际TeX协作见手册第15、16、23章。

正式终验额外传入`--workflow-freeze PATH_TO_FROZEN_RECORD.json`。构建前后均检查该冻结输入；规范、源码、资产、数据或字体变更都会使旧冻结失效。构建器只报告实际执行，视觉与科学结论来自独立实图审读。

## 源码入口

| 类别 | 主要路径 | 科学输入与论文文字 |
|---|---|---|
| 方法图 | `methods/`、`tools/root_method_cases.py`及各case `build.py` | 科学简报、来源、精确节点/端口与资产、独立caption/body |
| 原生语义场景 | `tools/method_scene_semantic.py`、`tools/method_scene_communication.py` | 实际对象与动作/状态映射、透明资产或矢量路径、原生TeX文字 |
| 对象动作风格变体 | 整包`tools/build_method_variant.py` | M03、M09沿用各自完整原图；变体计数为0 |
| 定量图 | `quantitative/render.py`、`render_extra.py`、`rebuild.py` | 每case数据、来源与提取记录、独立caption/body |
| 定性阵列 | `qualitative/rebuild.py`及明确案例定义 | 真实源像素、图像提取/ROI配方、身份与帧信息、独立caption/body |

复现一张完整原图计一次。原图面板、重复ROI、字体、尺寸和风格版本均不增加案例数；V03合组完整F3–F8保守计一次，并占用所有这些原图的去重身份。

## 修改与交接

先读该论文完整分析及该case科学简报，再改源文件。数据值由来源驱动，真实实验图像保持原始内容；在代码中调整几何、排版、色彩与标签，在独立TeX文件中修改图注和正文。构建后查看完整图、高清细节、正式尺寸、灰度和实际论文页，并与原图同宽比较。

手册第18章按绘图问题提供选型入口；第09章规定开发审读、工作流冻结、干净重建、三轮独立终验、原生系统验证和最终计数。
