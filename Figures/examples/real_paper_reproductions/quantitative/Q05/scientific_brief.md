# Q05 — SimCLR: batch size and training duration

## Scientific question

How do batch size and training duration jointly improve contrastive learning under the reported learning-rate scaling rule?

## What the original study did and what the figure supports

Figure 9 compares six batch sizes across ten training durations using ResNet-50. The author-specified setting is linear learning-rate scaling, and each bar is one run trained from scratch. Larger batches give a substantial advantage at short schedules. When batches are randomly resampled, longer training narrows or removes the gaps between batch sizes. Both larger batches and longer training expose the model to more negative examples. Footnote 10 on the proceedings page notes the small-batch benefit of square-root scaling. For the direct comparison with linear scaling, see [the authors’ extended version, Appendix B.1, Table B.1, PDF p. 13](https://arxiv.org/pdf/2002.05709v3). With LARS the improvement is strongest on short schedules; for example, the two 100-epoch entries at batch size 256 are 57.5 and 62.8. Figure B.1 itself uses linear scaling. These source conditions accompany the original claim; all sixty published values and their local variation remain.

Source: [A Simple Framework for Contrastive Learning of Visual Representations](https://proceedings.mlr.press/v119/chen20j.html), official publisher/author PDF, SHA256 pinned; Figure 9, PDF page 7. Caption and relevant experimental context were read on PDF pages 6, 7.

## Full-figure mapping and visual decisions

The original grouped-bar task is retained with all 60 bars. Six series use a stable ordered palette and an external batch-size legend. The original 50–70 accuracy display is explicit, and no extra zero-height or error bars are added.

The reconstruction is a **60-bar grouped factorial comparison**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Sixty bar tops, six batch sizes and ten training durations; no uncertainty bars in the original.

The pinned PDF SHA256 is `cc620e511bafe8b4b11ca3415f6d7bcf127a05818087bfa49905de3a2e50bc2d`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
