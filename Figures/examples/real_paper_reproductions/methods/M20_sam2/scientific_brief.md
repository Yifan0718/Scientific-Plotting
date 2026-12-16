# M20 科学任务与制图说明

SAM 2: promptable segmentation with streaming object memory

## 实际阅读位置

Section 4, pages 4–5; Figure 3, page 5

## 原图信息逐项去向

- four unrolled source frames and masks -> four exact pixel layers, same source opacity role
- image encoder, memory attention and mask decoder -> current-frame central computation
- mask/points/box prompt path -> three distinct prompt inputs
- mask memory encoder and bank -> output-memory write path
- temporal memory feedback -> four aligned return paths with current path emphasized

## 风格与层级理由

真实分割图像必须保留像素身份；精确框架承载编码与记忆路径。该例属于科学图像架构图，不把真实照片或记忆卡片宣称为手绘。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
