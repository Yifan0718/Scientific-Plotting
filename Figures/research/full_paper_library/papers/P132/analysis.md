# P132 — EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks

## Reading scope and source

Mingxing Tan and Quoc V. Le, ICML 2019 / PMLR 97:6105–6114. All ten fixed PMLR PDF pages were read, including references. Pages 5–6 were reopened because the first combined text output truncated their middle. Complete visual pages 1, 2, 4, 5, 6, 7 and 8 were displayed at 126 dpi; Figure 1 was additionally displayed at 288 dpi. The official PMLR entry links the paper and code, with no separate supplement. This record covers eight numbered figures and six tables.

## Scientific question, construction and conditions

The paper asks how a fixed baseline ConvNet should grow under memory and FLOP constraints. It separates the operator architecture from depth, width and resolution multipliers. Uniform stage scaling narrows the search space, while the resource constraint makes clear that a larger network is not a free improvement. The empirical observation is diminishing return when only one dimension grows, and a dependence between the useful settings of different dimensions.

Equation 3 sets depth = alpha^phi, width = beta^phi and resolution = gamma^phi, with alpha beta^2 gamma^2 approximately 2. The powers reflect the approximate cost of ordinary convolutions: depth enters linearly; channel width and spatial resolution enter quadratically. The relation is approximate because operator mix and integer rounding matter. This is not an exact FLOP identity for every architecture. A small search at phi = 1 finds alpha = 1.2, beta = 1.1 and gamma = 1.15; the authors then keep those constants when scaling B0 to B7.

B0 is itself obtained with a multiobjective architecture search using accuracy times a FLOP-budget term raised to -0.07. Its target is about 400 million FLOPs, its blocks are mobile inverted bottlenecks with squeeze-and-excitation, and Table 1 defines the nine stages. The paper therefore studies both a better baseline and a scaling rule; Figure 8 and Table 3 are the controls that help separate the scaling contribution from the new architecture.

ImageNet training uses RMSProp (decay and momentum 0.9), batch-normalization momentum 0.99, weight decay 1e-5, initial learning rate 0.256 decaying by 0.97 every 2.4 epochs, swish, fixed AutoAugment, stochastic depth and size-dependent dropout 0.2–0.5. Comparison conditions exclude ensembles, multicrop evaluation and models pretrained on 3.5 billion Instagram images. The Table 4 latency claim is specifically batch size 1, one core of Intel Xeon E5-2690, averaged over 20 runs. Parameters, FLOPs and this hardware latency are different quantities and must retain separate units.

Transfer experiments fine-tune ImageNet checkpoints on eight datasets. Table 5 has two different comparator columns: best publicly available models and best reported results. The reported geometric-mean parameter savings are 4.7x and 9.6x respectively. Neither means that every dataset improves over every comparator; Stanford Cars and Pets have stronger listed competitors, and some parameter counts are unavailable.

## Evidence assessment and internal discrepancies

Author conclusions: balanced scaling improves the tested resource/accuracy tradeoffs; the resulting B7 reaches 84.4% ImageNet top-1 with about 66 million parameters; CPU latency and transfer experiments support broader efficiency claims under their stated protocols. These are empirical results for the tested families, not a universal optimality proof.

Actual observations: Figure 1 embeds a nine-row comparison table inside a scatter/frontier chart. It preserves an off-axis GPipe entry rather than stretching the x axis to 556 million parameters. All 22 plotted markers and all three authored guide paths are visible. One black marker on the blue guide at about 10.9 million parameters / 78.6% is not directly named; it must remain unnamed rather than receiving a guessed model name. The red B0 point is at 76.7%, while Table 2 reports 76.3%. Figure 1's GPipe inset says 556M, whereas Table 2 says 557M. Both are recorded source facts; Q30 uses the complete Figure 1 values without silently reconciling them.

Figure 4's legend and caption use r = 1.3, while nearby prose says r = 2.0. Figure 5's inset says NASNet-A 80.7%, unlike the 82.7% plotted point and Table 2; that figure also has an attribution typo on ResNet-152. Figure 7's CAM illustrations support a local qualitative reading for two examples, not a measurement of universally better localization. These differences make exact figure identification necessary during reconstruction.

## Reproduction and transferable visual decisions

Q30 reconstructs all of Figure 1, including 22 markers, the red scaling path, the gray and blue authored guide paths, all originally supplied model labels, the nine-row inset and the off-axis note. The graph's calibrated vector coordinates remain separate from the rounded printed inset values. Parameter and accuracy uncertainties are not reported, so no error bars or fitted confidence envelopes are added.

The meaningful visual priority is a connected, colored model family against quieter reference markers, with direct identity labels. Keep the original compact aspect and inset region instead of converting the scientific tradeoff into bars. Retain the GPipe inset to communicate the out-of-range comparator without forcing most data into the left edge. An authored guide connecting selected models should be identified as such; it is not a statistically estimated frontier or interpolation of untested architectures. Preserve separate resource plots and hardware measurements rather than renaming FLOPs as speed. The conceptual block drawing in Figure 2 derives its meaning from repeated operators and changed geometric dimensions; decorative objects would obscure that relation.

## Every figure and table

