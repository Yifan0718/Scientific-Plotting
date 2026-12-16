# Complete original reference

Obtain the fixed primary PDF: https://arxiv.org/pdf/1412.6980v9. Verify SHA256 `eab9c73ae2ceda884b94830bda99312254bac4806f6c9f045cbab90721ecda31`. Display PDF page 7, crop `[118, 365, 468, 537]` in top-left PDF bp; this includes the complete Figure 3.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q32 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
