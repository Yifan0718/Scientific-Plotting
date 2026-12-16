# M17 科学任务与制图说明

GraphSAGE: sample outward, aggregate inward, predict from the embedding

## 实际阅读位置

Figure 1, page 2; Section 3.1 and Algorithm 1, pages 3–4

## 原图信息逐项去向

- complete target-centered graph -> repeated aligned graph objects
- two sampling depths and selected outward paths -> nested hop outlines and sampling arrows
- node-feature vectors and inward aggregation -> feature strips and reversed edge flow
- two aggregator roles -> named teal/blue paths
- graph context and label outputs -> distinct output branches from z_v

## 风格与层级理由

图对象自身被采样、着色、传递特征并产生预测。手绘线进入节点及邻域边界，精确箭头与 TeX 符号保持稳定；三个阶段以同一图作为视觉连续体。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
