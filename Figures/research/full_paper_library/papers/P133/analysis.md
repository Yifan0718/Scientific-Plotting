# P133 — Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift

## Scope and evidence

The fixed ICML/PMLR main PDF has nine pages; its official one-page supplement describes the Inception variant. All ten source pages were read. Complete main pages4–8 and supplement page1 were displayed at126dpi, with Figure1 additionally displayed at360dpi. Main Figures3 and4 are tabular visuals despite their figure labels; the supplement also calls its architecture table Figure1. This record retains those original identifiers and additionally analyzes Algorithms1–2. There are five source-labeled figures and no separately numbered Table; three of those figures are tables in visual form.

## Mechanism and mathematical scope

The authors motivate BN by changes in layer-input distributions during training, called internal covariate shift. They demonstrate why a normalization computed outside the computational graph can cancel gradient updates and cause parameter growth. Their solution puts mean and variance normalization inside the differentiable graph, so the gradient includes dependence on every example in the mini-batch.

For each feature, a batch of m values supplies mean and biased batch variance; a small epsilon stabilizes the denominator. A learned gamma and beta follow normalization. The learnable affine transform can represent identity, so normalization need not constrain every activation to the nonlinearity's central region. Convolutional BN pools each feature map across batch members and spatial locations, and learns one gamma/beta pair per map, not per spatial site. The affine layer's original bias is canceled by mean subtraction.

Training and inference are different procedures. Training values depend on other samples in the batch. Inference instead uses fixed population statistics, estimated across batches with the m/(m-1) variance correction, and combines normalization with scale/shift into one deterministic affine transformation. A diagram that feeds test-batch statistics through the training path would misrepresent Algorithm2.

The scale-invariance argument and the singular-value discussion are different strengths of evidence. The paper explicitly labels the latter a conjecture under Gaussian, uncorrelated and locally linear assumptions that do not hold exactly in practice. Stabilizing each feature's first two moments does not prove that the entire joint input distribution is invariant; the text itself notes that the joint distribution can still change.

## Experimental conditions and results

The activation study uses MNIST, three fully connected hidden layers of100 sigmoid units, small Gaussian initialization, batch60 and50000training steps. It compares test accuracy and the15th,50th,85th percentiles of the input to one typical sigmoid in the last hidden layer. These percentiles describe an activation distribution, not uncertainty across random training seeds. The paper states that this small network is not intended as a state-of-the-art MNIST classifier.

The ImageNet study uses a modified Inception with13.6million parameters, ReLU convolutional layers, asynchronous distributed SGD with momentum,10replicas,5concurrent steps per replica and batch32. Its reported curve is single-crop validation accuracy. BN-Baseline only inserts BN. BN-x5 and BN-x30 also change learning rate, dropout, shuffling, L2regularization, decay schedule, local-response normalization and photometric distortion. Their speedup therefore describes the modified training package, not an isolated learning-rate-only intervention. The baseline reaches72.2% in31million steps; BN-Baseline13.3M, BN-x5 2.1M and BN-x30 2.7M. BN-x30 subsequently reaches74.8%; the sigmoid version reaches69.8% and has no reported time to72.2%.

The ensemble averages probabilities from six BN-x30-based networks, with additional modifications. Its4.82% top-5 result is on the test server, while4.9% is on the50000-image validation set. Figure4 explicitly marks test-server rows; treating them as one common validation comparison would change the evidence. The supplement's architecture differs from original GoogLeNet:5x5convolutions become two3x3layers, an extra28x28Inception module is added, selected modules use stride2before concatenation, and an auxiliary tower has loss weight0.4. The first convolution is separable with depth multiplier8.

## Visual and reproduction implications

Q31 uses complete Figure1: accuracy plus both three-percentile panels. Source curves are recovered from vector segments, preserving the visible start/end and early transient. Only the first panel has numeric step ticks. The percentile panels do not supply numeric x ticks, so their horizontal geometry is retained as normalized displayed progress; no unreported sample times are fabricated. The y-axis remains calibrated to source activation ticks. Keep all three percentiles and the distinction between test accuracy and activation values.

The comparison's strength is common scale across the two activation panels, aligned training direction and close spatial placement to the performance curve. The original does not provide uncertainty intervals or joint distributions; a shaded region must not be called a confidence band. A clearer line-style key can distinguish quantiles in grayscale without changing values. Algorithms1–2 benefit from compact formulas and explicit training/inference separation; replacing this numerical dependence with generic feature-processing boxes would lose the method.

## Every figure and table

### Figure 1 — main, PDF page 6

A complete three-panel MNIST experiment: test-accuracy curves without/with BN, then15/50/85th-percentile trajectories for a typical sigmoid input without/with BN. The unnormalized example exhibits a large early transient and evolving median; normalized trajectories are more stable. The point is one neuron distribution, not all layers or an estimate of training-run variance. Only panel(a) labels training steps numerically. All eight curves are required forQ31.

### Figure 2 — main, PDF page 7

Five complete ImageNet validation-accuracy trajectories compare Inception, BN-Baseline, BN-x5, BN-x30 and BN-x5-Sigmoid. Diamond markers indicate steps at which selected methods match72.2%, not extra model samples. Curves end at different training budgets. The internal bottom-right legend and shared accuracy scale let the early speed and later optimum be read separately.

### Figure 3 — main, PDF page 7

A table-form figure reports steps to72.2% and each method’s maximum validation accuracy. The sigmoid row has no steps-to-threshold entry because its maximum is69.8%. Blank is missing/not-reached, not zero. This table numerically anchors Figure2 while keeping threshold speed separate from ultimate accuracy; it is not an additional curve panel to merge into Figure2 without identification.

### Figure 4 — main, PDF page 8

A table-form figure compares evaluation resolution, number of crops, ensemble size and top1/top5 error. Missing values are dashes. Starred MSRA/BN ensemble results come from the test server; other rows are validation results. The BN ensemble’s4.82% test error differs from its4.9% validation error in the caption. Evaluation protocol columns are necessary to interpret the apparent ranking.

### Figure S1 (source Figure 1) — supplement, PDF page 1

The official architecture table records convolution, pooling and Inception modules with output shapes, depth and branch channel counts. Five prose changes define how it differs from GoogLeNet, including two3x3instead of5x5, extra module, mixed pooling, stride2within modules and auxiliary tower. This is a tabular architecture specification with a figure label, not a hand-drawn method illustration.

### Algorithm 1 — main, PDF page 4

The four-step batch transform computes mini-batch mean, biased variance, normalized value and learned scale/shift. Epsilon appears only in the normalization denominator. Input and output lists cover the entire batch, reflecting cross-example dependence during training. The transform is differentiated through its statistics.

### Algorithm 2 — main, PDF page 5

The network procedure inserts BN, trains original plus affine parameters, freezes the trained network, estimates population moments and replaces BN with a deterministic affine operation. The variance correction m/(m-1) matters. Training and inference are explicitly distinct phases; neither a permanent stochastic test-batch normalization nor a posthoc untracked normalization matches this algorithm.
