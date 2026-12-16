# Q11 — Self-Refine: scores and incremental gains

## Scientific question

How much does each successive feedback/refinement step improve task scores?

## What the original study did and what the figure supports

Self-Refine reuses a language model to propose an output, critique it and revise it. Figure 4 reports code optimization, sentiment reversal and constrained generation across the initial output and three revisions, averaging the source experiments across ChatGPT, GPT-3.5 and GPT-4. The left score table and right difference chart are complementary: they show the absolute starting level and the benefit of each step. The adjacent paragraph has a constrained-generation starting-value inconsistency; the table and all three increments are internally consistent and are the authority for this reproduction.

Source: [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651), official conference PDF; Figure 4, PDF page 7. Caption and relevant experimental context were read on PDF pages 6, 7.

## Full-figure mapping and visual decisions

The full original figure is one case: twelve scores plus nine delta bars. Task identities and iteration indexing remain. The source table gives constrained generation 12.1 at y0, followed by 26.1, 39.6 and 46.1; these produce 14.0, 13.5 and 6.5. No panel is counted separately.

The reconstruction is a **complete table-plus-grouped-bar figure**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

All twelve scores and nine increments transcribed from Figure 4 table/bar annotations. The adjacent paragraph says C.Gen. starts at 26.1, inconsistent with the table and its 14-point first increment; the internally consistent figure values are preserved. The entire original figure includes both table and grouped bars.

The pinned PDF SHA256 is `a07dfc5ada4ff818c77812dd581065a4e3e40f5736f2f36a97787a66da6e7825`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF p. 7, Figure 4: Self-Refine uses the same language model to generate, critique and revise an answer. Early revisions significantly improve output quality, and scores generally continue to rise over subsequent iterations. For both code optimization and sentiment reversal, most of the gains occur in the initial iterations. Code optimization and constrained generation each have their largest single gain at the first revision.
