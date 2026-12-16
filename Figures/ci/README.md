# 原生论文图与 TeX 稿件 CI

本目录提供按需启用的自动化工作流。

`paper_native.yml` 是v1.5真实论文整图的 GitHub Actions 配置：从干净输入重建完整案例集，审计实际PDF/PNG，并构建同一真实BYOL图的五种字体版本。以图表流程目录为仓库根目录，保留 Figures 和 handoff 并列，按需将该文件复制为 `.github/workflows/paper_native.yml`。它提供 `workflow_dispatch` 及相关源文件的 `push`／`pull_request` 触发器。配置文件自身不代表远程任务已经运行。

正式验收运行时，向 `workflow_dispatch` 的 `workflow_freeze` 字段传入已冻结记录相对于 Figures 目录的路径，例如 `qa/V1_5/freeze/FREEZE_epoch01.json`。该记录必须与仓库内规范、源码、数据、资产、字体和案例清单一致。构建器在前后两次核对冻结输入；不传该字段的开发构建保留真实产物，但不获得最终100图计数。

## 执行矩阵

| runner | 执行环境 | 安装方式 | Python |
|---|---|---|---|
| `ubuntu-24.04` | 原生 Linux x64 VM | apt：TeX Live 所需集合、字体、Inkscape | 3.11、3.12 |
| `windows-2025` | 原生 Windows x64 VM | Chocolatey：用户级 MiKTeX、Inkscape | 3.11、3.12 |
| `macos-15` | 原生 macOS arm64 VM | Homebrew：MacTeX no-GUI、Inkscape | 3.11、3.12 |

每种系统两个 Python 版本，共六项。编译与渲染发生在各项的原生宿主，未使用 `container:`、Docker 或 Linux TeX action。当前 `macos-15` 为 Apple Silicon；Intel 覆盖可另加 `macos-15-intel`。固定 OS 标签避免 `*-latest` 迁移时自动换代，具体镜像版本仍写入每轮报告。[官方 runner 表](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)

