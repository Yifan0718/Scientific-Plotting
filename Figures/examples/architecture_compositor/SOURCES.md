# 工具依据与素材来源

核对日期：2026-12-08。这里记录具体版本、官方说明和本次执行观察，供复现使用。

| 项目 | 官方来源 | 本例使用方式 |
|---|---|---|
| Matplotlib 3.10.8 | [PyPI 发布页](https://pypi.org/project/matplotlib/3.10.8/) | Python wheel；普通文字字形路径与数学排版 |
| TextPath | [官方 API](https://matplotlib.org/3.10.7/api/textpath_api.html) | 从文字构造可导出的矢量路径；输入 font 文件明确指定 |
| MathText | [官方数学表达式文档](https://matplotlib.org/3.10.7/users/explain/text/mathtext.html) | 自带数学排版器与 DejaVu 数学字库，默认不调用外部 TeX |
| PyMuPDF 1.26.6 | [PyPI 发布页](https://pypi.org/project/pymupdf/1.26.6/) | Windows、macOS、Linux 的 CPython wheel；读取基础 SVG、导出 PDF、栅格化 PDF |
| SVG 转 PDF | [官方 Document.convert_to_pdf](https://pymupdf.readthedocs.io/en/latest/document.html#Document.convert_to_pdf) | 文档对 SVG 转换能力的说明促使本例使用受测 SVG 子集，并实际交叉渲染 |
| PDF 栅格化 | [官方图像接口示例](https://pymupdf.readthedocs.io/en/latest/recipes-images.html) | 按指定 dpi 生成 PNG，并保留页面物理尺寸 |
| resvg-py 0.5.0 | [官方 API](https://resvg-py.readthedocs.io/en/latest/api.html)、[发布页](https://pypi.org/project/resvg-py/0.5.0/) | 验证时独立读取 SVG，禁止读取系统字体并传入随附字体文件 |
| DejaVu 字库 | 随 Matplotlib 分发的 `LICENSE_DEJAVU`，本例保存于 `fonts/` | 普通文字常规和粗体随包交付；数学字形通过 Matplotlib 的资源接口定位 |

PyMuPDF 的官方安装文档说明其 wheel 包含渲染所需组件。当前最新版本与本例固定版本的 Python 最低版本可能不同；复现使用 `requirements.txt` 明确指定的版本。平台运行结果由 `qa/verification.json` 记录，wheel 文件的存在不当作原生平台执行记录。

## 本次实际渲染观察

默认四个资产使用基础路径、矩形、分组和透明度。可编辑 SVG 使用 live text 与内嵌字体，轮廓 SVG 使用固定字形路径；两者均由 resvg 独立渲染并与 PDF 对照。验证器另将透明 PNG 叠放在深色底上，核对透明区与对象区。

单独的 clipPath 探针显示：本次 PyMuPDF 1.26.6 没有执行该裁剪，而 resvg 执行正确。组装器因此明确拒绝剪裁、遮罩与滤镜 SVG，保留基础矢量和已裁好透明 PNG 的稳定路线。这个决定对应实际发现的导出差异。

## 本例自制素材

`assets/token_sequence.svg` 表示四个 token；`feature_matrix.svg` 表示四行、三个通道的编码特征；`weighted_tokens.svg` 表示四个加权贡献；`summary_vector.svg` 表示三个通道的聚合向量。`token_sequence.png` 是首个资产的透明高分辨率导出。

这些资产是为本例编写的程序化原始几何，无第三方图标或论文插图。它们采用统一的轮廓、二维视角和角色色；原始 SVG 直接给出可编辑路径。作者与许可、衍生关系及哈希集中保存在 `assets/manifest.json`。
