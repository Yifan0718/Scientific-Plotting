# Q08 — ReWOO: sensitivity to extraneous tools

## Scientific question

How robust is planning when the available tool list is expanded with irrelevant tools?

## What the original study did and what the figure supports

The HotpotQA study extends the tool set in a specified cumulative order and compares ReWOO with ReAct. The initial condition already includes Wikipedia and the LLM; the sequence then adds Google, a calculator, Wolfram, Yelp, document search and Twitter. The accuracy drop under later additions probes the burden of selecting among unnecessary tools. Neither curve is monotonically decreasing at every step; the initial gains and small reversals are part of the evidence.

Source: [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323), arXiv:2305.18323v1; Figure 5, PDF page 8. Caption and relevant experimental context were read on PDF pages 6, 7, 8. Table 1 on page 6 identifies the two initial HotpotQA tools.

## Full-figure mapping and visual decisions

Both seven-point curves and the exact category order remain. The angled labels keep full tool names readable. No line smoothing or monotonic fitting is applied.

The reconstruction is a **two-series categorical ablation curves**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Seven cumulative tool settings in the displayed order. The relevant tool set is extended by extraneous tools; neither line is constrained to be monotonic.

The pinned PDF SHA256 is `1847bb42b9efb3a2860ca48edc962ee9c9b7d3e0359887ea596e1b23084de9ff`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF pp. 7–8, Figure 5 and corresponding ablation: On HotpotQA, adding Google initially improves both ReWOO and ReAct. As more extraneous tools are added, the overall trend reverses: unnecessary tools hurt performance by introducing opportunities for misuse. Among 20 questions answered correctly by two-tool ReWOO but incorrectly by seven-tool ReWOO, the authors identified tool misuse in 17 trajectories.
