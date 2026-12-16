# P141 — Focal Loss for Dense Object Detection

## Complete source scope

The nine-page ICCV 2017 proceedings paper was read in full, including all references. The official author arXiv version1708.02002v2 supplies the online Appendix A and B on page9 and the updated references on page10. Those two pages were losslessly extracted into a separate reading PDF and both were read; the appendix's three figures and one table were displayed. This is one paper, with7distinct figures and3tables in total. The arXiv main-text revisions are not used as a second paper or silently substituted for the fixed ICCV measurements. Exact source hashes and extraction metadata distinguish the two files.

## Method, architecture and evidence

The scientific problem is the extreme foreground/background imbalance of dense one-stage detection, where roughly100,000anchors per image contain few positives. Focal loss multiplies binary cross entropy by(1−p_t)^γ, where p_t is the predicted probability of the ground-truth class. γ=0 recovers cross entropy; increasing γ downweights easy examples. α_t separately balances positive and negative classes. It does not play the same role as γ. The γ=.5,1,2,5curves in Figure1 omit α_t to show the focusing effect; the detector experiments use the α-balanced loss. At p_t=.9 andγ=2 the loss is100times smaller than unweighted CE, a mathematical ratio rather than a measured inference-speed gain.

RetinaNet combines a ResNet backbone, top-down/lateral FPN and two independent task heads. Pyramid P3–P7 has256channels; P3–P5 use lateral/top-down features, P6 is a stride2convolution on C5, and P7 is a ReLU and stride2convolution on P6. Three aspect ratios times three sub-octave sizes give nine anchors per location. Classification has four3×3conv/ReLUlayers plus a3×3KAoutput and independent sigmoids; the box head has the same hidden structure but4Alinear outputs and separate weights. Head parameters are shared across pyramid levels, not between classification and regression. The actual figure draws the representative P3–P5portion and opens a shared head in a dashed zoom; it is not an exhaustive five-pyramid-level tensor diagram.

Positive anchors have IoU≥.5; those below.4are background, and the intermediate interval is ignored. Box loss is only defined for assigned positives. Classification focal loss is summed over anchors and normalized by the number assigned to a ground-truth box, not by all anchors. The classifier priorπ=.01is implemented by final bias−log((1−π)/π). This changes initialization, not the loss equation. It makes even CE train stably, which matters to the ablation baseline. NMS.5and inference confidence.05are different thresholds from the training IoU thresholds.

The main ablations train on115,000COCOtrainval35k images and evaluate on5,000minival images. Default is ResNet50FPN at600pixels,γ=2,α=.25and nine anchors. Training uses8GPUs,16images/minibatch,90kiterations, initialrate.01with drops at60k/80k. The RetinaNet101row in Table1d and the public test-dev accuracy/speed rows are deliberately distinct protocols. Table2's39.1AP includes scale jitter and1.5times longer training; it is not the37.8APbaseline plotted in Figure2. The39.1−33.2=5.9AP and39.1−36.8=2.3AP gaps are percentage-point-style AP differences, not relative percentages.

Figure4 evaluates one already-trained ResNet101-600model (trained withγ=2) and recalculates losses at multipleγvalues on approximately10million negative and100,000positive windows. Positives and negatives are normalized separately to total loss1and sorted from lowest to highest loss. Its xaxis is the fraction of examples; yis cumulative loss contribution. It is not the empirical CDF of probability values, not multiple separately trained models, and not a class-frequency histogram. This distinction explains the dramatic rise in the rightmost negative tail.

## Appendix and source checks

Appendix A defines x_t=yx, p_t=σ(x_t), p*_t=σ(γx_t+β), and FL*=−log(p*_t)/γ. FL*is a different family, not focal loss with a renamed α. Selected settings(γ,β)=(2,1)and(4,0)give33.8and33.9AP, compared to34.0forFLand31.1forCE. Figure7uses a stronger blue line for settings converging above33.5AP and thin gray lines for the others. The continuous curves are loss functions; their colors encode the result of separate detector training. Exact tested parameter values for every line are not printed, so one must not invent a complete numeric sweep from the color pattern.

Appendix B derives gradients with respect to the raw logit x. The displayed negative gradient curves correspond to the positive-class case, or equivalently the derivative with respect to signed margin x_t. For negative y the d/dxsign changes. Focal loss's gradient dips below−1before approaching zero; its derivative is not simply the CE derivative multiplied by(1−p_t)^γ because differentiating the modulator contributes another term. This rules out a common incorrect analytic redraw.

There is a small source discrepancy relevant to Figure2: its inset lists RetinaNet50-500at73ms, whereas Table1e prints72ms. Preserve the chosen fixed-figure value and record the discrepancy; do not mix those numbers without explanation. R-FCN's85mstime is marked extrapolated in the original inset. YOLOv2is included in the inset table but outside the plotted AP range. These are concrete encoding metadata that fit in a concise key or table note, not generic defensive prose. The Appendix reference update adds Detectron and ResNeXt sources; those citations do not retroactively alter the ICCV table.

## Composition, typography and truthful emphasis

The first page uses two compact, complementary figures: an analytic mechanism on the left and an empirical speed–AP envelope on the right. Figure1makes the loss shape and easy-example region visible. Figure2gives the authors' method larger colored circle/diamond markers and muted boxed baseline letters, a strong and truthful focal hierarchy. It includes a small numeric comparison table in unused coordinate space. Those choices demonstrate visual emphasis without removing competing results or distorting axes. A gain arrow should name the matched quantity: a loss ratio in Figure1, an APgap or measured milliseconds in Figure2.

