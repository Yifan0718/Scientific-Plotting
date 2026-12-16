# P142 — Densely Connected Convolutional Networks

## Complete reading scope and fixed sources

The complete nine-page CVPR 2017 proceedings paper, pages 4700–4708, was read, including the complete reference list. Every numbered figure and table was displayed on its full source page. The publisher entry supplies the proceedings PDF and no separate formal supplement. The authors' DenseNet repository was also read to check implementation variants and availability of published models. Its later memory-efficient implementation report is a separate work; it is not silently treated as an appendix of this paper. The inventory is five figures and three tables.

Primary paper: https://openaccess.thecvf.com/content_cvpr_2017/html/Huang_Densely_Connected_Convolutional_CVPR_2017_paper.html . Author implementation: https://github.com/liuzhuang13/DenseNet . The original proceedings PDF is pinned by SHA256 in the reading record. The repository's current README contains some model errors that differ from the proceedings table, so those figures are not merged into a single fictitious experiment.

## Scientific mechanism and architecture

The defining operation is feature concatenation. Within a dense block, layer l receives the concatenation of all preceding feature maps, including the block input: x_l = H_l([x_0, ..., x_(l−1)]). This differs from the addition in a residual block. A layer contributes k newly computed feature maps, where k is the growth rate; its input has k_0 + k(l−1) channels. Thus the block's accumulated representation grows while each layer can remain narrow. The L(L+1)/2 connectivity count includes connections from the block input. It is not the number of convolution parameters.

The standard composite function is batch normalization, ReLU and a 3×3 convolution. DenseNet-B inserts a 1×1 bottleneck producing 4k channels before the 3×3 convolution, with the corresponding normalization and nonlinearity. DenseNet-C compresses transition output channels to floor(theta × m), with theta = 0.5 in the experiments. DenseNet-BC combines both. Transition layers use batch normalization, a 1×1 convolution and 2×2 average pooling. Concatenation occurs within equal-resolution blocks; transitions change both resolution and channel count.

CIFAR/SVHN networks have three equal-length dense blocks at 32×32, 16×16 and 8×8. The initial convolution produces 16 channels for the basic form and 2k channels for the BC form. ImageNet models have four dense blocks, starting with a 7×7 stride-two convolution and a 3×3 stride-two max pool. Table 1 specifies block repetition counts [6, 12, 24, 16], [6, 12, 32, 32], [6, 12, 48, 32] and [6, 12, 36, 24] for the 121-, 169-, 201- and 161-layer models. The first three use k = 32, whereas the 161-layer model uses k = 48. Consequently the 161-layer model is wider and more expensive than the 201-layer model; numerical depth alone is not an ordering of model cost. Global average pooling and a 1000-way classifier complete the ImageNet network.

The repository defaults to the BC configuration, with bottlenecks enabled and reduction 0.5. Reproducing the basic paper configuration requires explicitly disabling bottlenecks and setting reduction to 1. These flags are architectural changes, not cosmetic renderer options. The original implementation uses Torch; later PyTorch and memory-efficient variants must be identified separately when obtaining assets or experimental data.

## Experiments, units and comparison context

For CIFAR the authors use a 45,000/5,000 training/validation split for model selection, then train final models on all 50,000 training examples. The SVHN experiments use the training set and 531,131 extra examples, with 6,000 validation examples used to select the model. CIFAR test error is evaluated at the end of training; SVHN uses the checkpoint with the lowest validation error. Those selection protocols are different and should not disappear from a comparative table's source metadata.

Training uses SGD with Nesterov momentum 0.9, weight decay 10^−4, He initialization and no dampening. CIFAR runs for 300 epochs and SVHN for 40, with batch size 64 and initial learning rate 0.1, reduced at half and three quarters of training. Without data augmentation, dropout 0.2 is applied after each convolution except the first. ImageNet uses batch size 256 and 90 epochs, with reductions at epochs 30 and 60. The larger 161-layer network uses batch size 128 and 100 epochs, with a third reduction at epoch 90. The source explicitly says test errors were evaluated only once: the displayed values are not repeated-run means, and neither confidence intervals nor synthetic replicates may be added.

Table 2 separates C10/C100 without augmentation from C10+/C100+ with augmentation and from SVHN. Its bold numbers identify results exceeding prior competing results; blue identifies the overall best. This is a ranking convention, not a significance test. DenseNet-BC with depth 100, growth 12 and 0.8 million parameters gives 4.51% and 22.27% errors on C10+ and C100+, compared with 4.62% and 22.71% for the 10.2-million-parameter 1001-layer pre-activation ResNet. The approximately 90% parameter reduction in that table is a different matched comparison from the approximately threefold reduction illustrated by the middle panel of Figure 4. These anchors must not be transferred between figures.

