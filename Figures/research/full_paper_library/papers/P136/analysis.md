# P136 — Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour

## Scope and main claim

Priya Goyal, Piotr Dollár, Ross Girshick, Pieter Noordhuis, Lukasz Wesolowski, Aapo Kyrola, Andrew Tulloch, Yangqing Jia and Kaiming He, Accurate, Large Minibatch SGD: Training ImageNet in 1 Hour. The fixed source is arXiv:1706.02677v2, dated 30 April 2018; the original report appeared in 2017. All 12 pages, including references, were read. The PDF has eight figures and three tables. Figure 2 contains three panels, Figure 3 contains nine, Table 2 contains three subtables and Table 3 contains two. All were actually displayed in full.

The paper combines an optimization recipe with a distributed implementation. The principal empirical result is that ResNet-50 on ImageNet can use a global minibatch of 8,192 with approximately the same accuracy as the 256-image baseline, while 256 P100 GPUs reduce training to about one hour. This is a claim under a specified architecture, 90-epoch schedule, fixed local BN batch and initialization. The same curve shows deterioration beyond that range. The threshold is an observed operating regime, not a universal maximum batch size.

## Optimization, batch normalization and implementation

The linear scaling rule multiplies learning rate by the factor by which global batch size increases. Its informal justification compares several small updates with one large update while assuming gradients do not change much during the small updates. The paper explicitly says that the updates are not exactly equivalent and that the approximation fails early in training and at sufficiently large batches. Gradual warmup linearly raises the learning rate from 0.1 to the reference rate over five epochs. Constant warmup creates a sudden jump at its end and performs worse in the shown 8k experiment.

Batch normalization complicates the per-example objective because each example depends on other examples in its local statistics group. The authors fix the per-worker BN batch to 32 and do not aggregate BN statistics across all workers. A local batch can then be treated as a single sample from the set of 32-example subsets. Increasing the number of workers changes the number of these samples in an update while retaining the underlying BN objective. The rule does not justify changing the BN statistics group size silently.

The implementation section identifies four concrete invariants. Scaling only cross-entropy changes its relation to L2 regularization and is not generally equivalent to scaling learning rate. Momentum implementations that absorb learning rate into the velocity need a correction when the rate changes. Gradient normalization must match the allreduce sum and the total sample count. One global shuffled epoch is partitioned across workers rather than allowing unrelated worker shuffles to contaminate the comparison. These details help explain why reproducing only the headline learning-rate rule is insufficient.

Communication overlaps gradient aggregation with backward computation. Local reduction and broadcast use NCCL for sufficiently large buffers and CPU operations for small ones. Inter-server reduction uses halving/doubling or ring algorithms: both communicate roughly 2*(p-1)/p times the buffer size, but their numbers of communication steps differ. A partial order between concurrent collectives avoids workers entering incompatible allreduce calls. The implementation uses Gloo and Caffe2 on eight-P100 Big Basin servers with NVLink and 50 Gbit Ethernet. The measured near-90% scaling efficiency is relative to this implementation's eight-GPU baseline; it is not a claim about all hardware or single-GPU peak FLOPs.

## Experimental design and statistical meaning

ImageNet has approximately 1.28 million training images and 50,000 validation images. The ResNet-50 variant places the stride-two convolution in the 3x3 layer. Training uses Nesterov momentum 0.9, weight decay 0.0001 excluding learnable BN coefficients, 90 epochs and rate reductions by ten at epochs 30, 60 and 80. The reference learning rate is 0.1 times global batch divided by 256. The final BN scale in each residual block is initialized to zero, which initially emphasizes the shortcut; all other BN scales begin at one. This initialization benefits both small and large batches and is controlled in Table 2b.

For each trained model, the reported error is the median of the final five epochs. Means and standard deviations are then computed over five independent training runs. Figure 1 shades plus/minus two standard deviations. This is not a confidence interval, and the five epochs are not five independent training replicates. The published Figure 1 band has zero graphical width at the 64-image endpoint; no separate numeric standard deviation is printed there. Q34 preserves that geometry and does not infer that the underlying variance is proven zero.

The baseline is 23.60% ±0.12 top-1 validation error; gradual-warmup 8k is 23.74% ±0.09. No warmup gives 24.84% ±0.37 and constant warmup 25.88% ±0.56. The training curves help attribute this particular gap to optimization rather than a new generalization penalty. These comparisons do not establish a formal equivalence test or universal absence of generalization effects. A source-specific typo appears in the prose below Table 2a: it calls the best 0.1 baseline 23.68%, while the row itself gives 23.60% and assigns 23.68% to 0.2. The row values, Table 1 and Figure 3 agree; the prose typo is not propagated.

Very large batches of at least 12k are simulated with gradient accumulation on a single server because of hardware availability. The authors report checking equivalence with distributed updates. Therefore the final accuracy points beyond 8k must not be described as all having been trained on correspondingly many physical GPUs. ImageNet-5k adds categories and about five times as much data, yet the useful batch-size range remains qualitatively similar. ResNet-101 at 8k has a small 0.28-point degradation, suggesting that the boundary is task/model-specific.

