# P135 — Scaling Laws for Neural Language Models

## Scope and experimental unit

Jared Kaplan, Sam McCandlish, Tom Henighan, Tom B. Brown, Benjamin Chess, Rewon Child, Scott Gray, Alec Radford, Jeffrey Wu and Dario Amodei, Scaling Laws for Neural Language Models, arXiv:2001.08361v1 (23 January 2020). The actual fixed PDF has 30 pages, 24 numbered figures and 6 numbered tables, including appendices. The abstract-page metadata says 19 pages and 15 figures; that describes the main portion and is not the coverage used here. All 30 pages were read. All 30 numbered visual items were actually displayed, including the complete table summary on page 20 and the appendix plots on pages 23–27. No visual event from the earlier truncated tool response is counted; those pages were displayed again successfully.

The experiments concern autoregressive Transformer language modeling, with cross-entropy reported as nats per token. WebText2 contains 20.3 million documents, 96 GB of text, about 16.2 billion words and 22.9 billion BPE tokens. It extends the earlier WebText collection with Reddit-linked material from January–October 2018 under the same minimum-karma rule. The held-out set contains 660 million tokens. The vocabulary has 50,257 tokens and the usual context is 1,024 tokens. These choices matter because loss and fitted normalization constants change with tokenization and data distribution. The reported model-size range is 768 to 1.5 billion non-embedding parameters; the data-size range is about 22 million to 23 billion tokens.

The default runs use Adam, 250,000 updates, 512 sequences of length 1,024 per batch, a 3,000-step warmup and cosine decay. The largest models use Adafactor for memory reasons. The experiments span many models and hyperparameters; a plotted curve is not a population estimate from a stated number of independent seeds. The appendix reports run-to-run loss variation of roughly 0.05 for the learning-rate schedule study, while the overfitting threshold discussion uses about 0.02 in its own setting. Those two values should not be pooled into a common error bar.

## Quantities and relationships

The parameter count N excludes vocabulary and positional embeddings. The general parameter estimate is 2*d_model*n_layer*(2*d_attention+d_ff), approximately 12*n_layer*d_model^2 for the common configuration. The FLOP estimate includes forward and backward passes and gives C approximately 6*N*B*S. It omits the context-dependent attention term when context is small relative to 12*d_model. One PF-day is 8.64e19 floating-point operations. These are non-embedding operation estimates, not measured GPU wall time or energy. Table 1's attention-projection row prints a d_embd symbol where the surrounding definitions use d_model; the displayed table is retained as a source-specific notation issue.

The isolated model-size and data-size laws have exponents about 0.076 and 0.095. The joint early-stopping law is L(N,D)=[(N_c/N)^(alpha_N/alpha_D)+D_c/D]^alpha_D. Its fitted Table 2 parameters are alpha_N=0.076, alpha_D=0.103, N_c=6.4e13 and D_c=1.8e13; these are not the same fit as the isolated laws in the summary table. The normalized overfitting quantity is L(N,D)/L(N,infinity)-1, not the training–test loss gap. Approximate data requirements for keeping that penalty small grow as N^0.74 in the studied regime. Small datasets of only about 40 steps per epoch fit poorly and are discussed explicitly.

The learning-curve law is L(N,S_min)=(N_c/N)^alpha_N+(S_c/S_min)^alpha_S, fitted after the initial transient with alpha_N=0.077, alpha_S=0.76, N_c=6.5e13 and S_c=2,100 in Table 3. S_min is a batch-adjusted minimum step count, rather than the literal update index of every plotted run. The critical batch size is modeled primarily as a function of loss, approximately B_crit=2.1e8*L^-4.8 tokens. Batch scans for 3M and 85M models and separate gradient-noise measurements support this approximation, with considerable scatter in the latter.

The batch adjustment gives C_min=C/(1+B/B_crit) and S_min=S/(1+B_crit/B). Small batches minimize compute, whereas large batches approach the minimum serial step count. At the critical batch both costs are about twice their respective minima. Consequently it is incorrect to describe C_min and S_min as simultaneously achieved measurements from one optimally trained run. This distinction motivates the selected Figure 13 reproduction.

The compute-optimal allocation in this study puts most additional resources into model size: N approximately C_min^0.73, batch size approximately C_min^0.24, and serial steps approximately C_min^0.03. The last exponent is small enough that the text allows consistency with zero. The single-epoch token allocation grows about as C_min^0.27. These are empirical and fitted prescriptions for this setting, not universal architecture-independent recommendations. The models are stopped before full convergence, and the inferred optimum trades sample efficiency against converged loss.