The source discusses a slight counterexample to monotonic scaling: increasing basic DenseNet growth from 12 to 24 can change unaugmented C10 error from 5.77% to 5.83%. It also notes that a deeper 250-layer model does not improve the best SVHN result. These are observations for scientific planning; they do not require a generic disclaimer in the figure caption. A caption can state the matched supported efficiency advantage directly without claiming universal improvement across every setting.

Table 3 prints single-crop errors, with ten-crop errors in parentheses. For DenseNet-121, -169, -201 and -161, the top-1 single-crop values are 25.02%, 23.80%, 22.58% and 22.33%. The corresponding top-5 values are 7.71%, 6.85%, 6.34% and 6.15%. Parentheses are evaluation protocols, not error bars. Figure 3 uses single-crop validation error and displays parameter and FLOP costs in two panels.

## Exact figure recovery and a source discrepancy

The source Figure 3 is vector artwork. Its four polylines contain four model positions each; eight model measurements are shown twice, once against parameters and once against FLOPs. All sixteen positions can be recovered from path commands and calibrated against the complete linear grids. The left source axis spans 0–8 × 10^7 parameters; the right spans 0.5–2.5 × 10^10 FLOPs. The y axis spans 21.5–27.5% error. Q40 retains both complete panels and converts the x-axis notation to millions of parameters and billions of FLOPs.

The vector positions for DenseNet-121, -169, -201 and -161 are approximately 25.035%, 23.636%, 22.542% and 22.203%. In particular, the -169 and -161 positions differ materially from Table 3's 23.80% and 22.33%. This is a source inconsistency, not extraction noise. The reproduction is pinned to the actual Figure 3 positions, with the table values retained separately for audit. Replacing the figure points with a different table or a later repository result would produce a hybrid that reproduces neither source. The original author repository has values closer to some figure points but does not establish that the checkpoints are identical.

The matched Figure 3 comparison between DenseNet-201 and ResNet-101 uses approximately 20.00 versus 44.59 million parameters. This is a 55.1% parameter reduction at comparable error: the DenseNet point is approximately 0.10 percentage points higher in error. A visible anchor can truthfully say “55% fewer parameters” while the two actual error coordinates remain visible. It must not say “higher accuracy” or “same exact error.” The source FLOP convention is preserved; FLOPs do not become measured latency.

## Figure design, typography and density

Figure 1 is a compact architecture illustration: colored perspective feature stacks make accumulated channels legible, while repeated thin routes show all-to-all access within the block. Four transformation labels are visible between x_0 and x_4. The caption calls it a five-layer dense block, counting five displayed states including the input; a redraw should preserve the actual topology rather than invent a fifth convolution. Colors identify feature origins consistently. This is standard technical architecture artwork, not hand-drawn semantic illustration.

Figure 2 combines a real horse input image, three compact dense-block thumbnails, transition operations and a final classifier. The photograph is the input data. Its presence does not turn the surrounding regular rectangles and routed arrows into a cartoon style. Figure 1 explains the local mechanism and Figure 2 provides global composition; their roles are complementary. The manuscript should own the full equations and detailed block-count table, while the diagrams retain concise operation labels and the minimum tensor dimensions needed to read connectivity.

The quantitative figures use thin axes, small direct labels, compact legends and restrained white margins. Figure 3's close side-by-side plots and matched vertical scale permit direct comparison without an empty central gulf. Its original red/blue lines use the same triangular markers. A reconstruction can strengthen the DenseNet focus with a saturated blue line and filled circles, use muted gray open triangles for ResNet, and keep all model labels. Color and marker shape then carry redundant identity, including in grayscale. An affirmative, quantitatively supported gain anchor helps the reader find the contribution without removing competitors.

Figure 4 has three dense but coherent panels. The left compares four architectural variants, the middle compares model families with a horizontal threefold parameter anchor, and the right uses a shared epoch axis with separate test-error and training-loss scales. The training loss is logarithmic and is not training error; its dotted style is part of the metric encoding. Figure 5 uses three triangular heatmaps with a shared color scale and outlined terminal columns. Its unused triangle is structurally absent connectivity, not an observed region of zero-valued weights. The original jet palette can be improved with a perceptually ordered sequential map only if its data values can be recovered exactly; recoloring a raster image without a numeric mapping is not a quantitative reconstruction.

