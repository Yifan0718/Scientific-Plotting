#!/usr/bin/env python3
"""Measure visible exterior margins of native figure PDFs at a declared DPI.

This measures the exported canvas, not node padding or manuscript placement.
Without --minimum-outer-mm the report is measurement-only. A threshold is a
project contract, not a publisher rule. Deliberate full-bleed images use a
different contract and should be audited separately.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import fitz
import numpy as np


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(path: Path, dpi: int, white_threshold: int) -> dict:
    with fitz.open(path) as document:
        if len(document) != 1:
            raise ValueError(f"Expected a one-page native figure PDF: {path}")
        page = document[0]
        pixmap = page.get_pixmap(dpi=dpi, alpha=False, colorspace=fitz.csRGB)
        pixels = np.frombuffer(pixmap.samples, dtype=np.uint8).reshape(pixmap.height, pixmap.width, 3)
        yy, xx = np.where(np.min(pixels, axis=2) < white_threshold)
        if xx.size == 0:
            raise ValueError(f"No visible figure content at threshold {white_threshold}: {path}")
        distances = [int(xx.min()), int(yy.min()), pixmap.width - 1 - int(xx.max()), pixmap.height - 1 - int(yy.max())]
        margins = {key: round(value * 25.4 / dpi, 4) for key, value in zip(("left", "top", "right", "bottom"), distances)}
        spans = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    if span["text"].strip():
                        spans.append({"text": span["text"], "font": span["font"], "size_pdf_pt": round(span["size"], 4),
                                      "flags": span["flags"], "bbox_pdf_pt": [round(v, 4) for v in span["bbox"]]})
        return {"path": str(path.resolve()), "sha256": digest(path), "canvas_mm": [round(v * 25.4 / 72, 4) for v in (page.rect.width, page.rect.height)],
                "visible_outer_margin_mm": margins, "ink_pixels": int(xx.size), "raster_size_px": [pixmap.width, pixmap.height],
                "render_rgb_sha256": hashlib.sha256(pixmap.samples).hexdigest(), "text_spans": spans}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiled", type=Path, help="Directory with case/figure.pdf files")
    parser.add_argument("--pdf", type=Path, action="append", default=[])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--white-threshold", type=int, default=250)
    parser.add_argument("--minimum-outer-mm", type=float)
    args = parser.parse_args()
    if args.dpi < 144 or not 1 <= args.white_threshold <= 255:
        parser.error("Use DPI >= 144 and a white threshold in 1..255.")
    if args.minimum_outer_mm is not None and args.minimum_outer_mm < 0:
        parser.error("The minimum margin must be non-negative.")
    paths = list(args.pdf)
    if args.compiled:
        paths.extend(sorted(args.compiled.glob("*/figure.pdf")))
    if not paths:
        parser.error("No figure PDFs found; specify --compiled or --pdf.")
    paths = list(dict.fromkeys(path.resolve(strict=True) for path in paths))
    cases = [measure(path, args.dpi, args.white_threshold) for path in paths]
    # One rendered pixel accounts for antialiasing/edge quantization. It is
    # recorded explicitly; no project threshold is silently relaxed otherwise.
    tolerance = 25.4 / args.dpi
    failures = []
    if args.minimum_outer_mm is not None:
        for case in cases:
            for edge, margin in case["visible_outer_margin_mm"].items():
                if margin + tolerance < args.minimum_outer_mm:
                    failures.append({"path": case["path"], "edge": edge, "observed_mm": margin})
    report = {"status": "FAIL_OUTER_MARGIN" if failures else ("PASS_OUTER_MARGIN_CONTRACT" if args.minimum_outer_mm is not None else "MEASURED_ONLY"),
              "scope": "Native PDF canvas and visible exterior margins. Internal spacing and manuscript-page quality require visual review.",
              "dpi": args.dpi, "white_threshold": args.white_threshold, "minimum_outer_mm": args.minimum_outer_mm,
              "raster_quantization_tolerance_mm": tolerance, "cases": cases, "failures": failures}
    output = args.output.expanduser().resolve()
    if output in paths:
        parser.error("The output report must not replace an input PDF.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": report["status"], "figures": len(cases), "failures": len(failures), "report": str(output)}))
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
