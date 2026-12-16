# Q20 — FlashAttention: IO, tiling and sparsity

## Scientific question

Why can an attention implementation with more arithmetic still run faster, and how do block size and sparsity affect runtime?

## What the original study did and what the figure supports

FlashAttention reduces data movement between high-bandwidth GPU memory and on-chip SRAM through tiling and recomputation. The left table compares total operations, HBM traffic and runtime; the higher operation count coexists with much lower memory traffic. The middle panel varies block size and uses distinct units for HBM accesses and forward runtime. The right panel compares sparse attention runtime with a dense FlashAttention baseline as nonzero-block percentage increases. The source benchmark uses the specified A100/GPT-2-medium configuration rather than an abstract hardware-independent complexity curve.

Source: [FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135v1), arXiv 2205.14135v1; Figure 2, PDF page 6. Caption and relevant experimental context were read on PDF pages 5, 6.

## Full-figure mapping and visual decisions

All three original components are preserved as one case: three-by-two table, two block-size curves with separate axes, nine-point sparsity curve and the dense horizontal reference. Colors bind each middle-panel curve to its own unit. Neither the table nor a subplot is counted separately.

The reconstruction is a **complete table plus dual-axis and sparsity curves**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

All three original components retained. The table uses exact printed values; the middle panel has separate GB/ms axes; the right dashed dense-attention baseline is recovered from its horizontal vector path. The right x positions are multiples of ten percent, confirmed by original geometry.

The pinned PDF SHA256 is `be21f20c749ba8443988b479bece93617dd37b214ea9099413f951f756d4104f`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The source Figure 2 left runtime is forward plus backward. Left and middle use sequence length 1,024, head dimension 64, 16 heads and batch 64 on A100; the right panel uses sequence length 4K.

## Source-specific comparison to preserve

Figure 2 on PDF p. 6: HBM access is the primary driver of runtime. Reducing these accesses improves runtime up to a point; the block-sparse variant gives a speedup proportional to sparsity at 4K.
