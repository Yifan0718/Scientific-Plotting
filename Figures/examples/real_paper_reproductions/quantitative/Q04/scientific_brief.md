# Q04 — SimCLR: projection-head dimensionality

## Scientific question

Does the representation benefit from a nonlinear projection head, and how sensitive is that benefit to output dimensionality?

## What the original study did and what the figure supports

SimCLR contrasts the representation h after applying a projection g to form the loss-space vector z. The study compares a linear projection, a two-layer nonlinear MLP with ReLU, and no projection head. The representation before projection is evaluated by a linear classifier. The no-head baseline has the original 2048-dimensional representation and appears only at that dimension. Filling the other six no-head positions with zeros would invent experiments.

Source: [A Simple Framework for Contrastive Learning of Visual Representations](https://proceedings.mlr.press/v119/chen20j.html), official publisher/author PDF, SHA256 pinned; Figure 8, PDF page 6. Caption and relevant experimental context were read on PDF pages 5, 6.

## Full-figure mapping and visual decisions

Fifteen bars are retained: seven linear, seven nonlinear and one no-head baseline. Dimension categories and the 30–70 percent source display range stay explicit. An external legend replaces the original legend embedded within the chart.

The reconstruction is a **grouped ablation bars with a sparse baseline**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Only the top of each bar is used; original rectangles extend to y=0 beyond the visible 30–70 axis. No missing dimensionality entries are replaced by zero.

The pinned PDF SHA256 is `cc620e511bafe8b4b11ca3415f6d7bcf127a05818087bfa49905de3a2e50bc2d`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF p. 6, Figure 8 and Section 4.2: SimCLR applies its contrastive objective after projection but evaluates the 2,048-dimensional representation before the head. The nonlinear head improves linear evaluation by 3% over a linear head and by more than 10% over no projection. Performance with a projection head is similar across output dimensions. Even with nonlinear projection, the pre-projection representation h also outperforms z=g(h) by more than 10%.
