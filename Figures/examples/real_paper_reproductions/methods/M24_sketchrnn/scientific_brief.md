# M24 科学任务与制图说明

Sketch-rnn: from ordered pen strokes to a generative latent code

## 实际阅读位置

Sections 3.2–3.3 and Figures 4–5, pages 4–5

## 原图信息逐项去向

- forward S and reverse S encoders with five unrolled cells each -> aligned directional recurrent paths
- concatenated h, mean, sigma, Gaussian noise, multiply and plus -> explicit reparameterization
- latent z and tanh initial state -> decoder initialization and conditioning bus
- five decoder cells, outputs, GMM/softmax sampling, temperature -> complete unrolled decoder
- stroke tuple semantics -> genuine source input sketch and functional offset/pen-state action

## 风格与层级理由

本图采用混合结构：输入手稿、解码输出的相对位移与笔状态承担对象和动作层，展开 RNN、重参数化与条件总线承担精确计算层。

## 图与正文分工

图内保留辨认对象、方向、条件和可读收益所需的短标签。定义、完整解释、采样/训练语义及来源归正文和图注。字体来自统一 TeX 字体配置，不栅格化重做标签。
