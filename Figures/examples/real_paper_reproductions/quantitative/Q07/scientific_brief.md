# Q07 — ReWOO: accuracy and token cost

## Scientific question

How does decoupling reasoning from tool observations affect accuracy and token consumption?

## What the original study did and what the figure supports

ReWOO separates planning, tool execution and final synthesis so that the language model does not repeatedly consume the entire thought-action-observation history. Figure 3 compares Direct, chain-of-thought, ReAct and ReWOO. Circles average results across the six public benchmarks in Table 2 and triangles represent the curated benchmark. Accuracy and token consumption form a joint tradeoff: the red arrows compare ReAct with ReWOO within a benchmark, not a temporal sequence or individual trajectory.

Source: [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323), arXiv:2305.18323v1; Figure 3, PDF page 2. Caption and relevant experimental context were read on PDF pages 2, 4, 5, 6, 7.

## Full-figure mapping and visual decisions

All eight observations, two benchmark symbols, four method identities and both comparison arrows are retained. Token consumption remains a continuous horizontal axis. Separate method and benchmark legends reduce source-legend obstruction of the scatter field.

The reconstruction is a **accuracy-efficiency scatter with benchmark symbols**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Eight symbol origins recovered from vector geometry. Circle = public benchmark average; triangle = curated benchmark. Red arrows connect ReAct to ReWOO within the same benchmark, not a temporal trajectory.

The pinned PDF SHA256 is `1847bb42b9efb3a2860ca48edc962ee9c9b7d3e0359887ea596e1b23084de9ff`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

Figure 3 (PDF p. 2), Section 3.2.1 (p. 6) and Table 2 (p. 7): ReWOO separates planning, tool execution and synthesis, avoiding repeated processing of the thought--action--observation history. Compared with ReAct, ReWOO improves average accuracy while using 64% fewer tokens across the six public benchmarks. On the curated SOTUQA benchmark, accuracy also improves with 43% fewer tokens. Both tool-augmented methods outperform direct and chain-of-thought prompting on SOTUQA. Fig. 3 positions give differences of 2.6 and 5.4 percentage points. The associated prose on p. 6 reports accuracy gains of 4.4% and 8%. Keep source prose separate from the point differences labeled in the figure.
