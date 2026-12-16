# M22 科学任务与制图说明

PerAct: language-conditioned actions in voxel space

## 实际阅读位置

Figure 2, page 4; Sections 3.1–3.3, pages 4–5

## 原图信息逐项去向

- source left/right sensors, time and goal -> sensor frusta, real voxel input, t=3 and exact goal
- five voxel patch examples and word tokens -> separate modality paths
- position embedding and 2048×512 latent vectors -> explicit input and latent paths
- PerceiverIO, decoder and encoder skip -> exact computational branch
- all four Q heads and source selected states -> translation image, rotation sphere, open0 and collide1

## 风格与层级理由

机器人物理场景和体素 patch 是科学主体，使用真实资产和精确三维数据表示；避免用卡通机器人取代体素机制。空间支路与非空间动作支路分区，保留完整原图任务。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