工作流将 `actions/checkout`、`actions/setup-python`、`actions/upload-artifact` 固定到完整提交SHA；YAML注释分别标注v7.0.1、v7.1.0、v7.0.2。版本核对记录见 `references/frameworks/github_action_versions_20261209.json`。权限为 `contents: read`，checkout 不保留凭据。[checkout](https://github.com/actions/checkout/releases)；[setup-python](https://github.com/actions/setup-python/releases)；[upload-artifact](https://github.com/actions/upload-artifact/releases)

## 每项实际做什么

1. 首次 checkout 前设置 `git core.autocrlf=false`，与根目录 `.gitattributes` 一起保持源文件字节；安装根目录 `requirements.txt` 的固定 Python 包，记录实际平台、架构、Python、提交与任务 URL。
2. 安装本机 TeX 和 Inkscape。Windows 先准备缺包与字体，macOS 显式设置标准 TeX 路径。
3. 从无关cwd调用 `tools/run_real_reproductions.py`，在临时目录的中文空格新路径重新生成全部真实整图案例，编译每例的独立图与TeX稿件。当前注册表有103例：25方法、40定量、38定性；构建范围由实际输入清单决定。CI核对总数至少100、方法至少21、其他至少51。
4. 调用 `tools/audit_native_outputs.py`，打开并完整解码每例PDF/PNG，核对构建报告、字节身份、嵌入字体、稿件编译及源输入不变性。科学内容与视觉质量由独立审读判断。
5. 用本机Inkscape从 `svg_bridge/semantic_asset.svg` 新导出PDF+TeX，再用本机pdfLaTeX编译新导出；同时运行 `verify_portability.py`，在中文空格路径及无关cwd检查重复PDF与图注独立性。
6. 调用 `tools/build_real_font_proof.py`，把同一真实BYOL整图构建为paper-serif、coordinated-sans、computer-modern、latin-modern及manuscript五种字体，生成各自原生图与论文页。字体变体不增加真实复现计数。
7. 成功或失败均上传实际报告、日志和已生成产物，保留14天。

`real figures 中文/RUN_REPORT.json` 与 `NATIVE_OUTPUT_AUDIT.json` 均对应本轮新建项目；预先交付的PDF不作为本机编译成功的证据。冻结运行的报告同时记录epoch、冻结记录SHA及构建前后核验结果。

## 安装约束与具体处理

### Windows：用户级范围与非交互准备

`miktex.install` 的 `/Set:basic /ThisUser` 使用用户级安装，后续 `miktex`／`initexmf` 不带 `--admin`。配置检查 `%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe`，再把其目录和 `%ProgramFiles%\Inkscape\bin` 加入 `GITHUB_PATH`。Inkscape 使用同步返回控制台输出的 `inkscape.com`。[Chocolatey 参数和安装脚本](https://community.chocolatey.org/packages/miktex.install)

基础MiKTeX的首次缺包下载可能超过doctor的短诊断时限。工作流提前更新数据库与已装包，安装 `cm-super`，生成字体映射，然后复制共享字体、`figure_typography.tex`、figure preamble及CVPR／NeurIPS模板，以 `--enable-installer` 编译四个小样。小样显式将 `FigureTypographySource` 指向复制的本地文件，保持无关cwd的依赖闭包。`AutoInstall=1`、统一用户级范围和显式命令参数消除弹窗等待；每条准备命令保留原始输出。小样覆盖正文、无衬线、粗体、斜体、数学、TikZ和Courier，并预先加载Latin Modern以及Matplotlib PGF可选使用的 `scrextend`。

正式 suite 保留 `--disable-installer`。若新图引入尚未准备的宏包，任务明确失败并保存缺包日志，把依赖加到准备阶段小样后重跑即可。共享 MiKTeX 应统一改成管理员模式维护，不能只给其中一条命令补 `--admin`。[包管理](https://docs.miktex.org/manual/miktex-packages.html)；[配置工具](https://docs.miktex.org/manual/initexmf.html)；[自动安装设置](https://docs.miktex.org/manual/miktex.ini.html)；[引擎参数](https://docs.miktex.org/manual/miktex-pdftex.html)；[字体映射](https://docs.miktex.org/manual/miktex-fontmaps.html)

### macOS：完整 MacTeX 与 PATH

`brew install --cask mactex-no-gui inkscape` 安装完整 TeX Live 的无 GUI MacTeX 和本机架构的 Inkscape。cask 安装不会追溯修改已经运行的 shell；配置把 `$(dirname "$(command -v pdflatex)")` 写入 `GITHUB_PATH`，后续步骤再解析 pdfLaTeX，并记录实际绝对路径。标准链接适配 Intel／Apple Silicon，不在脚本中猜 `TeX Live 的版本目录`。[MacTeX 标准路径](https://tug.org/mactex/What_Is_Installed.pdf)；[MacTeX cask](https://formulae.brew.sh/cask/mactex-no-gui)；[Inkscape cask](https://formulae.brew.sh/cask/inkscape)

若换成已有软件的自托管机器，`mactex-no-gui` 与 `basictex`／`mactex` cask 冲突，应保留合适的现有安装并跳过对应安装步骤。默认文件面向 GitHub 提供的新 VM。

### Linux：必要宏包与可缩放字体

apt 安装 `texlive-latex-base`、`texlive-latex-recommended`、`texlive-latex-extra`、`texlive-fonts-recommended`、`texlive-pictures`、`texlive-plain-generic`、`cm-super`、`lmodern`、`inkscape`。额外宏包覆盖 standalone、caption、cuted、catchfile、import 等；字体集合让共享 Times／Helvetica／数学字体可缩放地嵌入。`DEBIAN_FRONTEND=noninteractive` 只用于该 apt 命令。此环境的 TeX 由发行版包管理器维护，不与另一套系统外 `tlmgr` 更新混合。[Ubuntu TeX Live 集合](https://packages.ubuntu.com/noble/texlive-full)；[额外宏包文件表](https://packages.ubuntu.com/noble/all/texlive-latex-extra/filelist)

## 报告与通过判定

下载名为 `native-paper-<runner>-py<version>` 的 artifact：

| 文件／目录 | 用途 |
|---|---|
| `NATIVE_ENVIRONMENT.json` | 本机平台／架构、镜像、Python／包版本、TeX／Inkscape 路径和版本、提交及任务 URL |
| `miktex preparation/` | Windows 包管理输出、模板小样和编译日志 |
| `real figures 中文/RUN_REPORT.json` | 全部真实案例、冻结身份、输入保护、子命令、日志及产物哈希 |
| `real figures 中文/workspace/` | 本次独立复制的输入、各例新图与新论文页、实际构建报告 |
| `NATIVE_OUTPUT_AUDIT.json` | 逐例实际PDF/PNG解码、字体、稿件状态与字节核对 |
| `native SVG export 中文/export.json` | 本机 SVG 导出、局部栅格尺寸和实际内嵌像素 |
| `native SVG paper/` | 新 SVG 导出的原生图件与真实稿件 |
| `BYOL five fonts 中文/FONT_PROOF_MANIFEST.json` | 同一真实BYOL图的五种字体及每版原生放置、嵌字和产物身份 |
| `BYOL five fonts 中文/BYOL_FIVE_FONT_PAGES.pdf` | 五种字体的真实TeX论文页对照 |
| `portability 中文/PORTABILITY.json` | 中文空格路径、无关 cwd、重复字节和 caption 独立性 |

同一项内重复 PDF 必须字节一致；不同系统／TeX 版本不要求 PDF 哈希相同。跨环境还要比较数据、ROI、图形坐标、公式、字体、透明度、裁剪和实际显示。

任务为绿、编译报告通过，表示自动构建与实现检查通过。最终打开实际图件和稿件校样，另记与作者主张、方法和数据的对应、阅读路径、字号、遮挡与图文关系的审读结果。用本机报告和任务 URL 填写 `templates/cross_platform_matrix.csv`。

各平台按本次运行结果报告实际覆盖范围。

## 与旧 CI 的关系

`portable.yml` 保留为旧版教学路线，调用 `tools/run_examples.py`，使用旧DejaVu／mathtext、基础SVG组装器及PyMuPDF模拟页。`tools/run_paper_examples.py` 保留v1.3的十个原生TeX工程案例。v1.5正式真实论文路线使用 `paper_native.yml` 和 `tools/run_real_reproductions.py`；历史路线与当前真实复现的通过范围分别记录。


本地语法、命令接口和依赖闭包检查只证明其相应范围；远程系统的结论由实际原生任务和完整产物支持。
