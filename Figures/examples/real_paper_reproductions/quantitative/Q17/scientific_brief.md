# Q17 — Chameleon: ScienceQA tool calls

## Scientific question

How does GPT-4 improve the rational selection and paired use of tools in Chameleon on ScienceQA?

## What the original study did and what the figure supports

Figure 4 compares five tool-invocation rates for the ChatGPT and GPT-4 planners on ScienceQA. The authors interpret ChatGPT's 72% Knowledge Retrieval and 3% Bing Search rates as part of its strong preference for particular tools under in-context examples. GPT-4 invokes these tools in 81% and 11% of cases and is described as more objective and rational in selection. The paper also reports that GPT-4 reads the tool descriptions and consistently invokes Query Generator and Bing Search together, a capability absent in ChatGPT. The two 11% rates are preserved along with this program-level interpretation.

Source: [Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models](https://arxiv.org/abs/2304.09842), official conference PDF; Figure 4, PDF page 9. Caption and relevant experimental context were read on PDF pages 8, 9.

## Full-figure mapping and visual decisions

The five complete tool panels and both model rows remain, with all called/not-called percentages. Each row sums to 100 within a tool. Tiny called segments use short external numeric callouts so their values remain readable without inflating their widths.

The reconstruction is a **five-panel two-row percentage composition**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Called percentages are transcribed from printed annotations. Not-called percentages are the explicitly shown complements to 100; five panels and both model rows are preserved.

The pinned PDF SHA256 is `b9ee5aca6c48dd8a6ef25a14a0c812a3bcda9b2958c58388a65615baf2b7ceb2`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
