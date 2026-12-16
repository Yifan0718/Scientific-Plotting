# Q25 — QLoRA: quantization accuracy and memory budget

## Scientific question

How do NormalFloat and double quantization affect zero-shot accuracy for a given model-storage budget?

## What the original study did and what the figure supports

The comparison evaluates four-bit LLaMA models at four sizes using Float, NormalFloat and NormalFloat plus double quantization. Mean zero-shot accuracy aggregates the source downstream tasks, including Winogrande, HellaSwag, PIQA and ARC. The horizontal budget includes storage overhead for quantization constants; double quantization therefore shifts the model-size points to lower bit budgets. The x values must not be forced to match the other datatypes merely because the base model has the same parameter count.

Source: [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314v1), arXiv 2305.14314v1; Figure 3, PDF page 6. Caption and relevant experimental context were read on PDF pages 5, 6, 7.

## Full-figure mapping and visual decisions

All twelve observations and three curves remain on a logarithmic total-model-bit axis. The small but meaningful horizontal differences are recovered with log calibration. Distinct markers preserve method identity when accuracy values are close.

The reconstruction is a **three-series log-memory accuracy tradeoff**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Four LLaMA sizes per datatype. The x axis includes quantization overhead, so NF4+DQ points are shifted in memory budget and are not forced to match the other x values. Logarithmic x calibration.

The pinned PDF SHA256 is `33a4e757c19d6ea8d3cca8958fce8fe405e290272e135c99ee66065c775d5bd1`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The mean is over Winogrande, HellaSwag, PiQA, Arc-Easy and Arc-Challenge. The authors report significantly better bit-for-bit accuracy with NormalFloat than regular four-bit Float; double quantization reduces memory without degrading performance and helps fit 33B/65B models on 24GB/48GB GPUs. Significantly preserves the original degree of emphasis and adds no statistical-test claim.
