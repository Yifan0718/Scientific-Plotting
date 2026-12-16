# Q19 — Chameleon: error-category analysis

## Scientific question

How does Chameleon reduce baseline errors through its tools, and how much does the GPT-4 planner improve task planning?

## What the original study did and what the figure supports

The authors examine fifty ScienceQA examples that the ChatGPT baseline answered incorrectly. Chameleon reduces the total remaining mistakes to 35 with ChatGPT and 28 with GPT-4. The paper attributes image-error reductions from 32 to 10 and 19 to image-captioning support, and knowledge-error reductions from 37 to 6 and 3 to knowledge retrieval. Sequential tool execution reduces solution errors from 27 to 17 and 8. The GPT-4 planner substantially outperforms the ChatGPT planner within Chameleon, reducing planning mistakes from 13 to 1. The All group counts remaining wrong answers in the selected fifty-example sample; the other error categories may overlap.

Source: [Chameleon: Plug-and-Play Compositional Reasoning with Large Language Models](https://arxiv.org/abs/2304.09842), official conference PDF; Figure 6, PDF page 10. Caption and relevant experimental context were read on PDF pages 10.

## Full-figure mapping and visual decisions

All fifteen labeled counts, three systems and the All-plus-four-category structure remain. Grouped bars keep the overlapping categories separate, preventing the misleading total that a stacked chart would suggest. The zero ChatGPT planning entry stays explicitly labeled.

The reconstruction is a **15-bar grouped error counts**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Fifteen exact numeric labels from Figure 6. All refers to remaining incorrect answers among a sample of fifty ChatGPT mistakes; mistake categories can overlap and must not be stacked as mutually exclusive proportions.

The pinned PDF SHA256 is `b9ee5aca6c48dd8a6ef25a14a0c812a3bcda9b2958c58388a65615baf2b7ceb2`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The error-analysis sample comprises fifty ScienceQA questions answered incorrectly by ChatGPT; error categories can overlap within an example.
