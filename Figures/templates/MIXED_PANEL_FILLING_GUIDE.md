# 多面板统计与来源约定怎样填写

这是一份字段填写示范，**不是完成的科学输入或验收报告**。a、b、c只是演示面板ID，没有预设研究方向、真实数值或统计结论。

## 一图是否只需要一份data_contract

仅当整图各面板确实共享统计单位、分析定义和验证范围时，才在figure_spec.data_contract填写一份约定文件。任何面板的对象单位、估计量、n、区间或来源能力不同，就各建一份data_contract，填写panel_id，用figure_spec.data_contracts显式映射；单一data_contract留null。不能靠把不同n连成一段自由文本来掩盖差别。

例如：

```json
{
  "figure_id": "Fig1",
  "panels": [
    {"panel_id": "a", "role": "方法关系示意"},
    {"panel_id": "b", "role": "由原始观测计算的比较"},
    {"panel_id": "c", "role": "忠实重画外部已报告汇总"}
  ],
  "data_contract": null,
  "data_contracts": [
    {"panel_id": "a", "path": "contracts/Fig1_a.json"},
    {"panel_id": "b", "path": "contracts/Fig1_b.json"},
    {"panel_id": "c", "path": "contracts/Fig1_c.json"}
  ]
}
```

上述path是待制作项目中的示意路径，不是本包已经提供的数据。正式任务必须实际创建这些文件，并填入有来源的内容。也可用data_contract_map.csv保留同一映射，两个入口应指向相同事实。

## 每份合同记录不同的科学内容

| 面板 | 验证路径 | 独立单位/n/估计量怎样填 | 要保留什么 |
|---|---|---|---|
| a | schematic | 真正不含统计时明确N/A及理由；填写科学关系与定义来源 | 方法/公式/结构定义和关系核查，不造数据 |
| b | analysis_reproduction | 由实际原始观测和设计填写该面板的单位、n、配对、聚合和区间 | 原始观测、处理、独立复算与对应图 |
| c | plot_reproduction | 按来源已报告的定义填写；未知的n/区间方法标明未获得，不伪造 | 冻结汇总、精确来源/版本、转录与映射；写明底层统计未复核 |

若b又含两个不同独立单位的子面板，应继续拆清单，不因为同属一张Fig1就共享一个n。图注逐面板说明，正文按实际证据强度表述。绘图复现通过不允许把c写成与b同等的原始数据复核。

最终release中的data_validation须与这些面板逐项对应，mixed只是多条真实路径的容器，不是降低验证要求的第四种分析方法。具体机器字段及覆盖规则见tools/README.md。
