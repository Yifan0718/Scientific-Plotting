# P138 — Deep Compression: Compressing Deep Neural Networks with Pruning, Trained Quantization and Huffman Coding

## Scientific question and complete reading

All 14 pages of the fixed v5 paper were read, including the reference list and Appendix A's timing and power tables. The paper asks how to reduce neural-network storage while preserving measured task accuracy, and how sparse fully connected layers behave on contemporary general-purpose hardware. Its central result is a composition of magnitude pruning, learned weight sharing, and lossless Huffman encoding. These stages remove different redundancies: connections, distinct represented values, and symbol-code length. They are not three interchangeable ways to accelerate dense arithmetic.

The authors train, remove small-magnitude connections, then retrain surviving weights. Sparse storage includes both nonzero values and connectivity metadata. Index differences replace absolute positions; filler zeros handle differences too large for a fixed field. For each layer separately, one-dimensional k-means assigns weights to a codebook. Shared centroids are subsequently fine-tuned by summing the gradients of all connections assigned to each centroid. The compression formula nb/[n log2(k)+kb] includes the codebook, but applies to the stated weight-sharing representation; whole-network tables additionally include sparse indices. Huffman coding occurs after training and saves approximately 20–30% more storage in these experiments.

The paper's ImageNet experiment uses ILSVRC-2012 with 1.2 million training images and 50,000 validation images. Reference models come from the Caffe model zoo and evaluation is without data augmentation. AlexNet goes from 240 MB to 6.9 MB, with top-1 error unchanged at 42.78% and top-5 error 19.73% versus 19.70%. VGG-16 goes from 552 MB to 11.3 MB, with the reported errors slightly lower after compression. These are measured errors on those particular models, not a proof that arbitrary compression preserves accuracy. LeNet-300-100 and LeNet-5 provide smaller MNIST cases.

## What the experiments actually establish

Pruning and quantization combine better than either alone for the tested storage–accuracy tradeoff. The three bit-width plots also distinguish fully connected from convolutional sensitivity: convolutional layers need greater precision. Linear codebook initialization retains representatives at large absolute weights; the initialization experiment generally favors it, with the stated exception at 3 bits. This rationale concerns coverage of rare but influential weights, not a general claim that uniform quantization is the final optimum. Fine-tuning produces nonuniform codebook spacing.

The speed and energy results use only pruned sparse FC6, FC7 and FC8 layers. The authors explicitly did not benchmark quantized/shared-weight kernels because the chosen BLAS interfaces lacked indirect lookup and relative-index support. Hardware is Intel Core i7-5930K, NVIDIA Titan X, and Tegra K1. CPU implementations use MKL dense/sparse routines; GPU implementations use cuBLAS/cuSPARSE. The principal charts target batch size 1 and normalize every device to dense CPU time or energy. A green bar at 210× is therefore not a 210× gain from pruning on the same GPU. Same-device gains require the dense/pruned pair.

Appendix A is essential to interpretation. Timing averages 4,096 input examples, excludes GPU allocation/copy time, and gives both batches 1 and 64. Sparse matrix–vector multiplication can win at batch 1; sparse matrix–matrix multiplication often loses the dense library's locality and throughput advantage at batch 64. Power is whole AP/SoC plus DRAM; Tegra values apply explicit conversion/regulator/peripheral assumptions. Energy is power multiplied by layer time. The paper does not establish end-to-end application speed or modern-device efficiency.

## Figure semantics, density and typography

Figures 2 and 3 make the representation concrete: a real index sequence, filler-zero position, weight matrix, cluster indices, codebook, gradient grouping and centroid update. Their color is semantic because it persists across those corresponding objects. Rounded process boxes alone in Figure 1 are an ordinary pipeline, not an example of scientific hand drawing. Neither scene icons nor artificially rough contours would clarify the numerical operation.

Figure 4 is particularly useful for reproduction because the full two-panel figure connects a distribution with an operation. The left CDF and overlaid scaled PDF explain three sets of 13 initialization locations; red orthogonal construction lines show how density quantiles map onto weight values. The three marker rows below zero are categorical strips, not negative cumulative probabilities. The right panel preserves a bimodal weight histogram/density silhouette and compares 16 initial versus 16 learned codebook locations. Its centroid rows below zero likewise encode membership only. The left red PDF is displayed on the CDF's vertical frame with a separate, unspecified amplitude scaling. It must not be read as a normalized probability density in those y units. The right vertical scale is explicitly the paper's density scale; it is not interchangeable with the left overlay.

