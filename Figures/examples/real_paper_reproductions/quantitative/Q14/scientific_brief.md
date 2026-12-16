# Q14 — Self-Refine: GSM8k refinement trajectory

## Scientific question

How does the reported GSM8k solve rate change across four refinement steps?

## What the original study did and what the figure supports

Appendix R expresses mathematical solutions as Python programs, uses model feedback to identify errors and revises the program. The paper states that the correct label is used to decide when to move through the loop. The resulting plot therefore measures this specified feedback-controlled procedure; it should not be described as an entirely self-verifying system without external label information. Figure 15 prints five accuracy values from 71.34 to 76.19 percent.

Source: [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651), official conference PDF; Figure 15, PDF page 42. Caption and relevant experimental context were read on PDF pages 41, 42.

## Full-figure mapping and visual decisions

All five explicit percentage labels and the initial/four-refinement indexing are retained. The redraw removes the long in-plot headline in favor of a precise vertical-axis title and the paper caption. A 70–80 percent display range is clearly ticked, and no extrapolated later iterations appear.

The reconstruction is a **five-point annotated accuracy curve**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Five exact percent labels from Figure 15. Appendix R uses Python solutions and correct-label feedback to control progression between iterations; this is not a claim of wholly unassisted self-verification.

The pinned PDF SHA256 is `a07dfc5ada4ff818c77812dd581065a4e3e40f5736f2f36a97787a66da6e7825`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
