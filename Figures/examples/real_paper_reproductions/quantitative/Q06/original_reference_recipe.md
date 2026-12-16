# Original reference and extraction verification

Primary PDF: https://openaccess.thecvf.com/content_CVPR_2020/papers/He_Momentum_Contrast_for_Unsupervised_Visual_Representation_Learning_CVPR_2020_paper.pdf

Expected SHA256: `69e11f076c82bb046cdb5efeec4ecc779fef00a6e67c0da6991dd6416d0a6871`

Page (1-based): 5; complete Figure 3 crop in PDF bp from the top-left: `[307, 65, 546, 185]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q06 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
