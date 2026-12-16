# M19 科学任务与制图说明

ControlNet: adding a trainable conditional branch

## 实际阅读位置

Figure 2, PDF p. 3; Section 3.1, Eqs. (1)–(3), PDF pp. 3–4; Section 3.2, Eq. (4) for the conditioning encoder, PDF p. 5

## 原图信息逐项去向

- original block x→F→y -> left before path
- frozen original copy -> right main branch
- condition c and first zero convolution -> input conditioning path
- trainable copy and second zero convolution -> residual control branch
- two additions and yc -> separate exact ports and output

## 风格与层级理由

此图靠拓扑而非装饰表达改动，选用真正单栏黑白线稿。冻结状态用文字直接说明，替代对小字号不友好的锁头图案。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
