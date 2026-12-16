# Original reference and extraction verification

Primary PDF: https://proceedings.mlr.press/v119/chen20j/chen20j.pdf

Expected SHA256: `cc620e511bafe8b4b11ca3415f6d7bcf127a05818087bfa49905de3a2e50bc2d`

Page (1-based): 4; complete Figure 5 crop in PDF bp from the top-left: `[306, 323, 554, 469]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q02 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