### Figure 1 — main, PDF page 1

Complete size–accuracy scatter, three guide paths and embedded nine-row table. The red B0–B7 family reaches 84.4% at a plotted 66.4M parameters; the inset rounds this to 66M. GPipe is tabulated at 84.3%, 556M and explicitly not plotted. The blue path includes an unnamed black marker. Direct labels and the inset carry different roles, and all must survive reconstruction. See documented B0/Table 2 discrepancy.

### Figure 2 — main, PDF page 2

Five aligned conceptual networks compare baseline, width, depth, resolution and compound scaling. Horizontal extent encodes channel count, repeated blocks encode depth, and block-face size encodes spatial resolution. Dashed dimension brackets explain the encoding. This is a geometric scientific schematic, not a hand-drawn object illustration. Repeated colors keep stage identities stable across all five panels.

### Figure 3 — main, PDF page 4

Three controlled single-dimension experiments plot FLOPs against ImageNet top-1. Every point carries its w, d or r multiplier. The x ranges differ, while the y ranges match; widths, depths and resolutions all show saturation near 80%. The figure motivates a limitation of these specific single-variable sweeps rather than a claim that deeper or wider networks never help.

### Figure 4 — main, PDF page 4

Four width sweeps share one axis, distinguished by depth/resolution settings and line styles. The red d=2,r=1.3 series rises above the d=1,r=1 baseline. Dots are evaluated widths, not time steps. The actual legend/caption r=1.3 is the authoritative figure condition despite nearby prose saying r=2.0. The internal bottom-right legend uses otherwise sparse data space.

### Figure 5 — main, PDF page 6

The FLOP–accuracy counterpart to Figure 1 includes a comparison inset. It must remain distinct from the parameter plot and CPU latency Table 4. The red family ends at B6 in this plotted range. The NASNet-A inset 80.7% disagrees with the 82.7% point/Table 2; this discrepancy is retained in analysis, so a reproduction cannot blindly combine these inputs.

### Figure 6 — main, PDF page 7

Eight complete transfer-data panels use logarithmic parameter axes, dataset-specific accuracy ranges and a shared symbol legend. EfficientNet is a connected red family while reference architectures use black marker shapes. The second-row Pets curve bends down at the largest model, showing that the family does not improve monotonically on every transfer task. A common x encoding permits comparisons but the different y scales prevent direct visual ranking of gains across datasets.

### Figure 7 — main, PDF page 8

Two ImageNet examples (bakeshop and maze) compare original images, baseline and four scaling policies through CAM heatmaps. Warm colors show activated areas, and compound scaling displays more localized example-specific details. The images are qualitative evidence, not ground-truth segmentations or a numerical localization metric. All six columns and both rows form one figure.

### Figure 8 — main, PDF page 8

Four scaling strategies start from EfficientNet-B0, plotting ImageNet accuracy against FLOPs. Shared baseline and model family control the architectural starting point; the red compound curve has a larger accuracy rise within the plotted budget. Width/depth/resolution series retain their distinct styles and points. The panel isolates the scaling-rule contribution more directly than the cross-family comparisons.

### Table 1 — main, PDF page 5

Nine B0 stages specify operators, input resolution, output channels and repeat counts. MBConv1/6 and kernel sizes are separate architectural choices. Spatial reduction and channel growth are explicit, so a reconstruction of the method should use these stage identities rather than arbitrary block counts.

### Table 2 — main, PDF page 6

ImageNet model groups list top-1/top-5 accuracy, parameters, FLOPs and ratios to the nearby EfficientNet. Ratios are group-specific, not all relative to B0. B7 is 84.4/97.1%,66M,37B. GPipe has 557M and no FLOP value; the missing cell must remain missing. Ensembles, multicrop and Instagram pretraining are excluded. B0 76.3% differs from its Figure 1 point.

### Table 3 — main, PDF page 6

MobileNetV1, MobileNetV2 and ResNet-50 each have original, single-dimension and compound-scaled conditions. The compute budgets are close but not identical (for example V2 compound 1.3B versus 1.1–1.2B), so the comparison is a resource tradeoff rather than a perfectly equal-compute randomized ablation. Compound entries are highest within the listed family.

### Table 4 — main, PDF page 6

Two CPU comparisons report accuracy together with latency: ResNet-152 0.554s versus B1 0.098s, GPipe19.0s versus B7 3.1s. Ratios5.7x and6.1x derive from one CPU-core, batch1 measurements averaged over20runs. They are not GPU throughput claims; no run variance is printed.

### Table 5 — main, PDF page 7

Eight datasets, two comparator regimes, model-specific parameter counts and geometric-mean ratios. Bold type denotes better accuracy within columns, while missing parameters for DAT-related entries remain dashes. Parameter totals differ from ImageNet because classifier heads change. Five of eight state-of-the-art claims are metric/dataset-specific, and ties appear on Aircraft/Food.

### Table 6 — main, PDF page 8

Training/test counts and class numbers define all eight transfer datasets, from 2,040 training examples in Flowers to 75,750 in Food-101. This table anchors the scope of transfer claims; the dataset-specific test sizes and label counts cannot be treated as one pooled evaluation.
