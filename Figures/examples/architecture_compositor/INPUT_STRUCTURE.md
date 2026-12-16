# 输入结构与可编辑接口

`config.json` 同时定义科学结构、最终版面、图注和对应正文；冻结的透明资产、字体文件与该配置共同构成权威输入。所有路径以配置文件所在目录为基准。

## 顶层字段

| 字段 | 含义 |
|---|---|
| `schema_version` | 当前为 `1` |
| `figure_id`, `title`, `description` | 稳定图件身份及无障碍说明 |
| `canvas` | 用户坐标的宽高、实际输出宽度 mm、PNG 的 dpi |
| `fonts` | `regular`、`bold` 对应的相对 TTF 路径 |
| `assets` | 透明 SVG/PNG 文件、素材 ID、作者、许可、来源与语义角色 |
| `nodes` | 节点几何、实体/出现位置身份、角色、父节点、命名端口 |
| `edges` | 命名源/目标端口、关系、路由点、样式 |
| `labels` | 普通文本、位置、字级、对齐和角色色 |
| `formulas` | MathText 源、位置、字级和角色色 |
| `symbols` | 量的定义与维度 |
| `illustration` | 通用示意所用的对象及颜色来源记录 |
| `caption` | 必填的 `en`、`zh` 图注源 |
| `body` | 必填的 `en`、`zh` 正文段落源 |

ID 使用字母或下划线开头，后续可有字母、数字、下划线、点和短横。各列表中的 ID 在全图唯一。JSON 数字必须有限，节点和文字必须位于画布内。

## 节点和端口

```json
{
  "id": "mean",
  "entity_id": "mean",
  "occurrence_id": "mean-main",
  "role": "global mean feature",
  "shape": "rect",
  "box": [485, 454, 170, 65],
  "ports": {
    "in":  {"at": [0, 32.5],   "kind": "in"},
    "out": {"at": [170, 32.5], "kind": "out"}
  },
  "fill": "#f3f6f8",
  "stroke": "#627e90"
}
```

`box` 是全局 `[x, y, width, height]`，原点在左上，y 向下。`ports.at` 是相对于该节点左上角的局部坐标。上例 `mean:in` 的全局坐标为 `[485, 486.5]`。端口 `kind` 为 `in`、`out` 或供边界贯通使用的 `bridge`。

`shape` 支持 `rect`、`circle`、`asset` 和 `none`。圆的 box 必须为正方形。`asset` 节点用 `asset` 字段引用素材 ID；素材按原始 `viewBox` 等比放入节点 box。`parent` 表示模块包含关系，子节点必须处于父节点 box 内。`role`、`entity_id` 和 `occurrence_id` 随源码保存，资产组同时保留父节点和角色属性。

模块输入端口位于可见边界。资产端口由实际对象轮廓确定；替换成有不同透明留白的图像时，应重新核对局部坐标。验证器通过资产自身的透明通道检查端口附近是否存在可见像素。

## 边与准确箭头

```json
{
  "id": "features-to-mean",
  "from": "features:mean",
  "to": "mean:in",
  "relation": "mean feature branch",
  "via": [[370, 486.5]],
  "color": "#3e566a"
}
```

源、目标都是 `node:port`。组装器只接受存在且方向相容的端口。`via` 中每个点都是全局路由坐标。SVG 路径精确从源端口画到目标端口，箭头多边形的第一个顶点就是目标端口；箭头朝向取末段方向，不依赖渲染器的 marker 支持。末段长度必须足够容纳箭头。

边的可选样式为 `width`、`color`、`dashed`、`arrow` 和 `arrow_size`。线型改变时，同步修改图注中的关系定义。本示例所有箭头表示特征或条件信息的流向。

## 普通文字与数学

```json
{"id":"mean-label", "text":"Mean pooling", "at":[570,480], "size":20, "anchor":"middle"}
```

`at` 是文字基线位置，`anchor` 可为 `start`、`middle`、`end`。字级以 viewBox 用户坐标为单位；实际 pt 等于 `size × width_mm × 72 / 25.4 / canvas.width`。本例 19 个用户单位约为 8.08 pt。更换画幅或物理宽度后，应重新检查实际字号。

```json
{"id":"summary-formula", "source":"$z=H^{\\mathsf{T}}\\alpha$", "at":[655,417], "size":22, "anchor":"middle"}
```

公式用成对 `$` 包裹，JSON 反斜杠写成 `\\`。公式字形由 MathText 生成，在独立 `formula-layer` 中显示为矢量路径，原始数学源保留在 `data-source` 和导出的 `formulas.tex`。`\alpha`、分数、根式、上下标与转置使用数学语法，避免用普通 Unicode 字符拼接复杂公式。

## 图注、正文与可定位输出

`caption.en`、`caption.zh`、`body.en` 和 `body.zh` 是图文的唯一输入。四项必须是完整的非空字符串；缺项、只含空白或 `TODO`、`TBD`、`待填写` 等未填占位符会在构建前明确报错。字段中填写段落，章节标题由构建器生成。

每次构建都会输出 `CAPTION_AND_BODY.md`，依次保留四个章节标题：`English caption`、`中文图注`、`English body paragraph`、`中文正文段落`。图注首句沿用加粗的主题句格式，段落文字来自配置。根目录同名文件只负责指向生成文档。

`text-manifest.json` 保存配置文件名与哈希，以及每个章节的 `source_json_pointer`、`source_text_sha256`、`output_line_start`、`output_line_end` 和 `rendered_text_sha256`。例如 `/caption/en` 明确定位英文图注，文档行号定位实际导出。`build-report.json` 同时绑定文档和 manifest 的哈希。论文页应读取同一次构建输出的图件与 `CAPTION_AND_BODY.md`。

## 本示例的方法定义

| 符号 | 定义 |
|---|---|
| `X` | 含 n 个 token 的输入序列 |
| `H` | 编码后的 n × d 特征矩阵；第 i 行是列向量 hᵢ 的转置 |
| `q` | d 维上下文向量 |
| `α` | n 维 token 权重，`softmax(Hq / sqrt(d))` |
| `z` | d 维上下文摘要，`Hᵀα`，等于加权特征向量之和 |
| `h̄` | d 维平均表征，`(1/n) Σᵢ hᵢ` |
| `g` | 接收 d 维向量的预测头 |
| `ŷ` | 预测输出，`g(z + h̄)` |

编码器输出 H，H 的一支进入核心汇聚，另一支进入均值旁路。q 只进入核心汇聚。两支输出在相加节点合并，随后进入预测头。中央展开的四个加权项是核心模块内的计算说明；总体拓扑由模块边界端口给出。

## 文件与错误处理

默认不覆盖任何输入或已有导出；`--output` 必须是新目录或空目录。校验错误返回退出码 `2`，标准错误中给出 `ERROR:` 和位置。正常构建返回 `0`。输出先在目标位置的临时兄弟目录中完成，成功后再提交为完整输出目录。

`--asset ID=PATH` 在内存中覆盖该次构建的素材路径。报告同时记录原始配置哈希、有效素材列表、覆盖参数及实际读取的素材哈希。修改图文后，从新输出目录运行 `verify.py --config <同一配置文件> --output <该输出目录> --report <新报告路径>`，并查看实际导出。验证器按传入配置所在目录解析全部资产和字体，核对该配置、SVG 元数据、构建报告及生成图文 manifest 的来源和哈希。省略 `--config` 时，默认读取验证脚本旁的 `config.json`。