## Evidence, limits and appendix reasoning

The shape study fixes non-embedding parameter count and varies feed-forward ratio, depth-to-width aspect and attention head dimension. Broad regions have similar losses, but the plots visibly deteriorate for extreme aspect ratios and the one-layer family. Excluding embeddings collapses deeper models toward a common trend; it does not remove every architectural effect. Transformer and LSTM comparisons show a stronger Transformer advantage at later context positions. Recurrent Transformers trade better parameter efficiency for worse efficiency when repeated parameter application is counted as compute.

Off-distribution evaluation uses Books, Internet Books, Wikipedia and Common Crawl. Loss improves with model size, and much of the transfer behavior is explained by in-distribution validation performance. The approximately constant offset is not literally constant at every scale. Figure 24 has one explicitly exceptional 12-layer model that overfit Internet Books and uses an early-stopped value. This exception is present in the figure and caption and must remain visible in an architecture/generalization summary.

Appendix B derives the model-size optimum by substituting the compute constraint into the learning-curve law. Its suboptimal-size analysis predicts a broad compute valley, while much larger models need fewer serial steps. The latter extrapolation is restricted by the failure of the late-training law during the early transient. Appendix B retains unresolved internal references such as Figure X/Y in this fixed version; these are not additional figures omitted from the inventory. Appendix C identifies unoptimized regularization, uncertain extrapolation of B_crit, finite-data regimes and neglected long-context cost as concrete limits of the model.

The far-extrapolation argument compares data-limited and compute-limited laws. Their intersection, around 10^4 PF-days, 10^12 parameters, 10^12 tokens and loss 1.7, is highly sensitive to the exponents. The authors present it as a breakdown prediction and conjecture far beyond measured scales. It is not a measured information-theoretic limit. Figure 15 uses a shaded sensitivity region and a direct warning annotation; those semantics differ from a statistical confidence interval.

Appendix D provides the early-stopping check, recurrent-model comparison, batch scans, sample efficiency, per-token context behavior, schedule study, alternative-fit comparison and depth/generalization check. Larger models improve later-token prediction and learn longer-range information later in training. Short-context models can outperform larger long-context models at the earliest tokens. Learning-rate schedules with sufficient warmup, cumulative rate and final reduction have similar outcomes in the experiment, but the plotted schedule sweep does not justify arbitrary rates. Power laws fit the shown range better than the illustrated logarithmic alternative; one-layer models and incompletely converged largest runs are excluded from specific fits as stated.

## Reproduction choice, typography and density

Q33 uses the whole Figure 13 on PDF page 15. It contains two black empirical-frontier paths and two dashed fitted laws in one compact plot. The curves differ because one uses fixed-batch measured compute and the other applies the critical-batch model. The source's displayed fit normalizations are 2.3e8 for C_min and 2.0e7 for C; Table 5 instead prints 3.1e8 and 1.6e7. The reproduction preserves the actual selected figure and records that mismatch. The blue and orange legend exponents are -0.050 and -0.057. Both axes are logarithmic even though the y ticks are labeled 2 through 7 at unequal distances. Treating that y axis as linear would distort every recovered curve.

The source Figure 13 mixes DejaVu Serif axis text, DejaVu Sans mathematics and outlined glyphs, while body text is Nimbus Roman with Computer Modern mathematics. PDF page 15 also contains Helvetica Neue annotation text in Figure 12. The exact font/size spans are separately recorded. The migration uses the shared paper-font TeX profile for all scientific lettering; vector data, line weights and axes remain editable, and equations use TeX rather than traced glyphs. The plot retains the original compact single-axis aspect, a two-row internal legend, short axis labels and local whitespace above the falling curves. Enlarging the entire canvas to fit labels would weaken its original concentration.

Concrete transferable rules follow from this paper. Keep observed curves separate from fitted or batch-adjusted quantities; use line style as well as color where they overlap. Recover axis transformations from all available ticks, because a 2–7 tick sequence need not mean a linear scale. Name resource accounting in the axis and explain omitted costs in the caption/body. Treat excluded fitting regimes explicitly and preserve their observed points when the original shows them. Use common small-multiple scales for controlled shape studies, while leaving deliberate distinct axes in parameter-versus-compute comparisons. A color bar should encode a continuous variable with its unit; it is not a substitute for categorical method identity. Keep long derivations and normalization definitions in TeX prose, while putting enough semantics in the figure to distinguish measured loss, modeled adjustment and extrapolation.

