# Original reference and extraction verification

Primary PDF: https://proceedings.neurips.cc/paper_files/paper/2023/file/871ed095b734818cfba48db6aeb25a62-Paper-Conference.pdf

Expected SHA256: `b9ee5aca6c48dd8a6ef25a14a0c812a3bcda9b2958c58388a65615baf2b7ceb2`

Page (1-based): 10; complete Figure 6 crop in PDF bp from the top-left: `[282, 413, 506, 572]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q19 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
