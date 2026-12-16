# 跨环境制作、重建与验收

## 1. 默认环境契约：真实 TeX 图件与稿件

v1.3 默认入口是 **`tools/run_paper_examples.py`**。它在包外新建项目，重新生成 4 个复杂图和 6 个 plot／qualitative 案例，核对科学数值和图像像素，再用 pdfLaTeX 实际编译 10 个论文置入案例。每个案例生成原生图件 PDF、真实稿件 PDF、校样和构建记录；正文较长时按模板自然续页。正式图注与正文来自独立 `.tex` 文件，绘图脚本只生成图形、数值和必要数值宏。

推荐 **Python 3.12**，根目录固定依赖要求 Python 3.11 及以上。用根目录 `requirements.txt` 安装 NumPy、Matplotlib、Pillow、PyMuPDF；还必须安装 TeX Live、MacTeX 或 MiKTeX 及所需宏包。默认引擎为 `pdflatex`，`--engine` 也接受 `pdflatex`／`pdflatex.exe` 的完整路径。该路线同时用 pdfLaTeX 测量 PGF 文字与编译论文，不能只把最终编译命令换成另一引擎。

| 依赖／输入 | 默认路线中的作用 |
|---|---|
| `examples/paper_fonts.tex` | 示例正文与数学栈；接入实际论文时镜像该论文的字体配置 |
| `examples/figure_typography.tex` | 图内字族、字号、常规/强调角色；TikZ、PGF、TeX overlay共用 |
| `examples/fig1_paper_suite/` | 复杂图、模板、独立 prose、真实编译与校样工具 |
| `examples/contribution_focus/`、`examples/qualitative_grid/` | 定量／定性数据、像素源与 paper profile |
| `examples/PAPER_CASES.json`、suite 的 `figures.json` | 案例对应关系与实际论文置入清单 |
| Inkscape | 从 SVG 重新导出 PDF+TeX 时需要；十案例的原生 TikZ／PGF 重建不依赖它 |
| PyMuPDF | 检查已编译 PDF、嵌入字体、页面边界并渲染校样；不排版正式论文页 |

`doctor.py` 会真实编译字体、公式和 TikZ 小样。找到名叫 `pdflatex` 的程序只是第一步；doctor 与实际稿件编译通过，才说明所需宏包和字体可用。实际平台、依赖、命令、退出码与产物身份保存在每轮运行报告中。

选择与操作系统匹配的 TeX 发行版。首次使用时，可以从[单例重建](../../handoff/WORKFLOW_MAINTENANCE.md)开始。

## 2. Windows：MiKTeX 与 PowerShell 7

