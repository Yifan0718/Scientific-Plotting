# Complete original reference

Obtain the fixed primary PDF: https://proceedings.mlr.press/v37/ioffe15.pdf. Verify SHA256 `f2eb20b4e97409aef516a6506ea76c7c051860eeded3006a6d9687c364847b27`. Display PDF page 6, crop `[53, 64, 293, 133]` in top-left PDF bp; this includes the complete Figure 1.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q31 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