The paper body and captions use a Times-like serif face, while source plot annotations use small sans-serif labels and architecture mathematics uses serif math. TeX-compatible font switching should preserve this hierarchy without forcing the body and all chart labels into unrelated default fonts. Letter size is specified at final manuscript width, and model labels must be checked after typesetting, not only on a large PNG. Outer page whitespace is cropped away; data-to-label separation and the narrow but sufficient inter-panel gap remain. The final output should retain the source's information density and improve label legibility rather than inflate every element into a sparse dashboard.

## Every figure and table

### Figure 1 — main, PDF page 1

The local dense block shows x_0 through x_4, four transformation labels and feature reuse through concatenation. Colored feature stacks preserve the origin of channels; repeated routes reach every later transformation. The caption calls this a five-layer block, counting the five displayed states. Perspective planes encode tensor organization; they are technical geometry rather than hand-drawn decoration. A topology audit must distinguish concatenation from residual addition and must not insert a nonexistent extra layer.

### Figure 2 — main, PDF page 3

A complete three-block DenseNet overview includes horse input, initial convolution, three internally dense block thumbnails, two convolution/pooling transitions, global pooling and a horse-class output. Equal-resolution connectivity occurs inside blocks; transitions reduce spatial resolution. The thumbnail internals need enough structure to identify repeated dense connectivity, while exact block counts belong in the architecture table. The input photograph has semantic data function and does not establish a cartoon style.

### Table 1 — main, PDF page 4

Four ImageNet DenseNet-BC architectures share a stem, four blocks, three transitions and a classifier. Repetition counts are [6,12,24,16], [6,12,32,32], [6,12,48,32] and [6,12,36,24]. The 161-layer network uses growth 48; the others use 32. Therefore model depth order is not parameter or FLOP order. Spatial resolutions and two-convolution bottleneck units must remain tied to the correct rows. The table is not a set of four independent figures.

### Table 2 — main, PDF page 5

The full benchmark table separates unaugmented and augmented CIFAR-10/100 and SVHN, with depth, growth rate and parameter count for DenseNet rows. Bold indicates a result better than prior competitors, blue the best overall, and dashes mean unreported. Error rates are one evaluation, not means with hidden intervals. The 0.8M-parameter DenseNet-BC comparison against the 10.2M ResNet supports approximately 90% fewer parameters at similar errors; this must not be confused with Figure 4’s threefold anchor.

### Table 3 — main, PDF page 6

Four ImageNet models report top-1 and top-5 error; each parenthesized value is ten-crop evaluation, not standard deviation. The single-crop top-1 sequence is 25.02, 23.80, 22.58, 22.33. DenseNet-161 is wider despite a smaller depth number. Figure 3 plots different values for some models, so the table is retained as a separate source object and is not used to overwrite the original graph coordinates.

### Figure 3 — main, PDF page 6

Two complete panels show the same four ResNets and four DenseNet-BC models against parameters and FLOPs. The common error scale is 21.5–27.5%; source x units are 10^7 and 10^10. Original vectors recover every model position exactly at published graphics precision. The graph values for DenseNet-169 and -161 differ from Table 3. Q40 preserves Figure 3’s values, labels every model, and supplies a 55% parameter-reduction anchor for DenseNet-201 versus ResNet-101 at comparable error. Both panels form one reproduction case.

### Figure 4 — main, PDF page 7

The left panel compares DenseNet, -C, -B and -BC at growth 12 on C10+; the middle compares DenseNet-BC with pre-activation ResNet and marks about threefold fewer parameters for matched performance. The right panel contains two solid test-error curves and two dotted training-loss curves for ResNet-1001 (10.2M) and DenseNet-BC-100 (0.8M). The right y axis is logarithmic training loss; it must not be relabeled training error or merged with the percentage axis. Learning-rate drops create visible transitions; a smoothing operation must not erase them.

### Figure 5 — main, PDF page 8

Three triangular heatmaps show average absolute incoming convolution weights, normalized by the number of input feature maps, for a trained DenseNet with depth 40 and growth 12 on C10+. Source layer is vertical, target layer horizontal. Black outlines identify the two transition columns and final classifier column; the top row represents each block input. Blank cells are unavailable causal connections. The weights serve as a descriptive feature-reuse proxy, not a causal intervention. The source provides a shared 0–1 color scale but no raw heatmap data; do not invent numerical cells from qualitative color impressions.
