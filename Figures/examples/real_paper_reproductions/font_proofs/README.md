# 同一真实 BYOL 原图的五套字体对照

这五页来自 BYOL 原文 Figure 2 的同一组科学关系和几何源。切换字体不会改变两条分支、预测头、EMA 更新和停止梯度的位置与含义。每页包含独立图、正式图注和双栏正文，用于判断整页协调性。它们属于同一个案例 M05，不计为五个复现案例。

| profile | 正文与图中文字 | 选择方式 |
|---|---|---|
| `paper-serif` | 当前共享论文衬线系统，图内同源 | 目标论文采用 Times 类字族时使用其真实字体前导 |
| `coordinated-sans` | 正文沿用论文衬线，图内采用协调的无衬线标签，数学沿用 TeX | 方法图标签较密、论文样本采用此分工时使用 |
| `computer-modern` | Computer Modern 与 TeX 数学 | 跟随相应论文模板 |
| `latin-modern` | Latin Modern 与 TeX 数学 | 跟随相应论文模板 |
| `manuscript` | 完全读取传入的 font-only TeX 前导 | 与已有论文共享 `paper_fonts.tex`；可定义 `\FigureFontFamily` |

`manuscript` 页使用包内明确声明的 Latin Modern + sans 标签示范前导；接入自己的论文时传入该论文的字体前导。它不是对任意未知模板的验收结论。

从 Figures 目录运行：

```text
python tools/build_real_font_proof.py --output NEW_DIRECTORY
python tools/build_real_font_proof.py --output NEW_DIRECTORY --paper-fonts ./paper_fonts.tex
```

路径支持空格及 Unicode。Windows 使用普通本机路径。`--engine` 可指定 pdfLaTeX 可执行文件；专用运行环境可传 `--tex-env`。完整页面见 `BYOL_FIVE_FONT_PAGES.pdf`，下表提供两组方法图的整页对照，每个目录还包含独立图和 SVG 源文件。

主图标签及数学都由 TeX 排版。手绘风格通过对象轮廓、笔触和叙事表现，不通过更换为手写字体实现。最终字体判断还要放回目标会议模板的真实栏目中；这组页面负责五种入口的实际可用性和同内容比较。

## 阅读样张

[BYOL 五字体整页](BYOL_FIVE_FONT_PAGES.pdf) · [架构与定量排版对照](FONT_BEFORE_AFTER.pdf)

| 字体配置 | 潜空间扩散 | SketchRNN |
|---|---|---|
| computer-modern | [整页](computer-modern/M12_ldm/paper.pdf) | [整页](computer-modern/M24_sketchrnn/paper.pdf) |
| coordinated-sans | [整页](coordinated-sans/M12_ldm/paper.pdf) | [整页](coordinated-sans/M24_sketchrnn/paper.pdf) |
| latin-modern | [整页](latin-modern/M12_ldm/paper.pdf) | [整页](latin-modern/M24_sketchrnn/paper.pdf) |
| manuscript | [整页](manuscript/M12_ldm/paper.pdf) | [整页](manuscript/M24_sketchrnn/paper.pdf) |
