#!/usr/bin/env python3
"""Produce color-vision inspection images from confirmed sRGB PNGs.

These are diagnostic proofs, not an automatic visual/scientific acceptance.
The documented colorspacious direction is sRGB1+CVD -> sRGB1.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from colorspacious import cspace_convert


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--assume-srgb", required=True, action="store_true",
                        help="Confirm that inputs were rendered/converted as sRGB.")
    parser.add_argument("--severity", type=float, default=100)
    args = parser.parse_args()
    if not 0 <= args.severity <= 100:
        parser.error("severity must be within 0..100")
    if len({p.stem for p in args.inputs}) != len(args.inputs):
        parser.error("input stems must be unique")
    if any(not p.is_file() or p.suffix.lower() != ".png" for p in args.inputs):
        parser.error("each input must be an existing PNG")
    variants = ("protanomaly", "deuteranomaly", "tritanomaly")
    # Check the complete job before creating or writing any output. An output
    # for input A may otherwise overwrite the as-yet unread input B.
    source_paths = {p.resolve() for p in args.inputs}
    planned = [args.output_dir / "proof_generation.json"]
    for path in args.inputs:
        planned.extend(args.output_dir / (path.stem + "_" + kind + ".png")
                       for kind in variants)
        planned.append(args.output_dir / (path.stem + "_comparison.png"))
    resolved_outputs = [p.resolve() for p in planned]
    if source_paths.intersection(resolved_outputs):
        parser.error("planned output collides with an input; choose a separate output directory")
    if len(set(resolved_outputs)) != len(resolved_outputs):
        parser.error("planned outputs collide with each other")
    input_hashes = {p.resolve(): sha(p) for p in args.inputs}
    args.output_dir.mkdir(parents=True, exist_ok=True)
    controls = {}
    for variant in variants:
        space = {"name": "sRGB1+CVD", "cvd_type": variant,
                 "severity": args.severity}
        neutrals = np.repeat(np.array([0., .25, .5, .75, 1.])[:, None], 3, axis=1)
        converted = cspace_convert(neutrals, space, "sRGB1")
        delta = float(np.max(np.abs(converted - neutrals)))
        if not np.isfinite(converted).all() or delta > 1e-4:
            raise RuntimeError("Neutral control failed: " + variant)
        controls[variant] = {"maximum_neutral_channel_delta": delta}
    report = {
        "status": "PROOFS_GENERATED_REQUIRES_VISUAL_REVIEW",
        "method": "colorspacious documented CVD simulation, sRGB1+CVD -> sRGB1",
        "source": "https://colorspacious.readthedocs.io/en/latest/tutorial.html#simulating-colorblindness",
        "colorspacious_version": importlib.metadata.version("colorspacious"),
        "numpy_version": np.__version__,
        "severity": args.severity,
        "input_color_space": "sRGB, explicitly confirmed by caller",
        "alpha_compositing": "onto white before simulation",
        "gamut_handling": "clip to [0,1] after conversion for display",
        "controls": controls,
        "inputs": [],
    }
    for path in args.inputs:
        before = input_hashes[path.resolve()]
        if sha(path) != before:
            raise RuntimeError("Input changed before reading: " + str(path))
        with Image.open(path) as opened:
            rgba = opened.convert("RGBA")
        white = Image.new("RGBA", rgba.size, "white")
        original = Image.alpha_composite(white, rgba).convert("RGB")
        rgb = np.asarray(original, dtype=float) / 255.
        cells = [("Original sRGB", original)]
        record = {"source": str(path), "source_sha256": before,
                  "size_px": list(original.size), "proofs": []}
        for variant in variants:
            space = {"name": "sRGB1+CVD", "cvd_type": variant,
                     "severity": args.severity}
            raw = cspace_convert(rgb, space, "sRGB1")
            if not np.isfinite(raw).all():
                raise RuntimeError("Non-finite conversion: " + str(path))
            proof = Image.fromarray(np.round(np.clip(raw, 0, 1) * 255).astype("uint8"))
            output = args.output_dir / (path.stem + "_" + variant + ".png")
            if output.resolve() == path.resolve():
                raise RuntimeError("Source overwrite refused")
            proof.save(output)
            cells.append((variant + " " + str(args.severity), proof))
            record["proofs"].append({
                "variant": variant, "file": output.name, "sha256": sha(output),
                "out_of_gamut_pixel_fraction": float(np.any((raw < 0) | (raw > 1), axis=-1).mean()),
            })
        # No resampling: each image keeps its original pixel size in a 2 x 2 sheet.
        w, h = original.size
        gutter, header = 12, 26
        sheet = Image.new("RGB", (2*w+gutter, 2*(h+header)+gutter), "white")
        draw = ImageDraw.Draw(sheet)
        for idx, (label, cell) in enumerate(cells):
            x = (idx % 2) * (w + gutter)
            y = (idx // 2) * (h + header + gutter)
            draw.text((x+3, y+5), label, fill="black")
            sheet.paste(cell, (x, y+header))
        comparison = args.output_dir / (path.stem + "_comparison.png")
        sheet.save(comparison)
        record["comparison"] = {"file": comparison.name, "sha256": sha(comparison),
                                "resampled": False}
        if sha(path) != before:
            raise RuntimeError("Input changed during proof generation")
        report["inputs"].append(record)
    for path in args.inputs:
        if sha(path) != input_hashes[path.resolve()]:
            raise RuntimeError("Input changed during proof generation: " + str(path))
    result = args.output_dir / "proof_generation.json"
    result.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "inputs": len(report["inputs"]),
                      "report": str(result)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