The transfer study pretrains five ResNet-50 models at each batch size and transfers all 35 models to Mask R-CNN on COCO trainval35k/minival. Box and mask AP remain close through 8k and deteriorate at 16k with ImageNet error. The separate Mask R-CNN worker-scaling table uses one released initialization and reports no standard deviations; uncertainty must not be borrowed from the pretraining experiment. Its per-image RoI sampling makes its batch semantics different from simple image classification.

## All visual evidence, density and TeX division

Q34 reproduces the entire Figure 1, including all eleven batch sizes, the mean polyline and the published two-standard-deviation band. Exact vector triangle vertices recover the band; exact line vertices recover the mean. The common endpoint at 64 is retained. The x axis represents repeated doubling, with k=1,024, and the y axis is percentage error. Adjacent points are connected as in the source, without smoothing or intermediate experimental claims.

The source uses Helvetica at approximately 7.17 bp for ticks and 7.89 bp for axes, with Nimbus Roman body text around 9.96 bp. Its one-column plot has a wide, low aspect and a tight caption immediately below. The reconstruction keeps that density and uses the shared TeX paper-font profile for labels and statistical notation. The error band remains a translucent vector region behind a strong point-and-line trace. The mechanism discussion, definition of the per-run statistic and physical-versus-simulated batch condition belong in the caption/body; they should not become decorative badges inside the plot.

Transferable lessons are concrete. Put an uncertainty definition next to a visual that can be mistaken for a confidence band. Keep final validation summaries separate from training-error trajectories even when both appear in one legend. Use matched small multiples when comparing warmup regimes, and preserve the early jump that establishes the mechanism. Distinguish global optimization batch from local normalization batch. In scaling figures, show measured throughput beside a precisely defined ideal baseline and retain units on each resource axis. The paper's Figure 7 dual axes encode a linear seconds scale and a logarithmic minutes scale; copying its shapes without those transformations would misstate the measurements.

## Every figure and table

### Figure 1 — main, PDF page 1

Eleven batch sizes from64to65,536 form a log2-spaced x axis. Mean validation error remains near23.5% through8k, then rises. The shaded band is plus/minus two standard deviations of five per-run final-five-epoch medians. It collapses graphically at64; no numeric SD is supplied there. All means and the full polygon are Q34.

### Table 1 — main, PDF page 7

Four rows compare baseline, no warmup, constant warmup and gradual warmup. The 8k reference rate is3.2 in every large-batch row, while the warmup trajectory differs. Mean±SD comes from five trials. Constant warmup is worst despite its initially smaller rate; Table1 needs Figure2 to expose why.

### Figure 2 — main, PDF page 8

Three matched training-error panels compare warmup choices. The blue constant-warmup curve spikes after epoch5, while gradual warmup eventually follows the orange baseline. Legends contain final validation mean±SD, not uncertainty on each training point. Those two metrics must not be merged.

### Figure 3 — main, PDF page 8

Nine training-curve panels compare batches128through64k with a repeated256 baseline. Small/medium batches overlap after the transient;16kandabove retain training-error gaps. Shared scales and repeated baseline make the mechanism visible. Final validation summaries in each legend remain a separate statistical endpoint.

### Figure 4 — main, PDF page 9

Four curves cross batch size with train/validation metric, using solid/dotted style. Early large-batch validation noise partly reflects less frequently updated running BN statistics, as the caption states. The final agreement does not imply the early validation paths were measured using fresh population statistics.

### Figure 5 — main, PDF page 9

At fixed batch256, doubling learning rate changes the training trajectory even though final validation errors are close. This control distinguishes matched final accuracy from matched optimization dynamics. It supports the specific scaling comparison without asserting all good learning rates produce identical paths.

### Table 2 — main, PDF page 10

Subtable(a)compares linear, fixed and square-root rate choices; its caption has a23.68/23.60typo resolved by the actual rows. Subtable(b)controls last-BN gamma initialization. Subtable(c)shows the small ResNet101 degradation at8k. All three subtables are part of one numbered table and were inspected.

### Figure 6 — main, PDF page 10

The ImageNet5k curve uses the same90-epoch protocol and original1k-class validation task. Its elbow remains near the1k-dataset regime despite more data. No error band is drawn, so Figure1uncertainty must not be copied here.

### Table 3 — main, PDF page 10

Subtable(a)transfers five independently pretrained models per batch to COCO and reports box/mask AP variation. Subtable(b)scales MaskRCNN workers from1to8using one released initialization and has no SD. The different experimental units and iteration schedules are explicit, and all rows were viewed.

### Figure 7 — main, PDF page 11

A single dual-axis plot shows nearly flat seconds per iteration and strongly decreasing minutes per epoch. The left scale is linear and right scale logarithmic. Global batch ranges256to11k, with fixed32images/GPU. The final11k timing point lies beyond the accuracy-preserving8k claim and must not be presented as an equally accurate one-hour model.

### Figure 8 — main, PDF page 11

Actual and ideal image throughput are plotted against8to352GPUs. The ideal line extrapolates the eight-GPU baseline, rather than a hardware theoretical peak. The small gap supports roughly90%scaling efficiency under the stated communication/runtime stack.
