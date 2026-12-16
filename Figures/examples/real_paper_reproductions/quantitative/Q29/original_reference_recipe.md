# Complete original reference

PDF: https://proceedings.mlr.press/v70/guo17a/guo17a.pdf
SHA256: `df7c93f97204f8a3c2b10f6d5bf5265baac25f00c1ae3b473a3e1dbc102dacb2`
Page 8, complete Figure 4 crop: `[51, 59, 547, 222]` PDF bp from top-left.

`python verify_source.py ./pinned-paper.pdf --render` verifies source bytes and all selected vector commands and recreates the full reference. From the quantitative root, `python extract_extra.py Q29 ./pinned-paper.pdf --output recovered.json` reproduces every numeric data field. Rendering Q29 itself reads only packaged data and TeX, not the paper.
