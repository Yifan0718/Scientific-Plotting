# Q02 — SimCLR: augmentation-composition heatmap

## Scientific question

Which compositions of image transformations create a useful contrastive prediction task?

## What the original study did and what the figure supports

The augmentation study compares crop, cutout, color distortion, Sobel filtering, noise, blur and rotation. For this ablation, the authors apply the selected transformation or composition to one branch, while the other branch is the identity after the common crop/resize handling. The diagonal represents a single transformation. The final column summarizes row averages and is not another transformation. Crop combined with color distortion reaches the strongest displayed values, whereas some combinations of low-level transformations provide poor transferable representations.

Source: [A Simple Framework for Contrastive Learning of Visual Representations](https://proceedings.mlr.press/v119/chen20j.html), official publisher/author PDF, SHA256 pinned; Figure 5, PDF page 4. Caption and relevant experimental context were read on PDF pages 3–5.

## Full-figure mapping and visual decisions

All 56 printed numbers remain in the same row and column order, including the asymmetric off-diagonal values. A visible separator distinguishes the average column. Text contrast changes by cell luminance; the heatmap uses a continuous quantitative color scale with an explicit accuracy label.

The reconstruction is a **annotated 7-by-8 heatmap**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Every cell value is the printed numeric annotation, matched to its vector rectangle. Source ordering verified visually; both branches always include crop/resize. Final column is a displayed row mean, not an additional augmentation.

The pinned PDF SHA256 is `cc620e511bafe8b4b11ca3415f6d7bcf127a05818087bfa49905de3a2e50bc2d`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF pp. 4–5, Figure 5 and Section 3.1: After the common cropping and resizing step, the ablation applies a single transformation or a sequence of two transformations to one branch and leaves the other unchanged. No individual transformation suffices to learn good representations. Combining augmentations makes contrastive prediction harder but dramatically improves representation quality. In particular, composing random cropping with random color distortion is critical for learning generalizable features.
