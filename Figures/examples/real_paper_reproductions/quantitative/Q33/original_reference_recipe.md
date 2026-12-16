# Complete original reference

Obtain the fixed primary PDF: https://arxiv.org/pdf/2001.08361v1. Verify SHA256 `a41bd7877fd1a6bcbba096b2619618bd2f90e02488f2365644903eb2f7c6a494`. Display PDF page 15, crop `[198, 280, 416, 420]` in top-left PDF bp; this includes the complete Figure 13.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q33 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
