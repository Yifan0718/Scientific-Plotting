# M21 科学任务与制图说明

Decision Transformer: predicting actions from return-conditioned histories

## 实际阅读位置

Figure 1, PDF page 1; Section 3, PDF pages 4–5: trajectory representation and Eq. (2) on p. 4; architecture, training and Algorithm 1 on p. 5

## 原图信息逐项去向

- two complete return/state/action triplets -> six aligned token columns
- modality embeddings plus positional encoding -> six embedding strips and shared label
- causal transformer -> shared sequence operator
- state-position linear action readouts -> two precisely aligned decoders
- return 21, Atari image, control-pad action -> all three concrete input examples

## 风格与层级理由

按 token 的因果顺序布局比泛化流水框更重要。状态图像不重新生成，动作 readout 对齐到状态位置；颜色只区分三种模态。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
