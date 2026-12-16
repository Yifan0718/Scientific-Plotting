# Complete original reference

Obtain the fixed primary PDF: https://arxiv.org/pdf/1510.00149v5. Verify SHA256 `248044bef68e27e22384583a39d0bee743fd614d00e88a8dda6b331b5fd218d3`. Display PDF page 9, crop `[116, 50, 496, 143]` in top-left PDF bp; this includes the complete Figure 9.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q38 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
