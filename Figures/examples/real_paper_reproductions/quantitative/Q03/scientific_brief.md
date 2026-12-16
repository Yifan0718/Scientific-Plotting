# Q03 — SimCLR: model size and representation quality

## Scientific question

How do model width, depth and training duration affect contrastive representation quality relative to supervised models?

## What the original study did and what the figure supports

The figure compares ResNet architectures under the ImageNet linear-evaluation protocol. Blue circles are SimCLR models trained for 100 epochs; stars are three ResNet-50 width variants trained for 1000 epochs; the supervised comparisons are crosses and were trained for 90 epochs. Width multipliers are part of model identity, not uncertainty. The 1000-epoch points approach the supervised references as capacity grows. The figure compares parameter count and accuracy jointly, so replacing it with a rank-ordered bar chart would remove its main scientific relationship.

Source: [A Simple Framework for Contrastive Learning of Visual Representations](https://proceedings.mlr.press/v119/chen20j.html), official publisher/author PDF, SHA256 pinned; Figure 7, PDF page 5. Caption and relevant experimental context were read on PDF pages 4, 5.

## Full-figure mapping and visual decisions

All 19 labeled observations are recovered from vector marker geometry. The star origins use the actual five-point geometry. Model labels, three training regimes and the original connector semantics remain; connectors only guide the eye across the three ResNet-50 widths. More horizontal room is reserved for labels.

The reconstruction is a **labeled scatter with three-point guide lines**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Star marker origin is recovered from its five-point geometry, not the asymmetric bounding-box midpoint. Model labels transcribed from the figure; original connectors are visual guides between the three ResNet-50 widths.

The pinned PDF SHA256 is `cc620e511bafe8b4b11ca3415f6d7bcf127a05818087bfa49905de3a2e50bc2d`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF p. 5, Figure 7: Increasing both depth and width improves SimCLR representations under ImageNet linear evaluation. As model size increases, the gap between supervised ResNets and linear classifiers on unsupervised representations narrows. This suggests that unsupervised learning benefits more from larger models than supervised learning. The comparison distinguishes 100-epoch SimCLR runs, 1,000-epoch runs with ResNet-50 width variants and 90-epoch supervised references.