The source uses a compact two-column arrangement, small sans-serif plot labels against a serif manuscript, and legends inside unused upper-right areas. Quantitative line detail carries evidence, so smooth vector traces are appropriate. TeX should own axis titles, numeric ticks, captions, bit widths and formulas. Distribution paths and centroid coordinates belong to editable data/geometry. Matching the original panel widths and marker-strip allocation preserves density; making a large card for each concept would dissolve the visible relationship between CDF inversion and centroid placement.

The wider performance figures use seven categories, six related bars per category and a log scale. Their density is meaningful but same-platform pairs need grouping and redundant light/dark or hatch cues for grayscale. A universal large font or empty-margin recipe would sacrifice this comparison. Tables 2–5 carry layerwise detail that cannot be compressed into a single decorative summary badge.

## Specific discrepancies and reusable decisions

The Figure 7 prose says the left plot is convolutional and the middle plot fully connected; the actual panel labels show FC on the left and Conv in the middle. Use the visible labels when identifying data and disclose the source inconsistency in analysis. Figure 2's prose calls 8 the largest 3-bit unsigned value; ordinary 3-bit values are 0–7. Its illustration uses a gap of 8 that triggers a filler zero. This mechanism is clear without repeating the erroneous maximum-value wording. Table 2's total Huffman weight-bits entry is 5.1 although its three layer entries are 4.4, 4.4 and 4.3; do not synthesize an unreported weighted average to silently replace the printed total.

Transferable design rules from this paper are concrete. Keep the same semantic color from weight to index to gradient group when depicting sharing. Put negative-position categorical marker strips outside the quantitative interpretation and explain them in the caption. Preserve both sides of a distribution–operator figure, because the codebook points alone do not explain why quantile and linear placement differ. Name the normalization reference beside a cross-device speed chart. Keep batch-1 and batch-64 evidence separate. Carry sparse-index and codebook overhead into compression comparisons. Use full formulas in manuscript TeX and concise symbol/operation labels in the figure. These are observations and design inferences from the displayed paper; the storage and timing findings above are the authors' experimental results.

Primary fixed-version source: https://arxiv.org/abs/1510.00149v5. Source and render hashes, exact page coverage, and font spans are recorded with this analysis. Reproduction candidate Q36 uses the complete original Figure 4, not a table converted into a different scientific task.

## Every figure and table

### Figure 1 — main, PDF page 2

Three rounded dashed groups encode pruning, quantization and Huffman stages. Retraining loops sit inside the first two groups. Compression factors are cumulative and include sparse metadata; the same-accuracy arrows concern the measured networks. This is a conventional process diagram, with no literal hand-drawn objects.

### Figure 2 — main, PDF page 3

The index/difference/value rows expose sparse storage directly. A filler zero at index 12 handles a long gap before the next nonzero at 15. The printed phrase about the largest 3-bit value is incorrect; the diagram demonstrates the overflow mechanism rather than a new integer representation.

### Figure 3 — main, PDF page 3

All 16 weight cells map to a four-entry codebook; matching colored gradient cells are regrouped and summed before the centroid update. Color correspondence is the causal structure. The lower four grouped rows have different lengths because cluster populations differ; a uniform decorative grid would erase that information.

### Figure 4 — main, PDF page 4

Complete paired distribution figure: left CDF, scaled PDF, 13 quantile-construction pairs and three sets of 13 initialization points; right a bimodal distribution with 16 linear and 16 learned codebook points. Below-zero point rows are categorical, not negative probabilities or densities. Full original vector geometry is available for exact extraction.

### Figure 5 — main, PDF page 5

Two count histograms show weight-code indices and sparse-location differences for AlexNet’s last FC layer. Bimodal weights and strongly right-skewed index differences motivate variable-length Huffman codes. Different vertical scales and semantic x variables require separate panels; similar blue bars do not make the measurements interchangeable.

### Figure 6 — main, PDF page 8

Accuracy change versus remaining model-size fraction compares joint pruning/quantization, each alone, and SVD. Zero means the reference accuracy. Joint compression reaches roughly 3% size before the sharp fall. Curves below the visible lower limit must remain clipped, not converted to zero accuracy.

