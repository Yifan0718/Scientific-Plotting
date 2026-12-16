# 跨平台执行矩阵

实际完成的执行记录是Linux/Python3.12.16；下表用于后续CI或本机验证。

| 系统 | Python | 安装 | 自检 | 示例 |
|---|---|---|---|---|
| Linux | 3.11、3.12 | requirements.txt | selfcheck.py | 三配置 |
| Windows | 3.11、3.12 | requirements.txt | selfcheck.py | 三配置 |
| macOS | 3.11、3.12 | requirements.txt | selfcheck.py | 三配置 |

在各平台选择相应解释器，于examples/qualitative_grid内执行：

~~~text
python -m pip install -r requirements.txt
python selfcheck.py --report ci_results/SELF_CHECK.json
python render_grid.py --config demo_with_gt.json --output ci_results/with_reference
python render_grid.py --config demo_without_gt.json --output ci_results/without_reference
python render_grid.py --config demo_single_column.json --output ci_results/single_column
~~~

重复构建到同一输出目录时加--overwrite。自检使用参数列表、shell=False验证跨工作目录、空格与Unicode路径。可使用python -X utf8统一终端编码。

保存各平台SELF_CHECK.json、audit.json、PDF/SVG/PNG及实际尺寸校样；记录保留运行系统与Python版本。验收依次检查依赖安装、自检全部通过、三配置构建、源图SHA、物理尺寸180/130/90mm，以及Ours焦点/收益/箭头/单栏可读性。独立审阅人、时间与结论另行记录。

当前SELF_CHECK.json与VISUAL_REVIEW.json属于作者验证记录。
