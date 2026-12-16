#!/usr/bin/env python3
"""Extract DUSt3R Image7 with its published clipping and native soft mask.

The author draws Image7 at MCID 2 and then two opaque white vector masks at
MCID 3/4. This utility renders only MCID 2 as RGBA. It records the original
white-mask rectangles for separate, un-stroked vector fills in the final
composition. It never extends the original Form clipping or edits image pixels.
"""
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
import argparse
import hashlib
import io
import json
import fitz
from PIL import Image

EXPECTED_PDF_SHA256 = "ecc0405513c126c362effd497cc4e75798e794f74082dae56baf2b0f4715db2f"
EXPECTED_PNG_SHA256 = "36125ec01ab2dae62016dd3e4adbc5cbd3c560b9588113c39dbe818249090a77"
EXPECTED_INNER_STREAM_SHA256 = "723ad185accf316d942a3ffb3a89c5166416e22f92b65fee7a0a8a7372c00646"
EXPECTED_SELECTED_STREAM_SHA256 = "e56fba3f5ca48ef4d9ca432d4fa4344a90424c34116c09285ba42b8e849b5cec"
PAGE_1BASED = 6
INNER_FORM_XREF = 459
OUTER_FORM_XREF = 460
SOURCE_IMAGE_XREF = 520
SOURCE_SOFT_MASK_XREF = 521
REGION = (201.5, 72.0, 328.75, 154.0)
SCALE = 12


def sha(data):
    return hashlib.sha256(data).hexdigest()


