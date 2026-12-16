# Complete original reference

Obtain the fixed primary PDF: https://openaccess.thecvf.com/content_ICCV_2017/papers/Lin_Focal_Loss_for_ICCV_2017_paper.pdf. Verify SHA256 `957060a5139b26ff4a41af8af84ad6be57495f11e349b805f48a1ecbdfc8cc6f`. Display PDF page 1, crop `[51, 196, 288, 342]` in top-left PDF bp; this includes the complete Figure 1.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q39 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
