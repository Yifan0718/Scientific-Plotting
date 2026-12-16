# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2305.18323v1

Expected SHA256: `1847bb42b9efb3a2860ca48edc962ee9c9b7d3e0359887ea596e1b23084de9ff`

Page (1-based): 2; complete Figure 3 crop in PDF bp from the top-left: `[321, 518, 493, 645.2]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q07 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
