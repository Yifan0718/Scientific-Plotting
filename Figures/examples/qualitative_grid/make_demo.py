#!/usr/bin/env python3
"""Recreate the offline controlled-blur demonstration from the bundled photos."""
from pathlib import Path
import copy
import hashlib
import json

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    sources = json.loads((ROOT/"ASSET_SOURCES.json").read_text(encoding="utf-8"))
    assets = ROOT/"assets/demo"
    assets.mkdir(parents=True, exist_ok=True)
    processes = {"baseline": 2.6, "ours": 0.45}
    processing = []
    for item in sources["assets"]:
        reference = ROOT/item["file"]
        if sha(reference) != item["sha256"]:
            raise ValueError("Reference image hash mismatch: "+str(reference))
        with Image.open(reference) as image:
            for method, radius in processes.items():
                target = assets/(item["asset_id"]+"_"+method+".png")
                image.filter(ImageFilter.GaussianBlur(radius=radius)).save(target)
                processing.append({
                    "file": target.relative_to(ROOT).as_posix(), "sha256": sha(target),
                    "reference": item["file"], "reference_sha256": item["sha256"],
                    "operation": "Pillow.ImageFilter.GaussianBlur", "radius_pixels": radius,
                    "role": "Controlled image-processing demonstration",
                })
    method_objects = [
        {"id": "baseline", "label": "Baseline"},
        {"id": "ours", "label": "Ours"},
        {"id": "reference", "label": "Reference"},
    ]
    cases = [
        {"id": "camera", "label": "Camera: thin boundaries",
         "roi": [232, 128, 108, 92], "detail_label": "Matched crop · camera edges",
         "annotations": [{"id": "camera_edge", "view": "roi", "methods": ["baseline", "ours", "reference"],
                          "target": [276, 145], "tail": [298, 169]}]},
        {"id": "astronaut", "label": "Astronaut: fine texture",
         "roi": [129, 334, 116, 100], "detail_label": "Matched crop · embroidered patch",
         "annotations": [{"id": "patch_detail", "view": "roi", "methods": ["baseline", "ours", "reference"],
                          "target": [169, 372], "tail": [190, 394]}]},
    ]
    for case in cases:
        case["images"] = {}
        for method in method_objects:
            mid = method["id"]
            filename = ("assets/reference/"+case["id"]+".png" if mid == "reference"
                        else "assets/demo/"+case["id"]+"_"+mid+".png")
            case["images"][mid] = {"path": filename, "expected_sha256": sha(ROOT/filename)}
    cfg = {
        "schema_version": 1, "figure_id": "qualitative_with_reference",
        "title": "Sharper structures at matched locations",
        "methods": method_objects, "method_order": ["baseline", "ours", "reference"],
        "focus_method": "ours", "baseline_method": "baseline",
        "alignment_confirmed": True, "resampling_policy": "none",
        "display_interpolation": "none", "value_range": [0, 255],
        "residuals": {
            "mode": "required", "reference_method": "reference", "exact_reference_confirmed": True,
            "formula": "mean_absolute_channel_difference", "scope": "roi",
            "colormap": "magma", "vmax": "data_max", "zero_error_vmax": 1.0,
        },
        "layout": {
            "width_mm": 180, "margin_mm": 4, "column_gap_mm": 2, "case_columns": 2, "case_gap_mm": 5,
            "overview_height_mm": 28, "detail_max_height_mm": 24,
            "font_pt": 8.2, "title_font_pt": 12, "output_dpi": 300, "proof_dpi": 96,
        },
        "caption": {
            "topic": "Aligned qualitative comparison on two public photographic samples.",
            "demo_note": "This demonstration applies Gaussian blur with radius 2.6 px (Baseline) or 0.45 px (Ours) to the original references.",
            "selection": "Cases were selected to illustrate thin boundaries and embroidery texture.",
            "body_example": "The matched crops show sharper camera boundaries and clearer embroidery in the Ours setting. These structures align with the lower measured errors.",
            "takeaway": "Ours retains sharper camera boundaries and clearer patch detail, with lower ROI error in both cases.",
        },
        "cases": cases,
        "output_dir": "outputs/with_reference",
    }
    (ROOT/"demo_with_gt.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    no_gt = copy.deepcopy(cfg)
    no_gt.update({"figure_id": "qualitative_without_reference", "output_dir": "outputs/without_reference"})
    no_gt["layout"].update({"width_mm": 130, "margin_mm": 4, "column_gap_mm": 2, "case_columns": 2,
                            "overview_height_mm": 36, "detail_max_height_mm": 32})
    no_gt["methods"] = no_gt["methods"][:2]
    no_gt["method_order"] = ["baseline", "ours"]
    no_gt["residuals"] = {"mode": "auto", "reference_method": None}
    no_gt["caption"]["takeaway"] = "Ours preserves thinner boundaries and clearer patch detail in the matched crops."
    no_gt["caption"]["body_example"] = "The two cases expose structural differences at matching image coordinates. Ours preserves the narrow camera edges and embroidered lettering, while the baseline smooths these details. The matched crops and arrows localize the improvements directly."
    for case in no_gt["cases"]:
        del case["images"]["reference"]
        for annotation in case["annotations"]:
            annotation["methods"].remove("reference")
    (ROOT/"demo_without_gt.json").write_text(json.dumps(no_gt, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    small = copy.deepcopy(no_gt)
    small.update({"figure_id": "qualitative_single_column", "title": "Sharper local detail",
                  "output_dir": "outputs/single_column"})
    small["cases"] = small["cases"][:1]
    small["layout"].update({"width_mm": 90, "margin_mm": 5, "column_gap_mm": 4, "case_columns": 1,
                            "overview_height_mm": 28, "detail_max_height_mm": 30,
                            "font_pt": 7.8, "title_font_pt": 10.2})
    small["caption"]["topic"] = "Aligned detail comparison on the public Camera photograph."
    small["caption"]["selection"] = "The crop was selected to illustrate narrow camera boundaries."
    small["caption"]["takeaway"] = "Ours preserves the narrow boundaries visible in the aligned crop."
    small["caption"]["body_example"] = "The shared crop isolates the narrow edges of the camera body. The Ours setting preserves the boundaries visible in the source photograph, and the short arrow points to the same location in each image."
    (ROOT/"demo_single_column.json").write_text(json.dumps(small, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    (ROOT/"DEMO_PROCESSING.json").write_text(json.dumps({
        "identity": "Controlled blur illustration, with original public photographs as references.",
        "operations": processing, "reference_sources": "ASSET_SOURCES.json",
        "Pillow": Image.__version__,
    }, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(json.dumps({"configs": ["demo_with_gt.json", "demo_without_gt.json", "demo_single_column.json"],
                      "derived_images": len(processing)}, indent=2))


if __name__ == "__main__":
    main()
