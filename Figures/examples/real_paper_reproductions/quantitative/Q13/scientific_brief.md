# Q13 — Self-Refine: code readability over iterations

## Scientific question

Which measurable properties of source code change during iterative readability refinement?

## What the original study did and what the figure supports

Figure 12 reports means over all 300 CodeNet test programs at each iteration. Meaningful-variable ratio divides distinct meaningfully named variables by all distinct variables; comments are counted per code line, and function units are counted per program. The InstructGPT critique uses T = 0.0 or 0.7, while the code editor always uses T = 0.0. Iteration zero is the input program and five refinement iterations follow. The authors find that higher-temperature critique gives more naming and comment edits, while greedy critique gives more modularization suggestions.

Source: [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651), official conference PDF; Figure 12, PDF page 37. Caption and relevant experimental context were read on PDF pages 35, 36, 37.

## Full-figure mapping and visual decisions

All three original panels, six curves and six iterations remain. Each panel keeps its own numerical range and explicit metric title. The common iteration axis and shared temperature legend create alignment without normalizing the distinct metrics onto a fictitious common scale.

The reconstruction is a **three-panel metric trajectories**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Three original panels with different y domains; six iterations per temperature. Iteration zero is the original CodeNet code. Function-unit count is not a proportion.

The pinned PDF SHA256 is `a07dfc5ada4ff818c77812dd581065a4e3e40f5736f2f36a97787a66da6e7825`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
