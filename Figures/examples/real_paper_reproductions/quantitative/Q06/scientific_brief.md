# Q06 — MoCo: dictionary size and linear evaluation

## Scientific question

Can a momentum-updated queue improve representation learning as the contrastive dictionary grows?

## What the original study did and what the figure supports

MoCo uses a queue of encoded examples and a momentum-updated key encoder to maintain a large, more consistent dictionary without requiring the entire dictionary in the current mini-batch. Figure 3 compares MoCo, a memory-bank approach and end-to-end training using ResNet-50 and the same pretext task; only the contrastive-loss mechanism changes. The first two have six dictionary sizes, while end-to-end training has only three published points. The caption distinguishes dictionary size K from the K−1 negatives in the end-to-end setting.

Source: [Momentum Contrast for Unsupervised Visual Representation Learning](https://openaccess.thecvf.com/content_CVPR_2020/html/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.html), official publisher/author PDF, SHA256 pinned; Figure 3, PDF page 5. Caption and relevant experimental context were read on PDF pages 3, 4, 5.

## Full-figure mapping and visual decisions

All fifteen explicitly annotated accuracies are retained. The logarithmic dictionary axis, three method identities and differing observed ranges remain. Labels near the closely spaced end-to-end/MoCo markers are offset in opposite directions.

The reconstruction is a **three-series log-axis line chart**. It counts as one complete original figure, with no style, size, cropping or panel variants counted as extra cases. Scientific numbers and precise labels are separate from visual presentation: data.json supplies the measurements, editable PGF supplies the geometry, and pdfLaTeX typesets text using the shared paper font authority.

## Data authority and extraction

All fifteen values are printed beside source markers (Figure 3); exact transcription. K is dictionary size; end-to-end uses K−1 negatives. No extrapolation beyond the three published end-to-end markers.

The pinned PDF SHA256 is `69e11f076c82bb046cdb5efeec4ecc779fef00a6e67c0da6991dd6416d0a6871`. The extraction recipe uses page coordinates in PDF bp with a top-left origin. For vector-derived observations, selected source paths and calibration anchors are recorded verbatim in extraction.json; they reproduce the published graphic rather than claim access to unrounded author logs. Printed numeric annotations are separately identified. data.csv provides a flat numeric audit index alongside the structured data.json.

## Reading the original comparison

PDF p. 5, Figure 3 and associated ablation: All three mechanisms benefit from larger dictionaries. At small K, end-to-end training performs similarly to MoCo, but its dictionary size is bounded by the mini-batch size. MoCo uses a queue and a momentum encoder to keep a large, consistent dictionary. At K=65,536, MoCo reaches 60.6% versus 58.0% for the memory bank. This 2.6-point gap supports the authors' hypothesis that memory-bank keys from past encoder states are less consistent.
