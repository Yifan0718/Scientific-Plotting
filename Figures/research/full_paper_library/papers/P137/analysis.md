# P137 — Searching for MobileNetV3

## Source and coverage

Andrew Howard, Mark Sandler, Grace Chu, Liang-Chieh Chen, Bo Chen, Mingxing Tan, Weijun Wang, Yukun Zhu, Ruoming Pang, Vijay Vasudevan, Quoc V. Le and Hartwig Adam, Searching for MobileNetV3, ICCV 2019, pages 1314–1324, DOI10.1109/ICCV.2019.00140. The fixed source is the11-page CVF accepted-paper PDF. All pages, including the three-page reference section, were read. All10figures and8tables were actually displayed; the two-panel Figure1, sequential Figure9 and complete segmentation Figure10 were additionally enlarged. This source is distinct from the later arXivv5 revision, whose headline accuracy/latency claims differ. The later revision was not silently substituted for the frozen CVF paper.

## What is searched and what is designed

MobileNetV3 combines block-level platform-aware NAS, layer-level NetAdapt and manual changes outside the original search space. Large uses MnasNet-A1 as its initial architecture; Small runs a new search with a stronger latency penalty exponent(-0.15instead of-0.07). NetAdapt proposes reductions of expansion widths or groups of bottleneck widths that must remain compatible with residual connections. Each candidate is briefly fine-tuned for10,000steps; the final chosen architecture is retrained from scratch. The minimum latency decrease per iteration is1%of the seed-model latency. The stated selection formula maximizes accuracy change divided by absolute latency change. It is a discrete slope criterion, not a global proof of a Pareto optimum.

The inverted residual block has narrow input/output bottlenecks, an expanded intermediate feature representation, depthwise spatial filtering and linear projection. Squeeze-and-excitation is applied after depthwise filtering in the expanded representation. Its bottleneck is set to one quarter of the expansion width, rather than a fraction of the narrow bottleneck. Tables1and2 specify exactly where SE, ReLU and hard-swish occur; a generic block diagram alone is insufficient to recreate either complete network.

Manual changes move the expensive final expansion after global pooling, so the high-dimensional feature transform operates at1x1rather than7x7spatial resolution. This allows earlier projection/filtering layers in the final block to be removed. The first convolution is reduced from32to16filters with hard-swish. These are structural changes to computation, not merely channel pruning under the original search procedure. The paper reports approximately7msand30MAdds saved by the efficient last stage, and a further2ms/10MAdds in the first layer, for its measured setting.

Hard-sigmoid is ReLU6(x+3)/6 and hard-swish is x*ReLU6(x+3)/6. ReLU6 supplies clipping at0and6; the multiplication by x must remain explicit in the latter. The piecewise implementation reduces memory traffic and has different latency from a naive composition. The main block nonlinearities use hard-swish in later portions of the network, with the exact layout supplied in the tables. The first convolution also uses hard-swish, so a loose statement that it appears only in the second half would miss an explicit table entry.

## Experiments and measurement semantics

Classification uses ImageNet and synchronous RMSProp training on a4x4TPU pod, momentum0.9, initial rate0.1and global batch4,096. The fixed text states a decay rate0.01every3epochs and dropout0.8without spelling out the multiplier/keep-probability conventions; this reading records the text rather than choosing an implementation interpretation. L2weight decay is1e-5, the parameter moving average uses0.9999and BN moving averages use0.99. No trial-count-based uncertainty is reported for the plotted frontier, so adding error bars would require new evidence.

Latency measurements use TFLite on one large CPU core of Pixel phones, with batch one. Floating-point and quantized tables are separate. MAdds are computational counts and can compare models aimed at different runtimes; they are not a universal conversion to milliseconds. Resolution and width multipliers also define different design families: changing input resolution can improve the classification tradeoff, but it may not be a free choice for dense prediction. Figure7 explicitly compares both controls instead of joining all points into one unnamed line.

Table3gives Large1.0at75.2%with219MAdds/5.4Mparameters and Pixel1latency51ms, while Small1.0is67.4%and15.8ms. Figure1prints67.5for a Small point and its latency frontier is not numerically identical to the later tabulated optimized-runtime comparison. Table5uses51.4msfor Large1.0and57.5mswithout optimized hard-swish. These are source-specific displayed values and must not be silently pooled into one supposedly exact measurement. Table5also prints a-0.3point delta for75.0relative to75.2, whereas the visible rounded values differ by0.2; a derived delta should use explicit displayed values or preserve the original annotation with a discrepancy note.

