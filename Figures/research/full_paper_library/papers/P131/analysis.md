# Guo et al. (2017): full source reading and all figure/table analysis

Read source: the complete 10-page ICML/PMLR paper and complete 4-page official supplementary PDF. Main text was read page by page from local PDF text, including definitions, equations, calibration procedures, experimental settings, conclusions and references. Every figure and table below was then actually displayed in full. This is an author study record for Q29, not independent reproduction approval.

## Argument and method, by section

**Abstract and §1 (pp. 1–2).** Accuracy and probabilistic calibration are separate properties. The opening comparison is specifically a five-layer LeNet versus a 110-layer ResNet on CIFAR-100. Its error annotations, 44.9 and 30.6, belong to those displayed models; other tables contain separately evaluated model results and should not replace these labels. The paper proposes post-hoc probability correction while leaving the original classifier fixed.

**§2 (pp. 2–3).** Perfect top-label calibration is P(correct | confidence=p)=p. Finite reliability plots estimate conditional accuracy in confidence bins. They do not show the mass in each bin; the histogram in Figure 1 supplies that missing information. ECE weights absolute calibration gaps by bin frequency; MCE uses the largest gap. NLL measures the probability of the true class and is not interchangeable with classification error. The experimental table uses 15 bins; the plotted reliability diagram visibly uses ten bins and the histogram twenty, so a reproduction must read the actual figure geometry rather than assume the table's bin count.

**§3 (pp. 3–4).** Capacity, normalization and weight decay correlate with calibration changes in these controlled comparisons. Greater depth/width can lower error while raising ECE; weight decay can improve calibration after its accuracy optimum. The authors explicitly do not establish causality. Figure 3 supplies a training-path explanation: decreasing classification error can coexist with increasing NLL after the learning-rate drop. The plotted error curve and the nearby illustrative prose use different apparent levels; neither is a substitute for the other when recovering a specific figure.

**§4 (pp. 4–7).** Histogram binning fixes intervals and estimates bin outcomes. Isotonic regression additionally optimizes monotone piecewise-constant boundaries. BBQ averages binning schemes. Platt scaling fits a logistic map to logits. Multiclass binning uses one-vs-all probabilities and renormalization; it can change the argmax. Vector/matrix scaling learn affine logit transforms. Temperature scaling divides every logit by the same positive T fitted on a hold-out validation set, so argmax accuracy is unchanged. The evaluation assumes train/validation/test come from the same distribution.

**§5 (pp. 7–8).** Six vision datasets and four document-classification tasks cover CNNs, deep averaging networks and TreeLSTMs. CIFAR training/validation/test counts are 45,000/5,000/10,000. Model architectures follow their source training recipes; Birds/Cars are ImageNet-pretrained fine-tuning. Temperature scaling often performs best on ECE, but the table contains exceptions and Reuters is already well calibrated. Matrix scaling is vulnerable when the class-count-squared parameter count meets a small validation set. Computation-time and implementation discussion make the single parameter practically attractive, rather than asserting it improves every calibration statistic.

**§6 and references (pp. 8–10).** The conclusion separates probabilistic overfitting from 0/1 generalization. Prior work includes reliability diagrams, binning, Platt scaling, Bayesian model uncertainty and ensembles; the paper's contribution concerns post-hoc calibration of the predicted-class confidence, not a complete distribution over model uncertainty.

**Supplement §S1–S2 (p. 1).** ECE is connected to a finite Riemann–Stieltjes sum weighted by the confidence distribution. Temperature scaling is derived from maximum entropy under a true-class logit moment constraint. The printed derivative contains a constant -nK where ordinary elementwise entropy differentiation gives -1; that constant can be absorbed in the per-example normalization multiplier and does not alter the final normalized exponential solution. No reproduction here relies on that intermediate typo.

**Supplement §S3–S4 (pp. 1–4).** MCE, classification error and NLL provide distinct checks, and additional reliability plots show dataset-dependent gaps. Some bins have little or no mass; reliability panels alone must not imply equal sample counts.

## Confirmed inventory

Main paper: four numbered figures and one numbered table. Official supplement: four numbered figures and three numbered tables. All 12 items were displayed completely. No unnumbered scientific figure/table was found.

## F1 — Figure 1, main p. 1

Complete 2×2 figure: two 20-bin confidence histograms over two ten-bin reliability diagrams. LeNet has a broad confidence distribution and accuracy near its average confidence. ResNet puts much more mass near 1 and has a large confidence–accuracy separation. Dashed summary lines, output bars, calibration-gap overlays, diagonal reference, model names and the two error labels all carry information. The precise histogram-accuracy lines are 0.5406/0.7050, which do not exactly complement the lower-row error annotations; the caption does not identify a shared split between rows. These statistics must not be merged.

## F2 — Figure 2, main p. 3

