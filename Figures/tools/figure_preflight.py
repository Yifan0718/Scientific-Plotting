#!/usr/bin/env python3
"""Read-only file preflight. No aesthetic/scientific judgment or image editing."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", type=Path)
    ap.add_argument("--width-mm", type=float)
    a = ap.parse_args()
    p = a.file.resolve()
    if not p.is_file() or not p.stat().st_size:
        ap.error("file must exist and be non-empty")
    if a.width_mm is not None and a.width_mm <= 0:
        ap.error("--width-mm must be positive")
    report = {"file": str(p), "bytes": p.stat().st_size,
              "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
              "scope": "Technical observations only. Inspect the actual final image and manuscript.",
              "warnings": []}
    suffix = p.suffix.lower()
    if suffix == ".svg":
        root = ET.fromstring(p.read_bytes())
        nodes = list(root.iter())
        texts = [n for n in nodes if n.tag.rsplit("}", 1)[-1] == "text"]
        images = [n for n in nodes if n.tag.rsplit("}", 1)[-1] == "image"]
        external = []
        for n in images:
            href = n.attrib.get("href") or n.attrib.get("{http://www.w3.org/1999/xlink}href", "")
            if not href.startswith("data:"):
                external.append(href)
        report.update(width=root.get("width"), height=root.get("height"),
                      viewBox=root.get("viewBox"), text_nodes=len(texts),
                      image_nodes=len(images), external_images=external,
                      font_families=sorted({n.get("font-family") for n in nodes if n.get("font-family")}))
        if not texts:
            report["warnings"].append("No native text nodes found; confirm editable text/math source.")
        if external:
            report["warnings"].append("External image references require explicit packaging and verification.")
        if images:
            report["warnings"].append("SVG includes raster or image objects; it is not all-vector by extension alone.")
        report["warnings"].append("SVG transforms, CSS, text overlap and visible endpoints require rendered inspection.")
    elif suffix == ".pdf":
        import fitz
        doc = fitz.open(p)
        pages = []
        for i, page in enumerate(doc):
            scale = (a.width_mm / (page.rect.width * 25.4 / 72)) if a.width_mm else 1
            fonts, sizes, out_of_page = [], [], 0
            for font in page.get_fonts(full=True):
                try:
                    embedded = bool(doc.extract_font(font[0])[3])
                except Exception:
                    embedded = None
                fonts.append({"xref": font[0], "type": font[2], "name": font[3], "embedded": embedded})
            for block in page.get_text("dict").get("blocks", []):
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        if span.get("text", "").strip():
                            sizes.append(span["size"] * scale)
                            box = fitz.Rect(span["bbox"])
                            if (box.x0 < -0.5 or box.y0 < -0.5 or
                                box.x1 > page.rect.width + 0.5 or box.y1 > page.rect.height + 0.5):
                                out_of_page += 1
            image_entries = []
            for image in page.get_images(full=True):
                xref, _, width, height = image[:4]
                for rect in page.get_image_rects(xref):
                    if rect.width > 0 and rect.height > 0:
                        image_entries.append({"pixels": [width, height],
                            "effective_dpi_at_requested_width": [
                                round(width / (rect.width * scale / 72), 2),
                                round(height / (rect.height * scale / 72), 2)]})
            pages.append({"page": i + 1,
                          "size_mm": [round(page.rect.width * 25.4 / 72, 3),
                                      round(page.rect.height * 25.4 / 72, 3)],
                          "scale_to_requested_width": scale,
                          "min_extracted_text_pt_after_scale": min(sizes) if sizes else None,
                          "text_spans_outside_page": out_of_page,
                          "fonts": fonts, "images": image_entries})
        report["pages"] = pages
        report["warnings"].append("Text extraction and bounds do not prove glyph correctness, spacing, readability or completeness.")
    elif suffix in (".png", ".jpg", ".jpeg", ".tif", ".tiff"):
        from PIL import Image
        with Image.open(p) as im:
            im.load()
            report.update(pixels=list(im.size), mode=im.mode, format=im.format)
            if a.width_mm:
                report["effective_dpi"] = round(im.width / (a.width_mm / 25.4), 2)
            if "A" in im.getbands():
                report["alpha_extrema"] = list(im.getchannel("A").getextrema())
        report["warnings"].append("Pixel dimensions do not establish the native detail or authenticity of the image.")
    else:
        ap.error("supported: SVG, PDF, PNG, JPEG, TIFF")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except ImportError as e:
        print(json.dumps({"status": "DEPENDENCY_MISSING", "error": str(e),
                          "hint": "PDF requires PyMuPDF; raster images require Pillow."}))
        sys.exit(2)
    except (OSError, ValueError, ET.ParseError) as e:
        print(json.dumps({"status": "ERROR", "error": str(e)}, ensure_ascii=False))
        sys.exit(2)

