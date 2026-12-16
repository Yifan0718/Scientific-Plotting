# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2106.09685v1

Expected SHA256: `38a259c1926b724363fcfbd8e5f80fcadf0dd8d9ab6944fea8c00e74fd7590b0`

Page (1-based): 6; complete Figure 2 crop in PDF bp from the top-left: `[110, 394, 501, 518]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q23 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