def vector_masks(page, original_stream):
    """Prove source fills and map their exact authored decimal coordinates."""
    masks = []
    for mcid, coordinates in (
        (3, ("667.68", "496.8", "25.44", "9.84")),
        (4, ("855", "447.48", "25.56", "9.84")),
    ):
        command = " ".join(coordinates) + " re"
        assert command.encode("ascii") in original_stream
        x, y, w, h = map(Decimal, coordinates)
        scale = Decimal(".3013")
        left = Decimal("53.818") + scale * x
        right = Decimal("53.818") + scale * (x + w)
        top = Decimal("792") - (Decimal("638.649") + scale * (y + h - Decimal("270")))
        bottom = Decimal("792") - (Decimal("638.649") + scale * (y - Decimal("270")))
        source_rect = list(map(float, (left, top, right, bottom)))
        matches = [
            d for d in page.get_drawings()
            if d["type"] == "f"
            and d.get("fill") == (1.0, 1.0, 1.0)
            and d.get("fill_opacity") == 1.0
            and d.get("color") is None
            and max(abs(a - b) for a, b in zip(d["rect"], source_rect)) < .0001
        ]
        assert len(matches) == 1, ("Original white vector mask not found", mcid)
        target = [
            Decimal("51.99") + (left - Decimal("201.5")) * Decimal(".36"),
            Decimal("5") + (top - Decimal("72")) * Decimal(".36"),
            Decimal("51.99") + (right - Decimal("201.5")) * Decimal(".36"),
            Decimal("5") + (bottom - Decimal("72")) * Decimal(".36"),
        ]
        assert REGION[0] <= source_rect[0] < source_rect[2] <= REGION[2]
        assert REGION[1] <= source_rect[1] < source_rect[3] <= REGION[3]
        masks.append({
            "mcid": mcid,
            "source_inner_form_rect_xywh": list(map(float, (x, y, w, h))),
            "source_page_rect_top_left_xyxy": source_rect,
            "source_get_drawings_rect_top_left_xyxy": list(matches[0]["rect"]),
            "source_path_type": "f",
            "source_fill_rgb": [1.0, 1.0, 1.0],
            "source_fill_opacity": 1.0,
            "source_stroke": None,
            "target_rect_mm_xyxy": list(map(float, target)),
            "drawing_operation": {
                "type": "rect",
                "x": float(target[0]), "y": float(target[1]),
                "w": float(target[2] - target[0]), "h": float(target[3] - target[1]),
                "color": "#FFFFFF", "width": 0, "fill": "#FFFFFF",
            },
        })
    return masks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-pdf", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    assert args.source_pdf.is_file()
    assert not args.output.exists() and not args.receipt.exists()
    assert args.output.resolve() != args.receipt.resolve()
    original = args.source_pdf.read_bytes()
    assert sha(original) == EXPECTED_PDF_SHA256, "Unexpected primary PDF bytes"
    started = datetime.now(timezone.utc).isoformat()
    doc = fitz.open(stream=original, filetype="pdf")
    page = doc[PAGE_1BASED - 1]
    before = doc.xref_stream(INNER_FORM_XREF)
    assert sha(before) == EXPECTED_INNER_STREAM_SHA256
    assert "/BBox [ 0 0 960 540 ]" in doc.xref_object(INNER_FORM_XREF)
    masks = vector_masks(page, before)
    start_marker, stop_marker = b"/P <</MCID 2>>", b"/P <</MCID 3>>"
    assert before.count(start_marker) == before.count(stop_marker) == 1
    selected = before[before.index(start_marker):before.index(stop_marker)]
    assert sha(selected) == EXPECTED_SELECTED_STREAM_SHA256
    assert b"/Image7 Do Q" in selected and b" EMC" in selected
    assert b"/Image6 Do" not in selected and b"MCID 3" not in selected and b"MCID 4" not in selected
    preserved = {
        xref: (doc.xref_object(xref), doc.xref_stream(xref))
        for xref in (OUTER_FORM_XREF, SOURCE_IMAGE_XREF, SOURCE_SOFT_MASK_XREF)
    }
    assert preserved[OUTER_FORM_XREF][1] == b"q\n1 0 0 1 0 -270 cm\n/Im7 Do\nQ\n"
    assert "/BBox [ 0 0 919.998 269.999 ]" in preserved[OUTER_FORM_XREF][0]
    assert "/SMask 521 0 R" in preserved[SOURCE_IMAGE_XREF][0]
    # Only the selected authored drawing stream changes in this memory copy.
    # The author masks remain separate vector operations in the composition.
    doc.update_stream(INNER_FORM_XREF, selected)
    assert "/BBox [ 0 0 960 540 ]" in doc.xref_object(INNER_FORM_XREF)
    for xref, (obj, data) in preserved.items():
        assert doc.xref_object(xref) == obj and doc.xref_stream(xref) == data
    pix = page.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), clip=fitz.Rect(REGION), alpha=True)
    image = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")
    assert image.size == (1527, 984) and (pix.x, pix.y) == (2418, 864)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output, optimize=True)
    assert sha(args.output.read_bytes()) == EXPECTED_PNG_SHA256, (
        "Use the recorded PyMuPDF 1.26.6 / MuPDF 1.26.11 renderer and AA level 8 "
        "for exact asset reproduction"
    )
    alpha = image.getchannel("A")
    left_pixels = sum(value != 0 for value in alpha.crop((0, 0, 178, image.height)).tobytes())
    assert left_pixels > 0
    assert alpha.getbbox() == (91, 6, 1524, 977)
    assert sha(args.source_pdf.read_bytes()) == EXPECTED_PDF_SHA256
    record = {
        "status": "ORIGINAL_VISIBLE_IMAGE7_LAYER_EXTRACTED_WITH_VECTOR_MASK_GEOMETRY",
        "started_at_utc": started, "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_pdf_path": str(args.source_pdf.resolve()), "source_pdf_sha256": EXPECTED_PDF_SHA256,
        "source_page_1based": PAGE_1BASED, "source_form_xref": INNER_FORM_XREF,
        "source_inner_form_stream_sha256": sha(before), "selected_inner_form_stream_sha256": sha(selected),
        "selected_original_commands_latin1": selected.decode("latin1"),
        "excluded_raster_objects": [
            "MCID 0: opaque white background",
            "MCID 1: RGB/depth/confidence grid, reproduced separately",
            "MCID 3/4: authored white fills, reproduced as separate vector operations",
        ],
        "retained_raster_objects": ["MCID 2: Image7 with native SMask and original Form clipping"],
        "vector_masks": masks,
        "outer_form_xref": OUTER_FORM_XREF, "outer_form_object": preserved[OUTER_FORM_XREF][0],
        "outer_form_stream_sha256": sha(preserved[OUTER_FORM_XREF][1]),
        "source_image_xref": SOURCE_IMAGE_XREF, "source_soft_mask_xref": SOURCE_SOFT_MASK_XREF,
        "source_image_stream_sha256": sha(preserved[SOURCE_IMAGE_XREF][1]),
        "source_soft_mask_stream_sha256": sha(preserved[SOURCE_SOFT_MASK_XREF][1]),
        "outer_clip_and_transform_unchanged": True,
        "source_image_object_unchanged": True, "source_soft_mask_unchanged": True,
        "bbox_pdf_pt": list(REGION), "scale": SCALE, "alpha": True,
        "pixel_origin": [pix.x, pix.y], "dimensions": list(image.size), "mode": "RGBA",
        "output_path": str(args.output.resolve()), "output_png_sha256": sha(args.output.read_bytes()),
        "rgb_pixel_sha256": sha(image.convert("RGB").tobytes()),
        "rgba_pixel_sha256": sha(image.tobytes()), "alpha_pixel_sha256": sha(alpha.tobytes()),
        "nontransparent_bbox_pixels": list(alpha.getbbox()),
        "nontransparent_pixels_left_of_old_216_3pt_cut": left_pixels,
        "composition": {
            "x_mm": 51.99, "y_mm": 5, "width_mm": 45.81, "height_mm": 29.52,
            "scale_mm_per_source_pdf_point": .36, "image_node_outer_sep_pt": 0,
            "layer_order": "Six pair maps, Image7 cloud, then MCID 3/4 opaque white vector fills.",
        },
        "runtime": {"pymupdf": fitz.VersionBind, "mupdf": fitz.VersionFitz, "aa": fitz.TOOLS.show_aa_level()},
        "source_file_modified": False, "scientific_pixels_generated_or_retouched": False,
        "geometry_beyond_original_pdf_clipping_revealed": False,
        "formal_review_credit": 0, "quality_approval": False,
        "note": "Source extraction and geometry proof only; composed visual acceptance is separate.",
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)
    with args.receipt.open("x", encoding="utf-8") as output:
        json.dump(record, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({key: record[key] for key in (
        "status", "output_path", "output_png_sha256", "dimensions", "formal_review_credit", "quality_approval"
    )}))


if __name__ == "__main__":
    main()