### Figure 7 — main, PDF page 8

Three four-series bit-width plots retain top-1/top-5 and pruned/unpruned distinctions. Actual labels order FC, Conv, all layers, contrary to the nearby left/middle prose. FC withstands lower precision than Conv. Dashed/solid mapping is an essential redundant cue, with no replicate intervals shown.

### Figure 8 — main, PDF page 8

Two panels give top-1 and top-5 accuracy for uniform, density and random centroid initialization across 2–8 bits. Uniform generally leads, with the reported 3-bit exception. The low y cutoffs enlarge fine differences; these axes are accuracy, unlike Figure 6’s accuracy change.

### Figure 9 — main, PDF page 9

One complete six-series grouped log-bar figure spans six FC layers and a geometric mean. All speedups reference dense CPU, while within-device gains require paired bars. It measures pruned, unquantized layers at batch 1; huge green GPU bars do not report equally huge same-GPU pruning gains.

### Figure 10 — main, PDF page 9

Matching grouped log-bar layout measures normalized energy efficiency, not watts. CPU dense is the reference for every group. A mobile GPU can have low absolute power yet long execution, so energy combines Appendix A’s time and power; performance and energy rankings differ.

### Figure 11 — main, PDF page 10

Four pies separate weight, sparse index and codebook storage: codebook is 0.1% for AlexNet/VGG, 1.5% for LeNet-300-100 and 5.2% for LeNet-5. Approximately half the footprint is index metadata. The source’s gradient shading is cosmetic; numeric sectors and stable ordering carry the evidence.

### Table 1 — main, PDF page 6

Eight model rows pair reference/compressed error and storage for two MNIST and two ImageNet networks. Compression is a storage ratio, with KB for LeNet and MB for ImageNet. The VGG errors improve slightly, so “no loss” does not mean identical printed values.

### Table 2 — main, PDF page 6

LeNet-300-100’s three layers separate surviving-weight fractions, symbol bits, index bits and final stored fraction. The total 5.1 Huffman weight-bit entry is inconsistent with listed layer values 4.4/4.4/4.3; preserve the source rather than calculate a replacement. Final 2.49% corresponds to approximately 40×.

### Table 3 — main, PDF page 6

LeNet-5 distinguishes two convolutional and two FC layers. The tiny conv1 retains 66% weights and compresses less than the large FC layer. Whole-model 2.55% is an aggregated storage fraction, not the arithmetic mean of the four layer percentages.

### Table 4 — main, PDF page 7

AlexNet layerwise breakdown uses 8-bit Conv and 5-bit FC symbols before Huffman, with 4-bit sparse indices. Final FC6/7 fractions are 2.39/2.46%, while conv1 is 20.53%. The total 2.88% includes bookkeeping and supports the 35× headline.

### Table 5 — main, PDF page 7

VGG-16’s 13 Conv and three FC rows show very different parameter masses and compression factors. FC6 has 103 million weights and a 1.10% final fraction. Whole-model 2.05% supports 49×; dropping the sparse-index columns would overstate savings.

### Table 6 — main, PDF page 10

32/32, 8/5, 8/4 and 4/2 Conv/FC bit configurations distinguish no-loss, almost-no-loss and aggressive quantization. The 4/2 row worsens top-1 by 1.99 and top-5 by 2.60 percentage points. Bit-width pairs must remain attached to both layer types.

### Table 7 — main, PDF page 11

AlexNet comparison combines accuracy, storage and compression for eight approaches. Missing top-5 results are dashes, not zeros. Accuracy and representational scope vary across earlier methods; the row ordering highlights cumulative P, P+Q and P+Q+H without a universal ranking claim.

### Table 8 — main, PDF page 14

Twelve device/density/batch rows by six layers report microseconds averaged over 4,096 examples. Dense/sparse routines differ, with batch 1 using matrix–vector and batch 64 matrix–matrix operations. GPU allocation and copy time are excluded. These raw values explain why the batch-1 headline does not transfer to batching.

### Table 9 — main, PDF page 14

The analogous power table reports watts, with repeated computations for stable readings. CPU sparse power is roughly half dense; GPU sparse power can be higher. Tegra measurements are scaled to AP+DRAM. Energy conclusions require multiplying these entries by corresponding Table 8 times, not directly plotting the watt ratios.
