# Complete original reference

Obtain the fixed primary PDF: https://proceedings.mlr.press/v97/tan19a/tan19a.pdf. Verify SHA256 `f82da3f7dfb827fe701fae2088f3653e17cb3216ef61111be1167f01dcc92137`. Display PDF page 1, crop `[305, 175, 545, 360]` in top-left PDF bp; this includes the complete Figure 1.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q30 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
