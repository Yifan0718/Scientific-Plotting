# M14 科学任务与制图说明

FlashAttention: bringing exact attention tiles to SRAM

## 实际阅读位置

Figure 1 and introduction, page 2; hardware and execution model, page 3; tiling algorithm, Section 3

## 原图信息逐项去向

- all three memory levels, bandwidths, capacities -> three exact hierarchy strata
- Q, K transpose, V and O dimensions -> live TeX matrix strips
- outer K/V and inner Q loops -> labeled directional iteration paths
- SRAM tile and HBM writeback -> explicit local tile and output arrow
- all five PyTorch stages and fused FlashAttention stage -> calibrated stacked runtime bars

## 风格与层级理由

内存层级、矩阵块和测量值都是科学对象，使用几何示意而非卡通。三个原始子任务保留为一幅完整图，性能优势通过实值和 7.6× 标注立即可见。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