Four aligned conditions: depth and width line plots, normalization grouped bars, logarithmic weight-decay lines. Error and ECE often move in different directions. The common vertical scale enables comparison while the horizontal variables have different meanings; weight decay must remain logarithmic.

## F3 — Figure 3, main p. 4

Full noisy test-error/NLL training trajectories and a shaded interval between best validation-loss and best validation-error epochs. NLL is explicitly rescaled and cannot be read as raw loss from the shared vertical axis. The sharp drop near epoch 250 and the later divergence motivate probabilistic overfitting.

## T1 — Table 1, main p. 6

All 19 model/dataset rows and seven calibration columns inspected. ECE usually improves strongly with temperature scaling, but Cars favors histogram binning, SST favors isotonic regression and Reuters favors vector scaling. Matrix-scaling ImageNet entries are missing, not zero.

## F4 — Figure 4, main p. 8

Four complete CIFAR-100/ResNet-110(SD) reliability panels: uncalibrated, temperature, histogram, isotonic. Labels report ECE 12.67, 0.96, 2.46, 4.16. Temperature scaling most closely follows the diagonal for this case. This is a different ResNet condition from Figure 1. **Q29 reproduces this complete controlled four-panel comparison.** **Q29 reproduces this complete controlled four-panel comparison.**

## FS1 — Figure S1, supp p. 2

Four training traces: pre-calibration NLL, pre-calibration entropy, post-calibration entropy/NLL coincidence, selected T. After the schedule drop, uncalibrated entropy falls while selected T rises; calibration moves the probabilities without asserting an accuracy change.

## TS1 — Table S1, supp p. 2

All MCE rows inspected. Rankings are much less stable than ECE; e.g. temperature scaling on fine-grained SST has MCE 44.75 despite improved ECE. This prevents a false claim that one calibration method wins on every metric.

## TS2 — Table S2, supp p. 3

All error rows inspected. Temperature-scaled errors exactly equal uncalibrated errors, as the unchanged-argmax derivation predicts. Binning sometimes greatly worsens error, e.g. Birds and ImageNet. The ResNet-110 test error here is 27.83, distinct from Figure 1's displayed 30.6; Q29 retains Figure 1's own annotation.

## TS3 — Table S3, supp p. 3

All NLL rows inspected. Scalar/vector scaling generally improve loss; binning is not uniformly better. The printed caption says NLL (%), but the displayed values are ordinary loss magnitudes; do not transfer the percent sign into a loss plot.

## FS2 — Figure S2, supp p. 4

Four CIFAR-10/ResNet-110(SD) reliability panels with ECE 4.12, 0.60, 0.67, 1.11. Histogram and isotonic estimates contain local underconfidence as well as overconfidence.

## FS3 — Figure S3, supp p. 4

The plotted titles identify SST-FG/TreeLSTM, even though the shared caption mentions both SST tasks. Temperature ECE is 2.56; isotonic 1.65. The sparse high-confidence temperature bin has a large local gap that a small weighted ECE can hide.

## FS4 — Figure S4, supp p. 4

The titles identify SST-BIN/TreeLSTM. Predictions occupy only high-confidence bins in several panels; empty bins must remain empty. ECE 6.63 falls to 1.84/1.93/1.65 under the three calibration methods.

## Q29 scientific and design decisions

Q29 uses complete Figure 4: uncalibrated, temperature-scaled, histogram-binned and isotonic-regression conditions for CIFAR-100 ResNet-110(SD). Preserve all four panels, each bin's observed accuracy and exact gap extent, the identity line, and ECE annotations that cross-check Table 1. The reliability plot visibly has ten bins; Table 1's ECE uses 15, so displayed gap arithmetic must not replace the reported ECE. Recover bars and gaps from pinned PDF vector commands, with no raster estimation. A quieter blue and hatched gap encoding improves grayscale identification without changing quantities. Use the source's compact one-row panel proportions, with precise TeX labels separate from numeric geometry.

The controlled comparison avoids assuming that Figure 1's upper and lower statistics share an undocumented split: histogram accuracy lines are 0.5406 and 0.7050, while lower error labels are 44.9 and 30.6. Both source facts remain in this record. No values are silently corrected or combined across figures.

## Transferable visual rules

1. Reliability is conditional accuracy, not frequency. Pair it with a distribution when the question concerns how many predictions occupy each confidence range.
2. A calibration gap is a difference between two within-bin estimates, not an uncertainty interval. Give it a distinct fill or hatch and explicit legend.
3. Keep bin boundaries, identity lines and all axes identical in a before/after comparison; smaller gaps have meaning under common geometry.
4. State the binning definition of a summary statistic separately when it differs from the displayed plot. Do not recalculate reported ECE from the visible bins.
5. A common four-panel legend can reduce repetition while treatment names, model and dataset conditions remain explicit.
6. Tie a method ranking to its metric. ECE, MCE, NLL and classification error can select different winners; bold table cells are not a universal performance claim.
