# P140 — Understanding the difficulty of training deep feedforward neural networks

## Full paper and scientific interpretation

All eight pages (printed pages249–256) were read, including every derivation, dataset definition, conclusion and reference. All12figures and the single table were displayed at165dpi. The publisher page lists the complete paper PDF and no separate formal supplement. This is a study of optimization, activation saturation and initialization in dense feedforward networks, not a modern convolutional-network benchmark.

The experiments use one to five hidden layers,1,000units per hidden layer, minibatches of10, a softmax output and negative log-likelihood. Learning rate and depth are selected separately on validation data; the best Shapeset depth is five except sigmoid, for which four works better. Shapeset-3×2 has nine classes from unordered combinations of one or two shapes; a second shape may hide no more than half the first. The training images are32×32, whereas Figure1 shows64×64 shape renderings. MNIST uses50k/10k/10ktrain/validation/test. CIFAR has40k/10k/10kafter validation extraction. Small-ImageNet is37×37grayscale with ten broad classes and90k/10k/10ksplits; it is not modern1,000-class ImageNet.

The standard initialization is uniform ±1/sqrt(fan_in), with zero biases. For equal widths its n Var(W)=1/3. Under independent weights, equal input variance and an approximately linear symmetric activation with f′(0)=1, preserving forward variance suggests fan_in Var(W)=1, while preserving backward variance suggests fan_out Var(W)=1. The compromise is Var(W)=2/(fan_in+fan_out), implemented as uniform ±sqrt(6/(fan_in+fan_out)). This source's normalized initialization is a weight-initialization rule, not batch normalization or normalization of inputs during training. The assumptions apply at initialization; the authors explicitly explain why the calculation does not continue unchanged once activations and weights become dependent.

Logistic sigmoid's nonzero mean and lower asymptote cause the top hidden layer to collapse toward zero. In the four-hidden-layer example it slowly escapes around epoch100; the five-layer run stays stuck. Symmetric tanh avoids that particular zero-output saturation but standard initialization produces sequential saturation from lower to upper layers. Softsign approaches ±1 more gradually and different layers move together. Back-propagated activation gradients can shrink across depth while weight-gradient variances remain similar because they multiply the corresponding input activations. Confusing those two gradients would reverse the explanation of Figures7and8.

The authors evaluate activations on a fixed300test images, pooling units at the same layer. Standard deviations in Figures2,3,9and10 describe activation or gradient distributions; they are not confidence intervals over repeated training runs. The quoted98-percentile markers depict activation spread. The source does not specify separate lower/upper quantile definitions clearly enough to rebrand them as a95%or98%confidence band.

## Evidence chain and source details

Figure11 compares seven complete trajectories on an online source of Shapeset images. The x axis is examples seen, reaching25million, not wall-clock seconds or epochs. Several earlier plots use epochs of20,000minibatch updates. With minibatch10 these are units of200,000processed examples; no constant real-time training speed is implied. The red normalized-tanh curve converges substantially below ordinary tanh, and softsign is less sensitive to the initialization change. Pre-training plus supervised fine-tuning is a separate reference method, not part of the normalized initialization algorithm. The shown test-error ordering and Table1's different experiments should not be forced to have identical endpoint values.

Table1 reports five-layer test errors and identifies a statistically favored group through boldface at p=.005. It does not bold only the smallest entry: MNIST bolds1.64and1.76, and Small-ImageNet bolds69.14,68.13and68.57. The text gives no detailed test/sample protocol for reconstructing new p values. Preserve the stated grouping; do not infer standard errors. Tanh normalization changes Shapeset27.15→15.60, an11.55percentage-point reduction, while Softsign16.27→16.06is much smaller. The100k-example SVM59.47versus normalized-tanh50.47comparison is a separate limited-data baseline; it is not the online Figure11 endpoint.

The theoretical wording about an average singular value and infinitesimal-volume change is informal: a volume ratio is the product of singular values, not generally their arithmetic mean. Equation13 also writes Var[x] where the backward recurrence normally depends on the output-gradient variance. Use the explicit, verified forward/backward variance conditions to explain the initialization. These transcription checks belong in the internal scientific analysis, not as defensive add-ons to a figure caption.

## Visual design, fonts, density and reuse

The useful design lesson is a chain from observed activation failure, through per-layer distributions, to optimization outcomes. A reusable layout should preserve this explanatory distinction rather than replace every distribution with an arbitrary neural-network cartoon. Figure1 contains genuine dataset images; it is not a hand-drawn method diagram. Figures6–9 align standard and normalized rows with consistent five-layer identity. This makes layer spread immediately comparable. Their y scales differ between rows, so an overlay or common-scale redesign must be deliberate and documented. The symmetric x ranges are scientific coordinates; the space around zero or in sparse tails is not expendable page padding.

The original color set uses very bright red/green/blue/cyan, with some thin cyan traces weak on white. Redundant marker shapes in Figures3,4and10 help. A reconstruction with true numeric data should preserve the five layer identities while using darker, distinguishable hues and consistent line styles. Error-distribution width must stay visually separate from confidence bands. Same-width comparison is essential because Figure12 fits two data panels into a single paper column, with unusually small plotted text.

