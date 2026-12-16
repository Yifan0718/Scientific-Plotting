# Q01 — BLIP-2: representation-learning ablation

## Scientific question

Does representation pretraining of the Q-Former help bridge frozen vision and language models before generative learning?

## What the original study did and what the figure supports

BLIP-2 trains a lightweight querying transformer in two stages while keeping the large image encoder and language model frozen. Figure 5 removes the first, vision-language representation-learning stage and measures zero-shot VQAv2 accuracy during subsequent generative training. Both panels use ViT-G; the language models are OPT-6.7B and FlanT5-XL. The separation between curves is especially large for OPT. These are checkpoints from the displayed training schedule, not repeated-run uncertainty estimates.

Source: [BLIP-2: Bootstrapping Language-Image Pre-training with Frozen Image Encoders and Large Language Models](https://proceedings.mlr.press/v202/li23q.html), official publisher/author PDF, SHA256 pinned; Figure 5, PDF page 7. Caption and relevant experimental context were read on PDF pages 3, 4, 7.

## Full-figure mapping and visual decisions

Two panels, four series, five checkpoints per series, the two language-model identities, and each panel's original vertical range are retained. Different markers supplement color. A shared external legend prevents overlap with the low OPT ablation curve.

The reconstruction is a **two-panel learning curves**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Iterations are the five labeled x positions; the two panels have different y ranges.

The pinned PDF SHA256 is `d59913d16edf1dc7e661ca3510c6efaa2b001146840d2e464a7fde980d088dd2`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF p. 7, Figure 5 and adjoining text: BLIP-2 connects a frozen image encoder and a frozen language model through a trainable Q-Former. Without first-stage vision--language representation learning, the Q-Former fails to bridge the modality gap during generative training. Zero-shot VQAv2 accuracy is significantly lower for both language models. OPT-6.7B in particular suffers catastrophic forgetting: its performance deteriorates sharply as training proceeds.
