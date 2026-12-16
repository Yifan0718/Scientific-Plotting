# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2305.14314v1

Expected SHA256: `33a4e757c19d6ea8d3cca8958fce8fe405e290272e135c99ee66065c775d5bd1`

Page (1-based): 22; complete Figure 4 crop in PDF bp from the top-left: `[224, 205, 386, 340]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q26 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
