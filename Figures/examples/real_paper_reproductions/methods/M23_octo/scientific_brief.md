# M23 科学任务与制图说明

Octo: token interfaces that adapt to new robot inputs and outputs

## 实际阅读位置

Figure 2, page 3; Section III-A, pages 3–4

## 原图信息逐项去向

- language task and real robot observation tokenizers -> complete left modality paths
- position embeddings p and token sets -> explicit additions and token strips
- task/observation/readout sequence and two actions -> complete pretraining interface
- new observations at two positions -> two dashed inserted token blocks
- new action space/readout/head -> dedicated inserted output path
- octopus branding -> omitted as noncomputational branding; all scientific roles retained

## 风格与层级理由

模块化接口由 token 块的位置与类型直接表达。去掉原图非计算性的品牌 emoji，强化添加输入/输出的真实结构，不把 branding 当成方法语义。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
