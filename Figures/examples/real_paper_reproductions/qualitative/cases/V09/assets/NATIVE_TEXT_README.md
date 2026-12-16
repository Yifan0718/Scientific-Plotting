# Original Japanese prompt text

The source figure labels its eighth input `自転車`, with the English gloss `(bicycle)` on the following line. The three Japanese characters remain exact author input.

`japanese_prompt.tex` is an editable, single-label XeLaTeX source using `fontspec` and **Noto Serif CJK JP** at 8.5 pt. `japanese_prompt.pdf` contains searchable native Unicode text and an embedded font subset. The ordinary figure build uses this PDF through `includegraphics`; it still runs with pdfLaTeX and requires no Japanese TeX packages. `japanese_prompt.png` is a 600-dpi preview rendered directly from that PDF for browser/SVG display. It is not used as the text payload of the publication PDF.

To edit the author-provided string, update the TeX source, build with `xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error japanese_prompt.tex`, regenerate the 600-dpi PNG and update the explicit hashes in `japanese_prompt_metadata.json` and the case `asset_trace.json`. A changed prompt constitutes a source change and requires a new workflow freeze and subsequent reviews. The Noto font is available under the SIL Open Font License 1.1; its actual installed-file SHA is recorded in the metadata. The main package does not redistribute the entire font file.

The asset is an authored text input, separately identified from the 32 scientific image panels. It does not assert that its raster preview is a pixel-identical crop from the original paper.
