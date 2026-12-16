# Q26 — QLoRA: rank hyperparameter and run variability

## Scientific question

How strong is the association between LoRA rank and final performance when adapters are used throughout the model?

## What the original study did and what the figure supports

Appendix A searches LoRA dropout, rank, layer placement and learning rate for LLaMA 7B on Alpaca. Figure 4 displays ranks 8, 16, 32 and 64 for the all-layer setting. Each dot represents a hyperparameter combination; at each rank the authors run each combination with three random seeds. The authors find rank unrelated to final performance when LoRA is used on all layers, and the performance of specific ranks appears independent of the other hyperparameters. The source does not further define within-dot aggregation, so no mean or single-seed identity is assigned.

Source: [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314v1), arXiv 2305.14314v1; Figure 4, PDF page 22. Caption and relevant experimental context were read on PDF pages 22.

## Full-figure mapping and visual decisions

All 62 data markers are retained and the legend marker is excluded. Rank is categorical in the plot; small horizontal displacements are retained only as display jitter. No average, regression or confidence interval is invented.

The reconstruction is a **62-point rank-category scatter**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

All 62 original data dots, excluding the legend marker. Each represents a hyperparameter combination, with three random seeds run per combination at each rank. Display jitter is retained separately; no mean, uncertainty interval or causal rank effect is fabricated.

The pinned PDF SHA256 is `33a4e757c19d6ea8d3cca8958fce8fe405e290272e135c99ee66065c775d5bd1`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.
