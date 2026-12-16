# Q22: FlashAttention: validation perplexity during training

Complete original Figure 4; source PDF page 26. Read scientific_brief.md for the experimental meaning and comparison.md for visual review.

Rebuild offline with `python build.py` in this directory, or `python render.py Q22` from the quantitative directory. Requires Python, NumPy, Matplotlib, PyMuPDF, pdfLaTeX with PGF/standalone/PSNFSS/AMS packages, and pdftocairo/pdffonts. A machine-specific TeX environment JSON may be passed through `--tex-env ./env.json`. The public build source contains no workspace-specific path.

Editable inputs: data.json, data.csv, build.py and the shared render.py, figure.pgf, figure.tex, caption.tex and body.tex. The manuscript proof imports the PGF at its native physical size without scaling.

Original reference: original_reference_recipe.md and verify_source.py.