The body uses NimbusRomNo9L-Regu around9.96bp, caption text has a serif/slanted variant, and equations use Computer Modern. Plot labels are raster lettering, not embedded text. Figure11's source image is1600×1167pixels placed at243.00×177.24bp, about474pixels/inch; a whole-image enlargement does not create editable data or native TeX text. This source-type distinction was checked from the PDF image inventory, not guessed from the appearance.

Q38 was intentionally reassigned to a complete data-backed figure from P138. This paper remains fully analyzed, but a crop-and-relabel version of its raster training plot is not credited as a data-to-chart reproduction. If revisiting its curves, obtain author data or explicitly use a separately evaluated digitization protocol with pixel-level uncertainty. The current workflow does not fabricate curve values by treating a raster trace as exact logs.

Primary publisher: https://proceedings.mlr.press/v9/glorot10a.html . Fixed PDF: https://proceedings.mlr.press/v9/glorot10a/glorot10a.pdf . Paper SHA256 and every displayed page are recorded alongside this analysis.

## Every figure and table

### Figure 1 — main, PDF page 2

Two5×10montages show50synthetic shape images and50Small-ImageNet examples. The64×64display resolution differs from32×32training for Shapeset. Grayscale, common tile size and no gutters give a compact view of variability. Individual examples are dataset observations, not generated evidence or a method-comparison grid.

### Figure 2 — main, PDF page 3

Four layer means with vertical SD bars show sigmoid layer4collapsing to zero, then moving upward near epoch100. The epoch unit is20kminibatch updates. Bars pool activation variation over units/examples and are not run-to-run uncertainty. The detached legend to the right uses almost the full column width efficiently.

### Figure 3 — main, PDF page 4

Two aligned panels compare tanh above and softsign below. Five layer identities retain color and shape. Marker-only extremes encode the source98-percentile spread, solid marked traces encode SD about the central region. Sequential saturation in tanh versus coordinated evolution in softsign is the intended comparison. Preserve all ten upper/lower layer traces per statistic rather than displaying a single summary line.

### Figure 4 — main, PDF page 4

Two normalized activation histograms after training show layer-dependent saturation for tanh and shoulders around±.6–.8for softsign. All five layers appear, including the sharp cyan central layer5peak. y reaches3and is a density-like normalized histogram, not a probability restricted to1. Per-bin counts or smoothing kernels are not specified.

### Figure 5 — main, PDF page 5

Two wireframe objective surfaces share W1/W2coordinates: black cross-entropy above red quadratic cost. It illustrates broad flat areas in the quadratic objective for a two-layer random-input/target network. Relative vertical amplitude is not a prediction-accuracy comparison. Both surfaces, axis directions and occlusion must be retained; an arbitrary3Ddecorative mesh would not reproduce the experiment.

### Figure 6 — main, PDF page 6

Tanh activation histograms at initialization: standard above has increasingly sharp zero peaks for upper layers; normalized below has nearly overlapping distributions. Top y range0–15and bottom0–2differ. x spans−1to1in both panels. The common layer key is necessary to explain which distribution sharpens.

### Figure 7 — main, PDF page 6

Back-propagated gradient histograms at initialization contrast a sharply concentrated lower-layer distribution under standard initialization with overlapping broader distributions under normalized initialization. Top y range0–100and bottom0–10differ; x ranges also differ. These are gradients with respect to preactivations, not the weight gradients in Figure8.

### Figure 8 — main, PDF page 7

Weight-gradient distributions at initialization nearly overlap across five layers under both schemes, with different overall width: roughly±.025versus±.14x ranges and300versus60y maxima. The figure complements rather than contradicts Figure7because the mathematical quantities differ. Both panel labels and scales are required.

### Figure 9 — main, PDF page 7

Upper/lower SD envelopes of weight gradients across training separate under standard initialization and remain closer under normalized initialization. These are distribution spreads, not confidence bounds or stochastic-seed bands. The shared five-layer order and two-row layout are the scientific structure; gradients above and below zero are both meaningful.

### Figure 10 — main, PDF page 7

Single compact normalized-tanh panel uses the same percentile-versus-SD visual grammar as Figure3. Five layers move into substantial activation ranges early and remain synchronized more closely. It should be compared with Figure3top, not treated as a new quantitative performance score.

### Figure 11 — main, PDF page 8

Complete seven-trajectory online Shapeset test-error figure, from0to25million examples. Sigmoid depth5stays near83%, depth4eventually improves; tanh/softsign and normalized variants form lower groups; pre-training converges lowest. Source legend order follows final error. There are no repeat-run intervals. All scientific curves are raster content, so exact editable numeric trajectories are unavailable from this PDF.

### Figure 12 — main, PDF page 8

Complete two-panel MNIST/CIFAR10comparison contains five methods per panel with different y ranges (approximately1.5–3and52–65%). Both panels have x to25million processed examples. Thin overlapping traces and tiny labels are legitimate improvement targets once numeric data exist; one panel alone would not be a whole-figure reproduction.

### Table 1 — main, PDF page 7

Five method rows and four datasets report test error for five hidden layers. Boldface denotes the source significance grouping atp=.005, not only the numerical minimum. Nmeans normalized initialization. Shapeset normalization effect for tanh is11.55pp, while different datasets retain their own difficulty and class definitions. Small-ImageNet must be named explicitly in a new caption.
