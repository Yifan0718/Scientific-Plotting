# Complete original reference

Obtain the fixed primary PDF: https://arxiv.org/pdf/1706.02677v2. Verify SHA256 `761b87763b59e48c090d0ace419613ae18040acbcbccf1973a25ec5b744b6f33`. Display PDF page 1, crop `[306, 228, 551, 361]` in top-left PDF bp; this includes the complete Figure 1.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q34 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
