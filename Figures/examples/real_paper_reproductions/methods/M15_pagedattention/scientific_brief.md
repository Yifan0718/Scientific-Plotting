# M15 科学任务与制图说明

PagedAttention: a growing sequence with noncontiguous KV pages

## 实际阅读位置

Section 4.2 and 4.3; Figure 6, page 6

## 原图信息逐项去向

- request A and complete seven-token prompt -> request sheet and prompt
- source output order fathers then brought -> explicit appended slots and phase markers
- four logical pages and four-token capacity -> page objects with exact slot grids
- all block-table entries and count 3→4 -> middle table
- physical blocks 0–8, occupied page identities and three mapping paths -> physical-page rack

## 风格与层级理由

页是正在写入和分配的核心对象；页内追加、跨页申请与非连续页映射组成语义动作。表格数值保持精确，外轮廓采用有控制的手绘线。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
