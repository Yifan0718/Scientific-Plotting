# M13 科学任务与制图说明

LoRA: adapting a frozen weight through a low-rank branch

## 实际阅读位置

Section 3, page 3; Figure 1, page 1

## 原图信息逐项去向

- input and output vectors -> live TeX x/h and dimensioned vector strips
- frozen pretrained square matrix -> blue W0 matrix
- A Gaussian initialization -> narrowing trainable factor
- B zero initialization -> expanding trainable factor
- rank r -> explicit bottleneck; additive branch -> exact plus port

## 风格与层级理由

矩阵宽度与秩瓶颈直接编码算子维度，适合精确标准图。原图紧凑；新图选择 83 mm 单栏，使初始化与参数状态能用正文一致字号读清。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
