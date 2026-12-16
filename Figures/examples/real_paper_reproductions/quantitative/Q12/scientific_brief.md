# Q12 — iBOT: masked-prediction ratio

## Scientific question

How robust is iBOT to the prediction ratio, and how does sampling that ratio improve the learned representation?

## What the original study did and what the figure supports

Figure 11 evaluates ImageNet validation-set k-nearest-neighbor and linear-probe accuracy while changing the masked-patch prediction ratio. The paper reports that performance is insensitive to ratios between 0.05 and 0.4 and that adding sampling variation around a fixed value consistently improves performance. The authors explain the gain as stronger augmentation that aligns the same unmasked teacher view with student views masked at different ratios, and choose 0.3 ± 0.2 by default. The plus/minus values specify sampling intervals; open diamonds distinguish sampled-ratio experiments from the fixed-ratio curves.

Source: [iBOT: Image BERT Pre-Training with Online Tokenizer](https://openreview.net/forum?id=ydopy-e6Dg), arXiv:2111.07832v3, 2022-01-27; PDF states ICLR 2022; Figure 11, PDF page 21. Caption and relevant experimental context were read on PDF pages 20, 21.

## Full-figure mapping and visual decisions

Both nine-point fixed-ratio curves and eight interval-sampling points remain, including the coincident linear-probe observations at nominal ratio 0.3. The reconstruction uses open diamonds to distinguish the sampled-ratio runs and keeps every original half-range label. No whiskers or confidence regions are added.

The reconstruction is a **two curves plus sampling-range ablations**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

The ± annotations denote sampling a prediction ratio from an interval, not error bars or confidence intervals. Every extra point is retained, including a coincident fixed/±0.1 linear-probe point at ratio 0.3.

The pinned PDF SHA256 is `fdfe7d26e8721c160cde5b4105975fb7baa3133669d2145857eeaf4b863c463f`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
