# Q21 — FlashAttention: runtime and memory scaling

## Scientific question

Where do exact and approximate attention methods differ in wall-clock runtime and memory as sequence length grows?

## What the original study did and what the figure supports

The benchmark compares forward-plus-backward attention runtime and memory footprint on an A100 40GB GPU, including the source dropout and masking setup. PyTorch, Megatron, Linformer, OpenAI Sparse Attention, dense FlashAttention and block-sparse FlashAttention have different cost profiles. The runtime panel uses logarithmic axes; the memory panel uses a linear sequence axis. Each curve stops at the longest sequence shown for that method. Runtime crossover annotations and approximately 20x/2x memory comparisons are part of the original argument.

Source: [FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135v1), arXiv 2205.14135v1; Figure 3, PDF page 9. Caption and relevant experimental context were read on PDF pages 8–10.

## Full-figure mapping and visual decisions

Both complete panels and all twelve method/panel series remain. Every original endpoint is retained without extrapolation. Dashed and dotted line encodings keep the nearly coincident memory curves distinguishable. The 4K label names PyTorch and FlashAttention; the 64K arrow connects Linformer to FlashAttention. Both labels use the ratios of the two series at the same sequence length. The labels and crossover pointers are annotations, not additional measured data.

The reconstruction is a **two-panel six-method scaling comparison**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

The runtime panel is log–log; the memory panel has a linear sequence axis. All six methods retain all published endpoints. Truncated baseline series are not extrapolated. Dotted black FlashAttention overlaps dashed green block-sparse memory; line encodings preserve both identities.

The pinned PDF SHA256 is `be21f20c749ba8443988b479bece93617dd37b214ea9099413f951f756d4104f`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Restored source scope and contribution

The benchmark uses an A100 40GB GPU with dropout and a padding mask. FlashAttention is significantly faster than exact attention, up to 3 times faster than PyTorch, and faster than approximate or sparse attention at short sequence lengths. Block-sparse FlashAttention is fastest across the evaluated lengths. These are the authors' comparative runtime conclusions, with significantly retaining their degree of emphasis rather than asserting a statistical test.

## Source-specific comparison to preserve

Section 4.3 on PDF p. 10, interpreting Figure 3: FlashAttention and block-sparse FlashAttention have the same memory footprint and it grows linearly with sequence length. The ratios refer to exact attention baselines (up to 20 times) and Linformer (twice at 64K), respectively.
