# Complete original reference

Obtain the fixed primary PDF: https://openaccess.thecvf.com/content_cvpr_2017/papers/Huang_Densely_Connected_Convolutional_CVPR_2017_paper.pdf. Verify SHA256 `94d6252e5508eb047be64bbc7bd095a46064d0b51fc73206d9591578477aaee1`. Display PDF page 6, crop `[244, 62, 544, 171]` in top-left PDF bp; this includes the complete Figure 3.

Run `python verify_source.py ./pinned.pdf --render` to verify the exact vector paths and render the reference. From the quantitative directory, `python extract_extra.py Q40 ./pinned.pdf` independently recovers every data field. Rendering the new figure is offline and needs only packaged data, with no original paper or network access.
