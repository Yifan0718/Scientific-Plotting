# Q10 — ReWOO: token-use decomposition

## Scientific question

Which repeated prompt components account for the token-consumption difference between ReWOO and ReAct?

## What the original study did and what the figure supports

The appendix separates token usage into context, exemplars and intermediate reasoning. ReAct repeatedly supplies demonstrations and accumulated context during tool interactions, while ReWOO separates the planning and observation-dependent synthesis stages. The source shows grouped bars, allowing each component to be compared between methods. These are not three mutually exclusive percentage segments of a normalized bar.

Source: [ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models](https://arxiv.org/abs/2305.18323), arXiv:2305.18323v1; Figure 7, PDF page 12. Caption and relevant experimental context were read on PDF pages 12.

## Full-figure mapping and visual decisions

All six component/method bars and their absolute token scale remain. The reconstruction adds integer labels obtained by rounding calibrated vector values extremely close to integers; the unrounded graphical measurements remain in data.json.

The reconstruction is a **grouped token-component bars**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Original chart is grouped, not stacked. Three components are independently compared for each method; integer token values may reflect averaging, so graphical values are retained without forced integer rounding.

The pinned PDF SHA256 is `1847bb42b9efb3a2860ca48edc962ee9c9b7d3e0359887ea596e1b23084de9ff`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

Figure 7 decomposes token usage on HotpotQA into independently measured context, exemplar and intermediate components.

## Reading the original comparison

PDF p. 12, Figure 7 and Appendix A.1: On HotpotQA, ReAct uses significantly more exemplar tokens than ReWOO. ReAct supplies its exemplars at every reasoning step, approximately five times in this experiment. Each exemplar also includes observations that can contain long passages from Wikipedia. ReWOO avoids both the repetition and explicit observations in its planning exemplars. The exemplar component accounts for the largest token savings.
