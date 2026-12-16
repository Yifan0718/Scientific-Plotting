# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2205.14135v1

Expected SHA256: `be21f20c749ba8443988b479bece93617dd37b214ea9099413f951f756d4104f`

Page (1-based): 26; complete Figure 4 crop in PDF bp from the top-left: `[145, 270, 466, 535]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q22 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
