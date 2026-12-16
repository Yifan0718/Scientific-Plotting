# 配置参考

配置使用 UTF-8 JSON。图像路径与 JSON output_dir 相对于配置所在目录解析。ID 使用英文字母、数字、下划线或连字符，首字符为字母 / 数字；Windows 保留设备名会被拒绝。

## 顶层

| 字段 | 类型 / 值 | 含义 |
|---|---|---|
| schema_version | 1 | 配置版本 |
| figure_id | ID | 输出文件名 |
| title | 字符串，可省略 | 默认 Aligned qualitative comparison |
| methods | 2–8个 {id,label} 对象有序列表 | 方法列顺序与规范显示名 |
| method_order | ID列表，可省略 | 填写时与methods完全一致 |
| focus_method | 方法ID | 本文方法强调列 |
| baseline_method | 不同于焦点的方法ID | 相对收益比较对象 |
| alignment_confirmed | true | 作者确认各方法共享场景与像素坐标 |
| resampling_policy | none | 已对齐输入的原像素网格 |
| display_interpolation | none / nearest / bilinear | 各方法共同的显示插值 |
| value_range | [L,U]，有限且U>L | 共同物理 / 编码范围；case可覆盖 |
| residuals | 对象 | 参考残差设置 |
| layout | 对象 | 物理尺寸、字号、分辨率 |
| caption | 对象 | 图文内容 |
| cases | 1–12个对象 | 案例与ROI |
| output_dir | 本地目录 | 可由CLI --output覆盖 |

value_range 对一个案例的所有方法共同应用，如uint8 [0,255]、uint16 [0,65535]、归一化浮点[0,1]。

## 案例

| 字段 | 定义 |
|---|---|
| id | 唯一案例ID |
| label | 案例标签 |
| detail_label | 可选放大图说明 |
| images | 方法ID到路径或 {path,expected_sha256} 的映射，集合完整匹配 |
| roi | [x,y,width,height]，整数；左上原点，x向右、y向下 |
| value_range | 可选，覆盖全局范围 |
| annotations | 可选箭头列表 |

ROI 使用半开区间 [x,x+width)、[y,y+height)，对应 image[y:y+height,x:x+width]。第一个像素中心坐标为(0,0)。

## 精确箭头

~~~json
{
  "id": "edge_detail",
  "view": "roi",
  "methods": ["baseline", "ours", "reference"],
  "target": [276, 145],
  "tail": [298, 169],
  "color": "#ECAB30",
  "label": ""
}
~~~

target 是尖端，tail 是尾部；均采用源图坐标。view:roi 在放大图显示，两个端点都须在ROI内；view:full 在全图显示。methods 控制应用列；可共用落点，也可指定某一方法。color、label 可省略。

短箭头靠近具体边界 / 纹理，保留目标细节可见。SVG中有可追踪ID，例如 roi_box_camera_ours、arrow_camera_ours_camera_edge。

## 残差

~~~json
{
  "mode": "required",
  "reference_method": "reference",
  "exact_reference_confirmed": true,
  "formula": "mean_absolute_channel_difference",
  "scope": "roi",
  "colormap": "magma",
  "vmax": "data_max",
  "zero_error_vmax": 1.0
}
~~~

| 字段 | 行为 |
|---|---|
| mode:required | 要求参考方法并生成残差 |
| mode:auto | 有参考生成残差，参考为null时生成图像与ROI比较 |
| mode:off | 生成图像与ROI比较 |
| reference_method | 精确GT方法ID，与焦点/基线不同 |
| exact_reference_confirmed | 残差启用时为true，记录作者对精确参考的确认 |
| formula | mean_absolute_channel_difference |
| scope | roi，显示和计算同一个ROI |
| colormap | Matplotlib注册颜色图，默认magma |
| vmax | data_max或覆盖全部残差的正数，上限1 |
| zero_error_vmax | 全零残差共同上界，默认1 |

无GT时：

~~~json
"residuals": {"mode": "auto", "reference_method": null}
~~~

同步更新methods、method_order、各case的images与箭头methods为实际比较集合。

## 版式

| 字段 | 默认 | 单位 |
|---|---:|---|
| width_mm | 180 | mm |
| margin_mm | 6 | mm |
| column_gap_mm | 4 | mm |
| case_columns | 1 | 案例组列数，可为1或2 |
| case_gap_mm | 5 | mm |
| overview_height_mm | 32 | mm |
| detail_max_height_mm | 30 | mm |
| font_pt | 8.2 | pt |
| title_font_pt | 12 | pt |
| output_dpi | 300 | dpi |
| proof_dpi | 96 | dpi |

图像保持原宽高比。case_columns:2将完整案例组并排排列，每组保留方法列、ROI和残差；案例多于两个时自动换行。每方法列宽至少18mm。示例提供180/130/90mm三种布局。默认字体DejaVu Sans；采用论文规范英文标签，在最终尺寸校样中检查。

## 图文

~~~json
"caption": {
  "topic": "Aligned comparison on selected evaluation cases.",
  "selection": "Cases show the thin structures targeted by the method.",
  "takeaway": "Ours preserves the target boundaries and improves crop fidelity.",
  "body_example": "The matched crops connect the visible structural improvement to the experiment.",
  "demo_note": ""
}
~~~

topic 给出对象/条件，selection 说明选材，takeaway 原样保留一句结论，body_example 可选提供成品正文引导句，程序随后追加同源计算的ROI结果，demo_note 提供演示身份说明。caption.md组织对象、读图、参考定义（启用时）与结论；caption_fields.json保留结构字段；body_template.md留出中心问题、机制和定量联系的位置。

## CLI

~~~text
python render_grid.py --config figure.json --output figures --overwrite
~~~

成功退出码0，stdout为图件/审计路径JSON。输入错误退出码2，stderr为INPUT_ERROR和具体原因。首次/空目录直接写入；--overwrite用于具有同一figure_id审计的已生成目录，仅替换登记产物并保留额外文件。