Object detection attaches SSDLite to stride16and32feature layers. For Large, C4is the expansion of bottleneck13; for Small it is bottleneck9. Halving channels between C4andC5helps transfer because the final classification features were designed for1,000classes, whereas COCOhas90. Table6separates variants with this change using a dagger. It reports mAP, runtime, parameters and MAdds without uncertainty. The channel change must remain a condition label, not be absorbed into the name of every V3baseline.

Semantic segmentation uses fine Cityscapes annotations, training from scratch without ImageNet pretraining, and single-scale evaluation. LR-ASPP uses a large-stride average-pooling branch to gate projected high-level features, then combines upsampled predictions with a low-level skip. The diagram has multiplication at the feature gate and addition at the final prediction merge. Output stride16uses atrous convolution in the last backbone block; stride32does not. Tables7and8distinguish validation/test, full/half input resolution, feature channels and segmentation head. Claims of being faster in terms of MAdds are operation-count comparisons; the measured CPU columns provide the actual runtime evidence.

## Selected original figure and exact information

Q35reproduces all of Figure9, the six-point sequential development path. It includes MnasNet, SE/4, naive hard-swish, optimized hard-swish, NetAdapt and the compact model, plus all five directional connections. The progression includes both accuracy improvements and intentional accuracy-for-latency exchanges. It is not six independent ablations from one fixed baseline and is not a fitted Pareto envelope. The arrow order is scientifically necessary.

The marker positions are exact PDFvector evidence, while nearby labels round accuracy to one decimal. In particular the SE/4marker is about75.45with a75.5label, and the compact marker about75.15with a75.2label. The reconstruction retains both the exact graphical coordinates and the separately printed labels. It does not snap the markers to their rounded annotations. The first two stages have the same measured horizontal position; the optimized hard-swish step moves left at constant plotted accuracy. Those relationships should survive grayscale and native-size viewing.

## Typography, semantic objects and density

The source quantitatives include Type3outlined text identified as Unnamed-T3, with Figure9ticks around4.68bpand labels around5.62bp. The segmentation mechanism uses much smaller DejaVuSans labels around2.29–3.44bp, while article text is NimbusRoman around9.96bp. The per-page font inventory records those actual source identities. Reproduction lettering is native TeX using the shared manuscript profile, rather than reusing outlined source glyphs. Increasing local line breaks and retaining direct labels can make the scientific content legible while preserving the original wide compact aspect.

Figures3–5and10contain feature-map slabs, operator boxes, residual paths and gating symbols. They are engineered mechanism diagrams, not hand-drawn illustration exemplars. Their semantic objects encode tensor scale/channel count and computational sequence. Any illustrative restyling must preserve the narrow/expanded distinction, operation placement, branching and the multiplication/addition difference. Decorative pictograms would add no evidence here. The spatial geometry of the slabs is explanatory, but exact channels and resolutions should remain editable TeX labels.

Transferable decisions follow directly from the study. Bind latency claims to device, runtime, precision, thread count and batch size. Keep width, input resolution and software-kernel optimization as named factors instead of mixing them into a single curve. Use arrows on a sequence of design stages, and do not infer intermediate experiments from the connecting segments. Preserve rounded annotations independently of precise marker coordinates. Keep tiny dense architecture specifications in tables and use the mechanism figure for the operations and paths that the table cannot express. Use local text reflow rather than adding vacant canvas around a small figure.

## Every figure and table

### Figure 1 — main, PDF page 1

Two latency–accuracy panels separate small and large mobile regimes, with different x/y ranges. All models use224resolution and one large Pixel1core under TFLite. Method identity uses marker shape as well as color. The Small67.5annotation differs from Table3Small1.0=67.4; the source versions/measurement presentations should not be conflated.

### Figure 2 — main, PDF page 1

A log-MAdds bubble plot spans ten model families and visually varies marker area with model size. This compares architectures intended for different hardware/software, whereas Figure1uses measured latency on one runtime. The bubble-size concept is in the title but lacks a numerical size key, so exact parameter counts require tables rather than guessing from area.

### Figure 3 — main, PDF page 3

An inverted residual illustration shows narrow bottlenecks, internal expansion, depthwise filtering and projection. The skip connects the narrow endpoints. Slab thickness conveys channel expansion, while red spatial windows indicate convolution/filtering. It is a tensor mechanism diagram, not evidence that sketch texture improves comprehension.

### Figure 4 — main, PDF page 3

The V3block adds a pooled SEbranch after depthwise filtering in the expanded representation. FC/ReLUand FC/hard-sigmoid produce a channel gate that multiplies features before projection. The residual shortcut remains separate from this multiplication. Operator order and branch identity are the useful transferable content.

