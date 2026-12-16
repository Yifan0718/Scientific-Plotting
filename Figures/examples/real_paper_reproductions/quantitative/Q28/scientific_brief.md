# Q28 — iBOT: representation quality and training duration

## Scientific question

How quickly does iBOT reach useful linear-probe performance compared with similarly sized representation-learning methods?

## What the original study did and what the figure supports

The appendix compares ImageNet linear-probe accuracy over training duration. iBOT, DINO and MST use ViT-S/16, while MoCo v3, BYOL and SwAV use RN-50 comparators of similar parameter scale. The shorter caption shorthand does not describe every baseline architecture, so the legend and accompanying paragraph are necessary context. Curves have different observed epoch ranges. The improvement from longer iBOT training and its early performance are visible without inventing missing baseline checkpoints.

Source: [iBOT: Image BERT Pre-Training with Online Tokenizer](https://openreview.net/forum?id=ydopy-e6Dg), arXiv:2111.07832v3, 2022-01-27; PDF states ICLR 2022; Figure 12, PDF page 21. Caption and relevant experimental context were read on PDF pages 21.

## Full-figure mapping and visual decisions

All six curves, 22 published observations, architecture-qualified method labels and unequal endpoint ranges remain. Marker shapes supplement color, and iBOT has slightly stronger line emphasis. No curve is extended to an unobserved epoch.

The reconstruction is a **six-method unequal-duration learning curves**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

The caption shorthand about ViT-S/16 does not apply to all baselines: the figure legend and appendix explicitly include RN-50 comparators. All six methods, unequal epoch ranges and marker counts are retained.

The pinned PDF SHA256 is `fdfe7d26e8721c160cde5b4105975fb7baa3133669d2145857eeaf4b863c463f`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The plotted metric is ImageNet validation-set linear-probe accuracy. The ViT-S/16 methods use multi-crop augmentation. The authors report that iBOT reaches 800-epoch SwAV accuracy in fewer than 100 epochs, and report a 0.9-point gain at 800 epochs over previous state of the art. Table 19 gives 77.9% versus 77.0%; the published Figure 12 coordinates remain unchanged.
