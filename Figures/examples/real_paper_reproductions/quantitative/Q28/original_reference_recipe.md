# Original reference and extraction verification

Primary PDF: https://arxiv.org/pdf/2111.07832v3

Expected SHA256: `fdfe7d26e8721c160cde5b4105975fb7baa3133669d2145857eeaf4b863c463f`

Page (1-based): 21; complete Figure 12 crop in PDF bp from the top-left: `[316, 85, 494, 222]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q28 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
