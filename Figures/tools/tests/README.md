# 门禁逻辑的可移植回归测试

运行：

~~~bash
python tools/tests/test_release_gate.py
~~~

仅需 Python 3.10+ 标准库；也可从其他工作目录传入脚本绝对路径。脚本从自己的位置定位两个实际工具，不复制或模拟门禁实现。

所有输入标记为 **SYNTHETIC_TEST_ONLY**，在 `TemporaryDirectory` 内创建。每个回归实际调用工具 CLI 并核对 JSON 状态与退出码，结束时（包括失败退出）删除临时文件。仓库中没有这些伪造的审读 JSON、通过报告或发布对象；它们不能充当论文图的审查证据。

当前包含 104 项既有缺陷回归：逐图轮数、同轮多角色、最终版本与尺度、图注正文对象、finding 闭环、原始分析/绘图/示意范围、混合面板覆盖、已报告模型输出来源、原始观测误标、冻结与最终审读顺序、同图轮次先后、发现/冻结/关闭时间上下界、跨图交错与分别关闭、同一真实两工作表 XLSX 中的原始/汇总子源，以及嵌套同名清单与字节完整性。

其中 9 项直接对应独立 R3 再检查发现的问题：失败检查必须与同一 review 内同一图/版本的 finding 关联，不能删光问题、借用其他图/版本/reviewer 的问题，整体 BLOCKED 也必须对应失败检查。正向对照保留同轮多角色共享缺陷、同一 review 内多张失败图分别跟踪并闭环的合理记录。

新增 14 项对应独立 R4 的两项发现：实际文件的路径别名不能绕过原始/汇总来源冲突，且正常别名应在数据输入、最终对象、冻结和审阅证据中保持同一身份；共享多图报告应按当前图的检查判断是否完成最终审读。正反例覆盖 `./`、内部重复分隔符、相同/不同内部 selector、别名哈希不符和包外路径、重复最终对象、共享/等价拆分报告，以及本图实际失败不能被另一个角色的 PASS 抵消。共享报告中的每条 finding 仍须跟踪并闭合。

成功输出 `TESTS_PASS`。若当前系统不允许创建符号链接，该一项明确列为 `skipped`，输出 `TESTS_PASS_WITH_SKIP`；不会将未运行项计为通过。本次实际环境运行 104 项、通过 104 项、跳过 0 项。

测试验证门禁是否按设计阻止具体记录缺口，不判断真实研究是否正确、图片是否精致或审稿是否诚实，不计入独立 R1/R2/R3/R4。


## v1.5 continuation engineering checks

`python -m unittest tools.tests.test_frozen_benchmark_integrity tools.tests.test_source_figure_identity tools.tests.test_review_assembly -v`

These use clearly synthetic temporary records to test identity, final selection, native-platform deferral, three-round chronology, exact artifact inspection and faithful transport of review judgments. They do not count as paper reading, actual image inspection, benchmark reproduction or quality approval. The assembler's positive synthetic test executes both real record validators; negative cases reject empty forms, missing caption reads, blank blind-reader restatements, missing comparison evidence and unobserved scales.