以下本地示例采用用户级 MiKTeX，包管理命令不加 `--admin`。全系统安装应在管理员终端用相应安装的 `--admin` 模式维护，避免把两套配置混用。[MiKTeX 安装说明](https://miktex.org/howto/install-miktex)；[用户／管理员模式](https://docs.miktex.org/manual/miktex.html)

已安装 Chocolatey 的电脑可一次装齐宏包：

```powershell
choco install miktex.install --yes --no-progress --params "/Set:complete /ThisUser"
```

`/Set:complete` 和 `/ThisUser` 是该安装包实际支持的参数。也可使用 MiKTeX 官方安装器；安装后打开新终端。沿用基础安装时，使用 `ci/paper_native.yml` 的 Windows 依赖准备步骤：更新包数据库、安装可缩放字体，再以 `--enable-installer` 非交互编译共享 preamble 和模板小样，下载实际缺少的依赖。正式 suite 构建使用 `--disable-installer`，缺包时会停止并保留日志，不等待弹窗。[Chocolatey MiKTeX 参数](https://community.chocolatey.org/packages/miktex.install)；[MiKTeX 引擎参数](https://docs.miktex.org/manual/miktex-pdftex.html)

在解压后的包根目录打开 PowerShell。先校验原包，再把环境与新产物放到包外。直接调用虚拟环境解释器，无需改变 PowerShell 执行策略：

```powershell
py -3.12 -X utf8 tools\verify_bundle.py .
py -3.12 -m venv "..\paper-env"
& "..\paper-env\Scripts\python.exe" -m pip install -r requirements.txt

$paperTexBin = Join-Path $env:LOCALAPPDATA 'Programs\MiKTeX\miktex\bin\x64'
$paperEngine = Join-Path $paperTexBin 'pdflatex.exe'
& "..\paper-env\Scripts\python.exe" -X utf8 examples\fig1_paper_suite\tools\doctor.py --engine "$paperEngine" --output "..\paper doctor 中文"
& "..\paper-env\Scripts\python.exe" -X utf8 tools\run_paper_examples.py --engine "$paperEngine" --output-dir "..\paper rebuild 中文"
```

安装位置不同时，把 `$paperEngine` 改为实际路径；全系统安装常见位置为 `%ProgramFiles%\MiKTeX\miktex\bin\x64\pdflatex.exe`。运行器把所选引擎目录加入子进程 PATH，使 PGF 测量与论文编译找到同一安装。输出目录必须尚不存在；重跑使用新的并列名称。

需要重新导出 SVG 时安装 `choco install inkscape --yes --no-progress`。Windows 上优先用其 `bin\inkscape.com` 命令行入口；`svg_to_tex.py --inkscape` 接受完整路径。CI 显式设置 PATH，不假定安装器能改变已经启动的 shell。

## 3. macOS 与 Linux：先装 TeX，再重建

### macOS

Homebrew 的 `mactex-no-gui` 保留完整 TeX Live，省去 GUI 应用。它与 `basictex`／`mactex` cask 冲突；已有完整 MacTeX 时直接使用现有安装。[MacTeX 安装内容](https://tug.org/mactex/What_Is_Installed.pdf)；[Homebrew cask](https://formulae.brew.sh/cask/mactex-no-gui)

```sh
brew install --cask mactex-no-gui
command -v pdflatex
pdflatex --version
```

安装后重新打开终端以载入 PATH。CI 从新登录的 shell 取得 pdflatex 所在目录，写入 `GITHUB_PATH`。SVG 转换另装 `brew install --cask inkscape`。[MacTeX PATH](https://tug.org/mactex/READ_ME_FIRST.pdf)；[Inkscape cask](https://formulae.brew.sh/cask/inkscape)

### Ubuntu／Debian 系 Linux

Ubuntu 24.04 原生 CI 使用发行版软件包，装齐本 suite 所需的 LaTeX、PGF／TikZ、额外宏包和可缩放字体：

```sh
sudo apt-get update
sudo env DEBIAN_FRONTEND=noninteractive apt-get install --yes --no-install-recommends \
  texlive-latex-base texlive-latex-recommended texlive-latex-extra \
  texlive-fonts-recommended texlive-pictures texlive-plain-generic \
  cm-super lmodern inkscape
pdflatex --version
```

其中 `texlive-latex-extra` 提供 standalone、caption、cuted 等额外宏包，字体包用于避免缺字或 Type 3 位图字体。仅安装 `texlive-base` 不足以覆盖本套件。发行版管理的 TeX 用 `apt` 维护；其他 Linux 发行版可用 TUG TeX Live 安装器与对应宏包集合，再运行同一 doctor。[Ubuntu 宏包文件清单](https://packages.ubuntu.com/noble/all/texlive-latex-extra/filelist)；[Ubuntu TeX Live 集合](https://packages.ubuntu.com/noble/texlive-full)；[TeX Live 安装说明](https://tug.org/texlive/quickinstall.html)

### 两个平台共同的 Python 入口

从包根目录执行：

```sh
python3.12 -X utf8 tools/verify_bundle.py .
python3.12 -m venv ../paper-env
../paper-env/bin/python -m pip install -r requirements.txt
../paper-env/bin/python -X utf8 examples/fig1_paper_suite/tools/doctor.py \
  --output "../paper doctor 中文"
../paper-env/bin/python -X utf8 tools/run_paper_examples.py \
  --output-dir "../paper rebuild 中文"
```

如果合适的 Python 3.11／3.12 在本机名为 `python3`，替换前两行的名称即可。总运行器内部会再做 doctor；单独运行 doctor 能在批量绘图前定位安装问题。

## 4. 统一运行器与局部迭代

`tools/run_paper_examples.py` 使用 `pathlib`、参数数组、当前 Python 解释器和显式 UTF-8。它把正式制作输入复制到包外新项目，从另一工作目录依次执行真实 doctor、复杂图源／资产生成、定量 PGF 与定性面板生成、科学与像素核验、十案例真实 TeX 构建。运行结束检查复制的输入及手写 `.tex` 未被构建改写。

| 新项目中的报告 | 能证明的范围 |
|---|---|
| `RUN_REPORT.json` | 本次实际平台、Python／依赖、命令、输入保护及总入口结果 |
| `doctor/DOCTOR.json` | pdfLaTeX、共享字体、公式和 TikZ 的真实编译 |
| `PLOT_CHECKS.json` | 定量重算、科学来源与像素实现检查 |
| `paper_outputs/BUILD_REPORT.json` | 每个置入案例的引擎、输入、编译、尺寸与 PDF 检查 |
| 各案例的 `record.json`、`figure/`、`paper/` | 原生图、稿件、TeX 日志、嵌入字体与校样 |

局部迭代在新项目工作副本中进行。改 `caption.tex`／`body.tex` 后重编受影响稿件；改数据或绘图规则后先生成对应 PGF／资产，再编译。例如在工作副本的 suite 目录执行：

```sh
python tools/build.py --manifest figures.json --output "../paper iteration 02"
```

可用 `--only` 加清单中的案例 ID 做局部构建。`figure_directory`、`text_directory`、`metrics_file` 按清单所在目录解析；正式句子继续由 `.tex` 维护。完整接口见 `examples/fig1_paper_suite/README.md`。

普通安装不需要 `--tex-env`。确需局部环境变量时，传入“名称到字符串”的 JSON，同时保证 `--engine` 在当前 PATH 可找到或使用绝对路径；不要把某台机器的安装路径写入共享制作源。

## 5. 共享字体、公式与 SVG 导出

`examples/paper_fonts.tex` 保留示例正文的Times与mathptmx数学；`examples/figure_typography.tex`定义图内角色，默认roman继承、可统一改为sans。PGF测量与独立图使用相同两份源，构建器复制并记录两者SHA。已有论文继续控制自己的正文与数学，图的preamble不自动覆盖。字体配置变更后，重新生成受影响PGF与实际稿件；只改最终论文会使文字测量与成品不一致。详见第19章。

最终 PDF 要核对实际嵌入字体、字号、负号、上下标、希腊字母、粗体与数学符号。正文为中文或增加专业字符时，另设确有相应字形的字体／引擎方案并重新验收；路径含中文本身不要求把英文论文改用中文字体。

### SVG 默认桥接：Inkscape PDF+TeX

```sh
python examples/fig1_paper_suite/tools/svg_to_tex.py path/to/asset.svg \
  --output "../converted asset 中文" --raster-dpi 600
```

原 SVG 保留为编辑源。`artwork.pdf` 保存图形，`artwork.pdf_tex` 保存 TeX 文字层，图内正式文字与公式由论文字体排版。`clipPath` 和渐变继续在矢量层；含 mask／filter 的顶层纯图形组按原位置与层叠顺序局部栅格化，默认 **600 dpi**，其余图形与文字保留矢量／TeX 身份。不要因局部效果把整张方法图统一转为 PNG。[Inkscape PDF+LaTeX 导出定义](https://inkscape.gitlab.io/inkscape/doxygen/inkscape-application_8cpp_source.html)

效果组中的正式文字移到独立文本层；SVG 需有明确 `viewBox`。linked image 会嵌入中间文件；CSS 间接指定的效果可用 `--rasterize-layer-ids` 指定顶层纯图形组。照片、实验图和残差图保持本来的栅格身份，继续检查来源像素和插值规则。

`export.json` 同时记录局部 PNG 像素尺寸、最终 PDF 的实际内嵌图像尺寸和渲染器版本。本轮 Linux 实测发现，Inkscape 1.4 的 PDF soft mask 仅设置 `--export-dpi=600` 仍可能嵌入 72 dpi 图像；当前脚本先生成局部效果 PNG，再核对最终 PDF 是否保留其像素尺寸。命令中的“600”不是成品分辨率证据。实测记录见 `examples/fig1_paper_suite/VALIDATION.md` 与 `svg_bridge/exported/export.json`。`svg_bridge/` 是 clip／渐变／mask／TeX 文字的接口夹具，不计入四个复杂论文图。

## 6. 路径、文件字节与跨环境语义

清单内统一相对 POSIX 路径 `/`，读写时按组件交给 `pathlib`。本地日志可显示系统分隔符。清单校验拒绝驱动器路径、UNC、越界路径和非规范身份；UTF-8 读写不依赖系统默认代码页。中文／空格路径在 shell 中整体加引号，程序内部仍用参数数组。[pathlib](https://docs.python.org/3/library/pathlib.html)；[subprocess](https://docs.python.org/3/library/subprocess.html)

源目录与输出目录保持并列，避免逐轮嵌套。文件名避开 Windows 保留名、末尾空格／点、大小写冲突及非法字符。运行器拒绝原包内的输出及已有输出目录；再次运行使用新名字。

**同一冻结环境**先核对干净重复构建的 PDF 字节。suite 固定 `SOURCE_DATE_EPOCH` 并控制 pdfTeX 日期／文档 ID。`tools/verify_portability.py` 在中文和空格目录、从无关 cwd 编译三次：前两次核对图件与稿件 PDF 字节，第三次只改图注，要求图件 PDF 不变、稿件 PDF 改变、改后的句子进入稿件文本。

**跨系统或 TeX／字体版本**另核对数据、ROI、计算、页面与图形坐标、文字／公式、嵌入字体、裁剪、透明度及实际校样。不同环境的二进制哈希差异不能单独判定科学内容变化，也不能据此忽略端点错位、字体替换、文字溢出或残差尺度变化。抗锯齿差异按相关图像区域度量，并结合实际查看解释。

纳入 Git 时保留根目录 `.gitattributes`。`* -text` 保持冻结文件 add／checkout 的字节，不随平台自动转换 LF／CRLF，保护数据来源哈希、代码清单与原始语言指导。已有其他换行约定的项目，应对这些冻结文件维持明确的逐字节策略。[Git 属性文档](https://git-scm.com/docs/gitattributes)

## 7. 原生三系统 CI

默认配置为 **`ci/paper_native.yml`**，详细安装与报告说明见 `ci/README.md`。把本包放在仓库根目录，再将配置复制为 `.github/workflows/paper_native.yml`。工作流以配置模板提供，没有创建、发布或运行外部仓库。

| 原生 runner | TeX 与 SVG 准备 | Python |
|---|---|---|
| `ubuntu-24.04` | apt：必要 TeX Live 宏包集合、可缩放字体、Inkscape | 3.11、3.12 |
| `windows-2025` | Chocolatey：用户级 MiKTeX、Inkscape；预先非交互准备缺包 | 3.11、3.12 |
| `macos-15` | Homebrew：MacTeX no-GUI、Inkscape；设置标准 TeX PATH | 3.11、3.12 |

六个任务均在自己的原生宿主执行，未用 Linux 容器代替 Windows／macOS。当前 GitHub 标准 runner 表中 `macos-15` 为 Apple Silicon；Intel 可另加 `macos-15-intel` 并单独记录。工作流采用已核对存在的 `actions/checkout@v7`、`actions/setup-python@v7`、`actions/upload-artifact@v7`，只读仓库权限。[GitHub runner 表](https://docs.github.com/en/actions/reference/runners/github-hosted-runners)；[checkout](https://github.com/actions/checkout/releases)；[setup-python](https://github.com/actions/setup-python/releases)；[upload-artifact](https://github.com/actions/upload-artifact/releases)

每项安装根目录固定 Python 依赖，完成真实十案例重建、本机 Inkscape SVG 转换与实际内嵌像素检查、PDF+TeX 实际稿件编译，以及路径／重复字节／caption 独立性检查，上传本项报告、日志、PDF 和校样。TeX 由系统包源安装，实际版本写入环境记录；Python 锁定文件不等于冻结全部 TeX 与操作系统组件。

将各平台的实际运行环境、输入与输出范围分别填入跨平台记录。

## 8. 故障定位与关闭条件

| 现象 | 具体动作 | 关闭证据 |
|---|---|---|
| 找不到 `pdflatex` | 检查 PATH；`--engine` 传真实绝对路径 | doctor 引擎路径、版本与编译退出码 0 |
| MiKTeX 缺 `.sty`／字体或弹窗 | 统一安装范围，更新数据库，执行 CI 非交互依赖准备，再跑 doctor | 准备日志、doctor PDF、正式构建通过 |
| MacTeX 安装后当前 shell 找不到 TeX | 重启终端，确认 `command -v pdflatex` 能定位引擎；Actions 写入 `GITHUB_PATH` 后从下一步调用 | 引擎版本和真实编译成功 |
| Python 模块缺失 | 用执行脚本的同一 Python 安装根目录 `requirements.txt` | 解释器、依赖版本、退出码 0 |
| 路径被截断／配置找不到 | 完整路径加引号；确认配置相对其所在目录 | 无关 cwd 与中文空格路径构建通过 |
| 输出目录已存在 | 使用新的并列目录 | 旧文件身份不变，新报告完整 |
| 字体不同／PDF 出现 Type 3 | 核对唯一字体源、宏包与映射，重新生成 PGF 测量和稿件 | 共享源身份、实际嵌入字体与校样正确 |
| SVG 效果缺失／局部模糊 | Inkscape PDF+TeX，只栅格化必要效果，核对实际嵌入像素 | 局部尺寸、透明度、裁剪与实际显示正确 |
| 图超过栏目宽度 | 按目标物理宽度重排结构和内容 | 原生宽度门禁通过，最终字号和阅读路径成立 |
| 同环境 PDF 字节变化 | 查输入、共享字体、引擎版本、日期／ID、输出设置 | 找到差异来源，冻结并复验 |

`PASS_REBUILD_AND_IMPLEMENTATION_CHECKS` 与 `PASS_BUILD_AND_GEOMETRY` 表示相应自动检查完成。最终验收打开原生图与真实稿件校样，核对成图与作者主张、方法和数据的对应、贡献焦点、字号、遮挡、float 位置及图注／正文的互补关系；自动结果与独立审图结论分别记录。

## 9. 旧版教学路线的保留范围

`tools/run_examples.py`、`ci/portable.yml` 及旧模块的 DejaVu／Matplotlib mathtext、PyMuPDF 模拟论文页继续用于基础绘图和工程教学。旧入口无需系统 TeX，`--verify --independent-svg` 检查旧组装器与独立 SVG 渲染器的对应实现；它不替代 v1.3 的真实稿件、共享字体与正式 caption 工作流。

旧组装器只支持受测的基础 SVG path／shape，曾发现 PyMuPDF SVG 转换忽略 `clipPath`；该旧接口限制仍适用。新增或接收含裁剪、渐变、遮罩的论文图时，使用第 5 节 Inkscape PDF+TeX，不把旧接口限制扩大成整包限制。旧路径和字节保护测试可继续补充，正式交接以本章默认入口生成的真实 PDF 与实际平台证据为准。
