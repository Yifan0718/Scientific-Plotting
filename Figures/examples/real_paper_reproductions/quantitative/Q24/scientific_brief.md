# Q24 — QLoRA: adapter placement and seed runs

## Scientific question

Which adapter placements allow 4-bit finetuning to approach the improved 16-bit baseline?

## What the original study did and what the figure supports

The experiment finetunes LLaMA 7B on Alpaca and evaluates ROUGE-L. QLoRA-All, QLoRA-FFN and QLoRA-Attention use four-bit base models, while the two Alpaca baselines use sixteen-bit finetuning. The authors improve the default Stanford Alpaca hyperparameters to form their comparison baseline. Each dot is a separate random-seed run. The figure therefore supports both the adapter-placement comparison and a direct view of seed variability; aggregating the dots into one bar would discard evidence.

Source: [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314v1), arXiv 2305.14314v1; Figure 2, PDF page 6. Caption and relevant experimental context were read on PDF pages 5, 6.

## Full-figure mapping and visual decisions

All sixteen dots, five model conditions and two precisions remain. Original jitter is retained as a display displacement separate from the categorical identity. No mean or error bars are inferred from the figure.

The reconstruction is a **16-point categorical seed scatter**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

All sixteen individual seed points are retained. PDF horizontal jitter is a display displacement, not a numerical hyperparameter; it is stored separately from categorical model identity.

The pinned PDF SHA256 is `33a4e757c19d6ea8d3cca8958fce8fe405e290272e135c99ee66065c775d5bd1`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

In the LLaMA 7B/Alpaca comparison, LoRA on every linear transformer-block layer is critical to match sixteen-bit full-finetuning performance.
