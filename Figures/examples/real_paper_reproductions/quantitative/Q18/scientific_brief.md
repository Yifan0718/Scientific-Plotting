# Q18 — Chameleon: TabMWP tool calls

## Scientific question

How do the TabMWP tool-call distributions express the planners' different selection behaviors?

## What the original study did and what the figure supports

Figure 5 compares row lookup, column lookup, table verbalization, knowledge retrieval and program generation in Chameleon. The authors highlight ChatGPT's 47% Row Lookup versus 4% Column Lookup rates as a TabMWP example of its tool-use bias under in-context examples, and describe GPT-4's selection as more objective and rational. GPT-4 uses fewer row lookups and more column lookup, table verbalization and knowledge retrieval; both backbones frequently generate programs. The percentages are per-tool invocation rates, with called and not-called forming a complete pair for each tool.

Source: [Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models](https://arxiv.org/abs/2304.09842), official conference PDF; Figure 5, PDF page 9. Caption and relevant experimental context were read on PDF pages 8, 9.

## Full-figure mapping and visual decisions

All five panels, both backbones and twenty percentages remain. The display uses the same semantic colors as the ScienceQA case to make cross-benchmark reading consistent, but each complete original figure is kept as a distinct scientific case.

The reconstruction is a **five-panel two-row percentage composition**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Called percentages are transcribed from printed annotations. Not-called percentages are the explicitly shown complements to 100; five panels and both model rows are preserved.

The pinned PDF SHA256 is `b9ee5aca6c48dd8a6ef25a14a0c812a3bcda9b2958c58388a65615baf2b7ceb2`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
