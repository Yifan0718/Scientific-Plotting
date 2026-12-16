# Q27 — QLoRA: memory-footprint composition

## Scientific question

Which memory components dominate QLoRA training at different LLaMA model sizes?

## What the original study did and what the figure supports

The memory analysis separates base-model storage, adapters, weight gradients, optimizer state and input gradients for four LLaMA scales. The input-gradient estimate uses batch size one, sequence length 512 and gradient checkpointing; the caption excludes attention from that estimate. The bars are normalized shares, while selected labels report absolute MB and the model captions report rounded GB totals. Paged-optimizer motivation concerns the total device-memory requirement, not a claim that every bar segment is measured precisely in the figure.

Source: [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314v1), arXiv 2305.14314v1; Figure 6, PDF page 26. Caption and relevant experimental context were read on PDF pages 26.

## Full-figure mapping and visual decisions

All twenty stack segments, five component identities, four total-GB labels and twelve printed MB labels remain. Fractions come from the original vector segment heights; printed absolute annotations are retained independently. Unlabeled MB values are not invented by subtracting from rounded total GB. Thin input-gradient layers retain their actual proportions.

The reconstruction is a **four five-component normalized stacks with absolute labels**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Stack proportions come from all five actual colored segment heights, normalized within each bar. The three printed MB labels and rounded total-GB labels are independent annotations, not used to invent exact MB values for unlabeled segments. Source geometry is quantized in about 0.48 bp increments; thin segments are faithfully retained.

The pinned PDF SHA256 is `33a4e757c19d6ea8d3cca8958fce8fe405e290272e135c99ee66065c775d5bd1`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The reported 33B footprint is 24.7GB, so it does not quite fit a 24GB GPU; the authors identify paged optimizers as necessary for training on that device.