## Every figure and table

### Figure 1 — main, PDF page 3

Three log-scale panels summarize compute, data size and non-embedding model size. The pale training trajectories in the compute panel explain the lower envelope rather than functioning as uncertainty bands. The two right panels contain points and power-law fits. The compute fit label uses C_min, and later prose discusses the unadjusted frontier; Figure 13 gives the explicit comparison used for Q33.

### Figure 2 — main, PDF page 4

The same model-size family is compared against tokens processed and compute. A continuous purple-to-yellow key carries parameter count. Larger models reach a target loss with fewer tokens, while the compute optimum shifts across sizes. The right-side arrow marks the frontier stopping short of convergence, so extending every curve to convergence would change the message.

### Figure 3 — main, PDF page 4

A cumulative log-scale area construction illustrates the multiplicative allocation of a billion-fold compute increase into model size, batch and serial steps. It is a derived schematic of scaling factors, not a stacked count of measured independent observations. Slanted labels and bracketed summaries bind each region to its factor.

### Figure 4 — main, PDF page 5

The left panel varies dataset size within six model sizes and shows saturation. The right displays learning curves against estimated S_min with a continuous parameter-count color bar. Dotted fits and solid/noisy trajectories must remain distinct; the x variables differ despite the common loss concept.

### Table 1 — main, PDF page 7

The six operation rows separate embedding, QKV, attention mask/project, feedforward and de-embedding, followed by a non-embedding total. Forward FLOPs differ from training FLOPs. The context-dependent term survives in the table but is omitted later under a stated scale condition. A printed d_embd symbol in the attention-project FLOPs row is a notation inconsistency, not a new independent dimension.

### Figure 5 — main, PDF page 8

Three shape-ablation panels use loss increase, not raw loss. The broad low-loss region and sharp rise at extreme ratios qualify the architecture-insensitivity claim. Parameter-count corrections are made using the fitted L(N) baseline. A direct 22%-compute annotation translates a small loss change without presenting a timing measurement.

### Figure 6 — main, PDF page 8

Including embeddings separates depth families; excluding them largely collapses families with at least two layers. Both panels keep depth colors and loss scale, making the change in x accounting explicit. The zero-layer curve exists only in the embedding-inclusive comparison.

### Figure 7 — main, PDF page 9

The left compares LSTM and Transformer loss against non-embedding parameters, with depth labels on LSTM families. The right uses log context position and light/dark model-size pairs. Transformer gains concentrate at later tokens; identical early-token performance does not imply identical total-context performance.

### Figure 8 — main, PDF page 10

Five dataset curves appear against model size. The second panel reverses the in-distribution-loss x axis and compares off-distribution loss for converged models and during training. Points and dashed training trajectories have different provenance. The approximately shared trend is not evidence of training on those evaluation corpora.

### Figure 9 — main, PDF page 11

Eight dataset sizes form a bottleneck family on the left. The right normalizes the finite-data penalty and collapses it against N^(alpha_N/alpha_D)/D. The fitted nonlinear curve is not an identity diagonal, and the 21M-token deviations are visible. Each point retains the dataset-color mapping.

### Table 2 — main, PDF page 11

Four parameters fit the joint L(N,D) relation: 0.076, 0.103, 6.4e13 and 1.8e13. The text explicitly notes that these differ from separate limiting-law fits. Rounding or importing Table 5 values into this table would alter the model.

### Figure 10 — main, PDF page 12

Critical batch versus training loss has two empirical model-size curves, a dashed power-law fit and a scattered gradient-noise estimate. Both axes are log-scaled, with loss decreasing to the right. The sparse green scatter is a distinct measurement method, not repeated-run error bars around the orange and blue lines.

### Figure 11 — main, PDF page 14

At fixed compute, increasing model size eventually worsens loss; at fixed steps, larger models continue to improve. Separate color bars encode compute and step budgets. Fits are worse in early training, as stated in the caption. A common x label does not make the conditioning variables interchangeable.

### Table 3 — main, PDF page 14

The four learning-curve fit values are alpha_N=0.077, alpha_S=0.76, N_c=6.5e13 and S_c=2.1e3. These produce the Figure 4 and Figure 11 fitted trends after the transient. S_c has units of adjusted steps, not tokens or PF-days.

### Figure 12 — main, PDF page 15

