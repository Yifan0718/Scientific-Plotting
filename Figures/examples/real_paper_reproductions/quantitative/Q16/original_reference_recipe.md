# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2304.07193v2

Expected SHA256: `3add205547f3ece5fb1ac7a91720aa9fabf02d9cde29a096643ff022449f3e91`

Page (1-based): 10; complete Figure 6 crop in PDF bp from the top-left: `[143, 348, 469, 473]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q16 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