### Figure 5 — main, PDF page 4

A before/after pair moves expansion after average pooling and removes three expensive late-stage layers. Channel counts160,960,320,1280and1000and BN/nonlinearity placement distinguish the actual pipelines. The two boxes have unequal numbers of operations by design; forcing symmetric node counts would erase the improvement.

### Figure 6 — main, PDF page 5

Two function plots compare sigmoid/hard-sigmoid and swish/hard-swish. The second contains the small negative region and the positive linear tail. These are analytic functions, not measured accuracy curves, and the two x ranges differ. Formula labels must retain the x multiplication in hard-swish.

### Table 1 — main, PDF page 5

The Large architecture lists every input resolution, expansion width, output width, SEflag, nonlinearity and stride. Last-stage NBNflags omit batch normalization after pooling. Exact channel/stride rows constrain Figure5and prevent a generic network sketch from being treated as a full architecture specification.

### Table 2 — main, PDF page 5

The Small architecture uses a different bottleneck sequence and SEpattern rather than merely scaling Large. The first convolution and selected later blocks use hard-swish, while some early blocks use ReLU. The final convolution/SEflag and1280-dimensional head are explicit in this fixed table and should not be replaced from a later implementation.

### Table 3 — main, PDF page 6

Nine floating-point model rows report top1, MAdds, parameters and Pixel1/2/3runtime. Faster hardware does not preserve identical relative speed factors. Large0.75and Small0.75are named configurations, and the runtime is batch-one/single-large-core. A rounded51msrow is distinct from Table5’s51.4msablation.

### Table 4 — main, PDF page 6

Four quantized configurations report accuracy and three-device latency. Accuracy differs from the floating-point table and the devices reorder some timing relationships. Quantization is a separate condition, so its values cannot replace the float frontier without changing the task.

### Figure 7 — main, PDF page 6

Six connected families distinguish V3Large, V3Small and V2under multiplier versus resolution changes. Direct labels mark1.0/224anchors. The resolution sweep has96–256inputs, while width sweeps hold224fixed. A single best envelope would conceal these controls and their dense-task applicability.

### Table 5 — main, PDF page 6

The four nonlinearity rows separate optimized and unoptimized hard-swish runtimes. Inserting hard-swish earlier has a larger naive-runtime penalty. The printed75.0(-0.3%)delta is inconsistent with the75.2baseline at shown precision; the actual values and source annotation must remain distinguished.

### Figure 8 — main, PDF page 7

Two matched panels compare optimized and naive hard-swish execution. A width-multiplier frontier and three activation-placement alternatives appear in each. Moving the same architecture horizontally between panels isolates runtime implementation; ylabels/accuracy stay fixed. The middle-network choice is supported under both implementations, with different tradeoff distances.

### Figure 9 — main, PDF page 7

Six labeled points and five arrows trace the actual development sequence. SEand hard-swish raise accuracy, kernel optimization reduces latency, and NetAdapt/compact redesign exchange some accuracy for lower cost. Exact marker coordinates differ slightly from rounded labels, notably75.45→75.5and75.15→75.2. Q35retains the entire sequence.

### Table 6 — main, PDF page 7

Eleven SSDLitebackbone rows compare COCOmAP, latency, parameters and MAdds. Dagger marks halved channels between C4andC5. V3Small’s reduced-channel model is a distinct condition, and classification accuracy is not the ymetric here. No trial-based error bars are supplied.

### Figure 10 — main, PDF page 7

LR-ASPPcombines stride16high-level features with a49x49pool/stride16x20gating branch and a low-level skip. The high-level gate uses multiplication; final19-class prediction fusion uses addition. Bilinear upsampling,128channel projections and19channel outputs were checked in an enlarged complete view. All feature/operation paths must survive a redraw.

### Table 7 — main, PDF page 8

Eleven Cityscapesvalidation rows vary backbone, last-block channel halving, head type and head width. Full/halfresolution CPUtimings are separate columns, while the presented MAddscolumn is full-resolution. Rows8and11are selected candidates. A visual comparison must not pair one row’shalf-resolution latency with an unlabeled full-resolution condition.

### Table 8 — main, PDF page 8

Cityscapestestresults separate outputstride16/32, full/halfMAdds and full/halfCPUtiming. ESPNet/CCC2rows provide half-resolution operation counts but no measured CPUentries. Missing runtime values should remain missing; operation-count ratios cannot be renamed measured speedups.