Two derived curves show relative excess compute and excess steps as model size deviates from the optimum. The first annotates the broad 20%-overhead interval; the second fades/dashes the large-model region where early dynamics are not captured. These are model predictions with a validity boundary, not additional training-run measurements.

### Figure 13 — main, PDF page 15

One complete log-log plot contrasts the fixed-batch and batch-adjusted compute frontiers. The two empirical paths are black; the two fits have distinct color and equal dashed styles. A small-model lump marks a one-to-two-layer transition and is excluded from fitting. The source legend uses normalizations 2.3e8 and 2.0e7; all four paths and both formulas are retained in Q33.

### Figure 14 — main, PDF page 16

The left shows much different optimal-size exponents for raw and adjusted compute. The right has nearly flat adjusted serial steps but increasing fixed-batch steps. Its y axis is linear while the x axis is log, unlike the left log-log panel. Paired color/line keys preserve the adjustment distinction.

### Figure 15 — main, PDF page 17

A far-extrapolated intersection of compute- and data-limited fits motivates a conjectured breakdown. The red shaded band illustrates sensitivity to fit parameters and is not labeled as a confidence interval. The original direct annotation explicitly warns about intersection sensitivity. No measured trillion-parameter experiment is shown.

### Table 4 — main, PDF page 20

Six rows specify which variables are finite, infinite, early-stopped or batch-adjusted for each loss law. This conditioning table is essential to interpreting the formulas; the same letter C does not imply an identical experimental constraint in every row.

### Table 5 — main, PDF page 20

The summary gives six exponents and tokenization-dependent normalizations. The raw/adjusted compute normalizations differ from Figure 13, while exponents agree. The scale column is explicitly not universal and should not be turned into a context-free recommendation.

### Table 6 — main, PDF page 20

Optimal N, batch, serial steps and one-epoch data follow distinct exponents 0.73, 0.24, 0.03 and 0.27. Each row includes its scale constant and an interpretation, including lower-bound steps. The rows encode resource allocation rather than four interchangeable performance metrics.

### Figure 16 — main, PDF page 23

The left compares empirical early-stopping steps with a theoretical lower bound. The right pairs solid test and dashed train trajectories for 300M models across dataset sizes; short black bars indicate excess loss over the infinite-data reference. The train–test gap would overstate that particular overfitting definition.

### Figure 17 — main, PDF page 24

Two panels count recurrent weight reuse differently. Recurrent models improve parameter efficiency but lose their advantage when repeated application is counted. The gray non-recurrent baseline and three reuse factors must survive both panels; swapping the panel labels would reverse the scientific conclusion.

### Figure 18 — main, PDF page 24

Batch scans for 3M and 85M models show tokens processed versus step for many target loss levels. A continuous loss color bar binds the dense fitted curves and observations. The two model scales are separate experiments used to estimate critical batch size, not two independent uncertainty realizations.

### Figure 19 — main, PDF page 24

Minimum serial steps and minimum examples are plotted against model size for fixed losses. The panels support separate notions of efficiency. Some high-performance curves begin only for larger models because smaller models cannot reach the target; missing segments must not be interpolated as measured data.

### Figure 20 — main, PDF page 25

The left plots per-token loss versus context index for several parameter counts with fitted A+B*T^-p laws. The right fixes a 774M model and tracks selected token positions during training. It directly shows early learning of short-range information before the later-token advantage emerges.

### Figure 21 — main, PDF page 25

Eight selected positions in the 1,024-token context and four in an 8-token context share the model-size x axis. Dashed short-context runs are better at early positions. The long legend is semantically needed, but matching the context distinction with line style reduces reliance on its many colors.

### Figure 22 — main, PDF page 26

Two panels compare actual learning-rate schedule shapes with final loss against summed learning rate. The schedule experiment deliberately does not decay all the way to zero. The scatter is used to characterize roughly 0.05 run variation in this setting, not to supply error bars for every other figure.

### Figure 23 — main, PDF page 26

A black convergence trend is compared with power-law and logarithmic fits. Deviations at the ends make the qualitative preference visible. Appendix D states exclusions for one-layer models and the largest not-fully-converged runs, which determine the fitting set.

### Figure 24 — main, PDF page 27

Six train/evaluation dataset curves compare depth for roughly 1.5B-parameter models. The 12-layer Internet Books outlier is explicitly early-stopped after overfitting. Mostly flat curves support weak depth dependence within this controlled size, not arbitrary depth invariance.
