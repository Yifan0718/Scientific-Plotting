# Original reference and extraction verification

Primary PDF: https://proceedings.neurips.cc/paper_files/paper/2023/file/91edff07232fb1b55a505a9e9f6c0ff3-Paper-Conference.pdf

Expected SHA256: `a07dfc5ada4ff818c77812dd581065a4e3e40f5736f2f36a97787a66da6e7825`

Page (1-based): 37; complete Figure 12 crop in PDF bp from the top-left: `[108, 474, 504, 611]`.

Run `python verify_source.py ./pinned-paper.pdf --render` to verify the exact source bytes and selected vector commands, then render the reference excerpt. The script does not download or embed the original paper. Printed-annotation cases retain their word positions in extraction.json. All selected source paths use page-level PyMuPDF indices; calibration definitions and provenance are in extraction.json.

The shared extract_from_pdf.py recovers this case from the pinned PDF and compares every resulting data field: from the quantitative directory, run `python extract_from_pdf.py Q13 ./pinned-paper.pdf --output recovered.json`. No original screenshot is used in the reconstructed figure.