Figure3uses perspective feature planes to encode multiscale tensors and an enlarged head inset with explicitKAversus4Achannels. The mountain photograph is an input example; the whole figure is an accurate architecture diagram, not a semantic hand-drawn comic. Green FPN planes and orange/purple head planes have stable roles. Connections, addition signs and weight-sharing distinctions are functional. TeX should own tensor dimensions, operation labels and the full loss equations. The figure need not repeat all derivation text already in the manuscript.

The original plots use small sans-serif labels alongside Times-like body text, with mathematics in a serif math face. Native TeX typography should match the selected manuscript family, retaining concise γlabels and panel keys. A five-hue analytic sweep is better supported by ordered luminance/line-style differences than a rainbow. The original scientific coordinate space is compact: legends sit above/right of the loss curves, and the CDF pair shares size and ticks. Removing outer page whitespace is appropriate; squeezing the near-zero negative-loss tail until invisible would destroy the mechanism.

Reproduction Q39 selects the complete original Figure1 and regenerates all five curves from the defined equation, with no synthetic experimental values. The main formula is typeset in the accompanying body; chart labels retain p_t andγ. The selectedγ=2curve and the100×loss-reduction anchor have explicit mathematical support. Its exact formula, near-zero endpoint handling and whole-figure source crop are auditable.

Primary proceedings PDF: https://openaccess.thecvf.com/content_ICCV_2017/papers/Lin_Focal_Loss_for_ICCV_2017_paper.pdf . Official appendix: https://arxiv.org/abs/1708.02002v2 .

## Every figure and table

### Figure 1 — main, PDF page 1

Five analytic loss curves on p_t∈(0,1],γ=0,.5,1,2,5,with ydisplay0–5. A brace marks easy examples and the source includes CE/FLformulas. The curves diverge as p_t→0; clipping at the upper viewport is intentional, not a finite loss atp=0. The mechanism concerns unweighted FL; α-balanced detector training is defined separately.

### Figure 2 — main, PDF page 1

Complete Pareto-style figure contains ten RetinaNet points across two backbones/five resolutions, six plotted competing detectorsB–G, a10rowinsettable including unplottedYOLOv2, and explicit extrapolated-time metadata. Larger coloredcircle/diamondmarkers emphasizeRetinaNet. ResNet50-500has73msin the inset versus72in Table1e; keep source choice pinned. The best39.1APextended-training model is absent from this curve.

### Figure 3 — main, PDF page 5

Four labeled conceptual parts showResNet,FPN,classhead,boxhead, with representative pyramid levels and one expanded head. The ×4markers denote repeated conv/ReLUsequences. KAindependent classification scores and4Aclass-agnostic offsets must remain distinct. Head weights are shared across scales and separated between tasks; the dashed enlargement boundary does not represent another learned network.

### Figure 4 — main, PDF page 7

Two matched cumulative normalized-loss panels separate foreground and background. Fourγvalues are recomputed on the same convergedγ=2model, normalized separately. The strong right-tail concentration of negative loss is the central evidence; positives change much less. Lines are not confidence bands, and the panels cannot be merged into a single class-imbalanced total without changing the question.

### Table 1 — main, PDF page 6

Five subtables form one whole table: (a)α-balancedCEsweep; (b)γsweepwith independently optimizedα; (c)anchor scales/aspects; (d)OHEM versusFL onResNet101; (e)tenbackbone/resolutiontest-devrowswithms. BestCE31.1versusFL34.0is+2.9AP; bestOHEM32.8versusFL36.0is+3.2AP. Subtableehas test-dev while most other entries useminival. All zeros,.1APfailuresandn/aentriesretain their meanings.

### Table 2 — main, PDF page 8

Eight one-/two-stage methods report six COCOAPmetrics and backbone identity. RetinaNet39.1usesjitterand1.5×training; it wins overallAPbut the large-objectAPmaximum52.1belongs toFasterRCNN-TDM. Bold maxima are column-specific, including the59.1AP50tie. This supports a strongoverallclaim without falsely marking every metric as best.

### Figure 5 — appendix, PDF page 1

Four analytic losses as a function of signed logit x_t: CE,FLγ2,FL*(2,1),FL*(4,0). Signed marginx_t=0separatesincorrect/correctclassification; this xaxis is not p_tfromFigure1. All share asymptotically linear behavior for hard negatives and reduced loss for positive margins.

### Figure 6 — appendix, PDF page 1

Derivative comparison preserves the FLdip below−1and thesteeperFL*transitions. The raw-logit derivative includes y; the shown negative curves requirey=+1or signed-margin differentiation. The interval−10to10differs from thelossplot−5to5. A redraw must analytically differentiate the whole modulated loss.

### Figure 7 — appendix, PDF page 1

ManyFL*loss curves use blue/thickerstrokes for trainedAP>33.5andgray/thinnerforAP<33.5. The line shape isanalytic, thecategorycomes fromexperiments. Lack of a completeγ/βtable preventsinventing exactparameterlabels. The restrainedblue/grayfocus is a useful visual-emphasis model.

### Table 3 — appendix, PDF page 1

Four selected loss settings reportAP/AP50/AP75. FL34.0,FL*(2,1)33.8andFL*(4,0)33.9areclose, all aboveCE31.1. α=.25is used in the describedFL*sweep. Dashes for inapplicableγ/βare notzero. The table supplies empirical support for the analyticvariantfigures.
