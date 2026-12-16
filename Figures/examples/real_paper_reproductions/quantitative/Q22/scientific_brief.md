# Q22 — FlashAttention: validation perplexity during training

## Scientific question

Does replacing the attention implementation preserve the GPT-2 validation-loss trajectory under the source training setup?

## What the original study did and what the figure supports

The appendix trains GPT-2 small and medium on OpenWebText for 400k steps, comparing the HuggingFace attention implementation with FlashAttention under matched model/training configurations. The reported setup uses AdamW, mixed precision, effective batch size 512 and eight A100 40GB GPUs; learning rates differ by model size. The authors confirm that FlashAttention yields the same validation curves as the HuggingFace baseline for both model sizes; their trajectories almost overlap, preserving the same training behavior. All recorded local fluctuations remain.

Source: [FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135v1), arXiv 2205.14135v1; Figure 4, PDF page 26. Caption and relevant experimental context were read on PDF pages 24, 25, 26.

## Full-figure mapping and visual decisions

All 1132 stored path vertices across four validation curves remain. The original vector chart has slightly unequal spacing of its 100k/200k/300k grid anchors; the data trace records piecewise graphical calibration rather than presenting those positions as raw training-log step indices. For display, the last interval uses the shared end of the four paths and the 400k training duration in Section E.2 as a fourth anchor. The mapping after 300k is 300000 + (x - 300000) * 100000 / (x_end - 300000); all earlier coordinates, all 1,132 y values and the extracted files remain unchanged. The paired trajectories receive direct Small and Medium labels. Solid lines identify HuggingFace and dashed lines identify FlashAttention, so model size and implementation remain recoverable in grayscale and color-vision variants.

The reconstruction is a **four densely sampled validation trajectories**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

Every stored polyline vertex is retained, including the visible medium-model spike. The four paths extend slightly above the displayed top axis because clipping happens at render time; the redraw uses the original 10–30 visible range. The paper reports 400k training steps; tick positions in the source PDF are slightly irregular, so exact raw step identities cannot be inferred.

The pinned PDF SHA256 is `be21f20c749ba8443988b479bece93617dd37b214ea9099413f951f756d4104f`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

Validation uses one randomly chosen 0.5% OpenWebText holdout shared by all models, preserving the source evaluation identity.
