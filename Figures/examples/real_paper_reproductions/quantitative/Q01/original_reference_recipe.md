# Original reference and extraction verification

Primary PDF: https://proceedings.mlr.press/v202/li23q/li23q.pdf

Expected SHA256: `d59913d16edf1dc7e661ca3510c6efaa2b001146840d2e464a7fde980d088dd2`

Page (1-based): 7; complete Figure 5 crop in PDF bp from the top-left: `[54, 254, 291, 375]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q01 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
