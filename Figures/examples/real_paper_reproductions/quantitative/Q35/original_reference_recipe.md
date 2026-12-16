# Complete original reference

Obtain the fixed primary PDF: https://openaccess.thecvf.com/content_ICCV_2019/papers/Howard_Searching_for_MobileNetV3_ICCV_2019_paper.pdf. Verify SHA256 `800ff1b4bb08e31daa77f6e5ca05eb091f50f2c5f1648e6a5916feb4625b2cea`. Display PDF page 7, crop `[49, 275, 285, 387]` in top-left PDF bp; this includes the complete Figure 9.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q35 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
