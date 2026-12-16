# Complete original reference

Obtain the fixed primary PDF: https://arxiv.org/pdf/1711.05101v3. Verify SHA256 `9d5af48931e773d6983d167e15c06ef594475b751c1f263827f5ed3c7a00d0d8`. Display PDF page 14, crop `[207, 89, 397, 236]` in top-left PDF bp; this includes the complete SuppFigure 1.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q37 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
