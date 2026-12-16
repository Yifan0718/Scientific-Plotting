# Q23 — LoRA: accuracy versus trainable parameters

## Scientific question

How does downstream accuracy change as different adaptation methods use more trainable parameters?

## What the original study did and what the figure supports

The study adapts GPT-3 175B to WikiSQL and MultiNLI matched using full finetuning, embedding prefixes, layer prefixes and LoRA. The horizontal axis is log10 of the number of trainable parameters, not total model size. Full finetuning is a single point; the other methods have several adaptation configurations. The original smooth dashed curves summarize the authors' displayed trends and are not individual experimental runs. LoRA achieves high accuracy with a small trainable fraction, while increasing prefix size does not monotonically improve the two tasks.

Source: [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685v1), arXiv 2106.09685v1; Figure 2, PDF page 6. Caption and relevant experimental context were read on fixed-version PDF pages 5, 6, 14 and 15: Figure 2 and its discussion are on page 6, GPT-3 training hyperparameters are in Table 7 on page 14, and Appendix E.1 / Table 9 on page 15 gives the plotted adaptation configurations.

## Full-figure mapping and visual decisions

Both original panels and every observed marker remain. Marker centers are reconstructed from complete path commands, avoiding a PyMuPDF bounding-box issue for plus signs. The source dashed polylines are stored separately and replayed directly; no new regression or interpolation model is fitted.

The reconstruction is a **two-panel parameter-efficiency scatter with source guides**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Marker observations and the original authors' smooth dashed visual guides are stored separately. The 100-point source guide polylines are reproduced without fitting a new model. X is log10 of trainable parameters, not parameter millions; both panels are retained.

The pinned PDF SHA256 is `38a259c1926b724363fcfbd8e5f80fcadf0dd8d9ab6944fea8c00e74fd7590b0`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

For GPT-3 175B adaptation on WikiSQL and MultiNLI matched, the authors conclude that LoRA has better scalability and task performance than the compared adaptation methods.

## Source-specific comparison to preserve

Section 5.2 on PDF p. 6: the significant performance drop occurs above 256 special tokens for PrefixEmbed or above 32 for PrefixLayer. These are strict thresholds, not the first measured token counts with lower scores.
