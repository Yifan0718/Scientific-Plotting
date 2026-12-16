# Q15 — Self-Refine: constrained-generation preference

## Scientific question

Does iterative refinement improve concept coverage, commonsense plausibility and overall preference on the hard constrained-generation examples?

## What the original study did and what the figure supports

The CommonGen-Hard comparison evaluates constrained generation using concept, commonsense and overall criteria. Figure 16 compares direct generation with Self-Refine using GPT-3.5 and annotates winning ratios. Section 3.2 defines an overall winner as maintaining commonsense validity and achieving greater concept coverage. These are criterion-specific comparisons; the three numbers do not sum to a category partition. The zero direct-generation overall value is a reported result and is kept visible with a zero label.

Source: [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651), official conference PDF; Figure 16, PDF page 45. Caption and relevant experimental context were read on PDF pages 5, 44, 45.

## Full-figure mapping and visual decisions

All six labels and the three evaluation criteria remain. The common percentage axis supports direct comparison between methods. The vertical range is tightened to 0–40 percent while keeping a true zero baseline and all values.

The reconstruction is a **three-criterion grouped winning-ratio bars**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Six exact bar annotations from Figure 16; winning-ratio percentages for distinct evaluation criteria, not a partition of a common total.

The pinned PDF SHA256 is `a07dfc5ada4ff818c77812dd581065a4e3e40f5736f2f36a97787a66da6e7825`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Source detail to preserve

PDF pp. 44–45, Figure 16: iterative feedback and revision improve generated text on a complex constrained generation task.
