# 改一张图，还是改整套流程？

[返回交接首页](../START_HERE.html) · [变更单](CHANGE_REQUEST_TEMPLATE.md)

为新稿作图时，先准备论文材料、目标版式和一个相近的案例。维护通用流程前，**先保留一份原包。** 复制整个解压目录，保持 `Figures/` 和 `handoff/` 并列。下文第 2 节的命令在工作副本的 `Figures/` 目录执行，示例用 Linux；`../` 指工作副本根目录。每次构建都换一个不存在的输出目录。

| 要做什么 | 从哪里开始 | 做到哪一步 |
|---|---|---|
| 给新论文画图 | [交接指令](../Figures/HANDOFF_PROMPT.md) → [设计卡](../Figures/templates/DESIGN_CARD.md) → [选图](../Figures/FIGURE_FINDER.html) | 用论文自己的数据、术语和栏宽制作，验收这篇论文的实际图件与每种正式版式 |
| 调整已有案例，验证某个改法 | 下表找到生产输入，按编号小批重建 | 看本轮输出、原图、整页和修改前后的区别。旧版结论只适用于旧图 |
| 要把新规则发布为下一版通用流程 | [变更单](CHANGE_REQUEST_TEMPLATE.md) → [手册第 9 章](../Figures/handbook/09_quality_acceptance.md) | 先试改，再冻结新输入、全量构建，独立审读同一批成品 |

## 1　先找到真正生成图的文件

下表路径都从 [真实案例目录](../Figures/examples/real_paper_reproductions/README.md) 起算。先看案例自己的 `scientific_brief.md`、`original_reference.png` 和 `paper.pdf`。选案例看它是否在解释同一种关系，不照搬原论文的图注和结论。

| 要修改的内容 | 实际源文件 | 改完先看什么 |
|---|---|---|
| M26 · 视觉交流 | [method_scene_communication.py](../Figures/examples/real_paper_reproductions/tools/method_scene_communication.py) | 目标对象在两个条件下保持同一身份，实验笔迹与原始图片保持原样 |
| M06 · MoCo；M20 · SAM 2 | [root_extra_methods.py](../Figures/examples/real_paper_reproductions/tools/root_extra_methods.py) 的 `moco()`；[method_scenes_b.py](../Figures/examples/real_paper_reproductions/tools/method_scenes_b.py) 的 `M20()` | M06 入队、出队作用于字典；M20 当前帧与记忆回路的箭头、端口逐一对应 |
| Q21 · 运行时间与显存 | [data.json](../Figures/examples/real_paper_reproductions/quantitative/Q21/data.json) 驱动作图；[render.py](../Figures/examples/real_paper_reproductions/quantitative/render.py) 控制排版 | 对照 `sources.json` 和 `extraction.json`，同步核对 CSV。4K 时 PyTorch 的显存占用约为 FlashAttention 的 20 倍；64K 时 Linformer 的显存占用约为 FlashAttention 的 2 倍。两者都不是加速比 |
| V24 · 超分辨率局部证据 | [case_definitions.json](../Figures/examples/real_paper_reproductions/qualitative/case_definitions.json) 的 V24、[素材对应](../Figures/examples/real_paper_reproductions/qualitative/cases/V24/asset_trace.json) 与 [裁切记录](../Figures/examples/real_paper_reproductions/qualitative/cases/V24/extraction_recipe.json) | 两个样本各有三种方法，原像素里的红框已指向对应细节，不再叠一层 |

**图注与正文有两条路径。** 方法图和定量图直接改案例中的 `caption.tex`、`body.tex`；定性图改 [case_text.json](../Figures/examples/real_paper_reproductions/qualitative/case_text.json) 的相应编号，再由 `finalize.py` 写出 TeX。要保留自动重建能力，别只修生成的 `figure.tex`、`figure.pgf` 或导出 PDF。只复制单个案例目录也会漏掉共享脚本。

## 2　先做一次小范围构建

先在**未改动的副本**运行前两条。建议 Python 3.12、完整 TeX Live（含 pdfLaTeX、TikZ、PGFPlots、standalone 和相应字体）及 Poppler 工具。在独立 Python 环境安装[核验依赖](../Figures/requirements-verification.txt)，其中 `colorspacious` 用于第 3 节的色觉检查。已配置好时跳过安装。

```bash
python -B workbench/verify_files.py

python -m pip install -r requirements-verification.txt
python -B workbench/rebuild.py ../../trial_01 M06 Q21 V24
```

- 查看输出的图、图注和整页，确认目标字体、版式与数据来源。
- 改完再用 `../../trial_02` 等新目录重建受影响编号。先读输出目录里的 `RUN_REPORT.json` 和 `NATIVE_OUTPUT_AUDIT.json`。`BUILT_NOT_QUALITY_APPROVED` 表示已构建；`NATIVE_OUTPUTS_VERIFIED` 且 `errors` 为空表示技术核对通过。失败时先看 `logs/` 与第一个报错案例。
- 打开**新输出**里的 `workspace/examples/real_paper_reproductions/`，对比 `figure.pdf` 和 `paper.pdf`。逐项看原图同宽对照、正式栏宽、高清局部、灰度与色觉、图例和正文；旧网页仍显示原版。后续交付保存新输入、图件、图注正文、运行报告和独立审读记录。
- 使用主稿字体时，在上面的重建命令末尾加 `--font manuscript --paper-fonts ../my_fonts.tex`，提供仅含字体配置的文件。换字体后重新测量文字、检查裁切、端口、数学与整页。Debian 系 Linux 的 TeX 格式或字体映射缺失时，可按 [BUILD](../Figures/BUILD.html) 用 `--local-tex`；不要同时加 `--tex-env`。

省略案例编号时，运行器会重建全部正式案例。日常制作请给出需要的编号。

## 3　维护公开工具

修改通用制作规则时，从[章节目录](HANDBOOK_SOURCES.html)找到规则源文件。同步检查与之相连的提示词、模板和案例。按[工具说明](../Figures/tools/README.md)在工作副本中测试输入、生成与输出。针对单篇稿件时，直接使用该稿件的图源和实际版式。

个人笔记、开发中间文件、审读与运行报告保存在项目工作目录，发布时交付使用者所需的源文件、图件、依赖、来源和说明。
