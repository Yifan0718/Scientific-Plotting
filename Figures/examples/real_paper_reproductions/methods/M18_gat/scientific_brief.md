# M18 科学任务与制图说明

Graph attention: learned edge weights and independent attention heads

## 实际阅读位置

Section 2.1, equations 1–6 and Figure 1, pages 3–4

## 原图信息逐项去向

- two projected feature vectors -> two four-cell strips
- a-weighted concatenation, LeakyReLU and softmax -> explicit operator chain
- three heads on h1 and neighbors h2–h6 -> three offset, pattern-coded arrows per relation
- self-attention alpha11 -> three distinct self loops
- concat/avg and h1 prime -> exact merge and output

## 风格与层级理由

边权与并行头的结构是核心信息；保留图节点几何和数学排版，使用颜色加线型的冗余编码。避免原图彩色波浪线在小尺寸下产生的视觉噪声。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
