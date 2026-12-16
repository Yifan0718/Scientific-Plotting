# Q16 — DINOv2: training and evaluation resolution

## Scientific question

Can a short high-resolution training phase recover the benefit of expensive high-resolution pretraining?

## What the original study did and what the figure supports

The resolution ablation uses ViT-L/16 trained on ImageNet-1k and compares training at 224, training at 416 and an initial 224 schedule followed by 10k iterations at 416. The frozen features are evaluated at different input resolutions. The two downstream metrics are ImageNet-1k linear classification accuracy and ADE20K mIoU. The authors conclude that the final 10k iterations at 416 recover performance close to full 416 training at a fraction of its compute cost. The low-resolution-only model peaks and then declines at larger evaluation sizes; the two high-resolution strategies are more stable. This is an ablation setting, not a claim that all released DINOv2 models use this exact setup.

Source: [DINOv2: Learning Robust Visual Features without Supervision](https://openreview.net/forum?id=a68SUt6zFt), arXiv:2304.07193v2, 2024-02-02; PDF states TMLR 01/2024; Figure 6, PDF page 10. Caption and relevant experimental context were read on PDF pages 9, 10.

## Full-figure mapping and visual decisions

All six curves, all 43 displayed evaluation points, two metrics and three training schedules remain. The irregular evaluation-resolution samples and unequal counts are preserved. A shared training-resolution legend prevents confusion between training settings and the horizontal evaluation-resolution axis.

The reconstruction is a **two-panel resolution-sweep curves**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Frozen ViT-L/16 features: compare training at 224, at 416, and 224 followed by 10k high-resolution iterations; displayed x is evaluation resolution. Unequal point counts between curves/panels are retained.

The pinned PDF SHA256 is `3add205547f3ece5fb1ac7a91720aa9fabf02d9cde29a096643ff022449f3e91`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
