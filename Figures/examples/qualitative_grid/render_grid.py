#!/usr/bin/env python3
"""Aligned qualitative grids with exact shared ROIs and reference residuals.

Recommended runtime: Python 3.12 (syntax compatible with 3.10+). Run this file from any working directory. Paths inside JSON are
relative to that JSON file. All scientific arrays are validated before export.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import sys
import tempfile
from typing import Any

import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import colors, patheffects
from matplotlib.patches import Rectangle
from matplotlib.ticker import MaxNLocator
import fitz

VERSION = "1.0.0"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")
WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10))}
FOCUS = "#087E83"
INK = "#182B35"
MUTED = "#53656E"
ROI_COLOR = "#ECAB30"


class GridInputError(ValueError):
    """A concrete problem in a scientific input or output contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise GridInputError(message)


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def finite_number(value: Any, label: str, minimum: float | None = None) -> float:
    require(isinstance(value, (int, float)) and not isinstance(value, bool),
            f"{label}: expected a finite number.")
    v = float(value)
    require(math.isfinite(v), f"{label}: NaN and infinity are not accepted.")
    if minimum is not None:
        require(v >= minimum, f"{label}: expected a value >= {minimum}.")
    return v


def ident(value: Any, label: str) -> str:
    require(isinstance(value, str) and bool(ID_RE.fullmatch(value)),
            f"{label}: use letters, digits, underscores or hyphens, starting with a letter or digit.")
    require(value.upper() not in WINDOWS_RESERVED,
            f"{label}: {value!r} is a reserved filename on Windows; choose another identifier.")
    return value


def load_json(path: Path) -> dict[str, Any]:
    def invalid_constant(value: str) -> None:
        raise GridInputError(f"{path.name}: invalid JSON number {value}.")
    try:
        result = json.loads(path.read_text(encoding="utf-8"),
                            parse_constant=invalid_constant)
    except (OSError, json.JSONDecodeError) as exc:
        raise GridInputError(f"Cannot read config {path}: {exc}") from exc
    require(isinstance(result, dict), "Config must be a JSON object.")
    return result


def local_path(raw: Any, config_dir: Path, label: str) -> Path:
    require(isinstance(raw, str) and bool(raw.strip()), f"{label}: file path is required.")
    require("://" not in raw, f"{label}: provide a local image file.")
    p = Path(raw).expanduser()
    return (p if p.is_absolute() else config_dir / p).resolve()


def load_pixels(path: Path, expected_sha: str | None = None) -> tuple[np.ndarray, dict]:
    require(path.is_file(), f"Image does not exist: {path}")
    if expected_sha is not None:
        require(isinstance(expected_sha, str) and len(expected_sha) == 64,
                f"{path.name}: expected_sha256 must contain 64 hexadecimal characters.")
        require(digest(path) == expected_sha.lower(), f"{path.name}: source SHA-256 mismatch.")
    mode = "npy"
    try:
        if path.suffix.lower() == ".npy":
            array = np.load(path, allow_pickle=False)
        else:
            with Image.open(path) as im:
                require(getattr(im, "n_frames", 1) == 1,
                        f"{path.name}: select one explicit frame before plotting a multi-frame image.")
                orientation = im.getexif().get(274, 1)
                require(orientation == 1,
                        f"{path.name}: EXIF orientation is {orientation}; supply an explicitly oriented, aligned image.")
                mode = im.mode
                require(mode in {"L", "RGB", "I", "I;16", "I;16L", "I;16B", "F"},
                        f"{path.name}: mode {mode!r} is unsupported. Use grayscale or RGB; prepare alpha/palette/CMYK conversion explicitly.")
                array = np.asarray(im).copy()
    except GridInputError:
        raise
    except Exception as exc:
        raise GridInputError(f"Cannot decode image {path.name}: {exc}") from exc
    require(isinstance(array, np.ndarray), f"{path.name}: expected one numeric array.")
    require(array.ndim == 2 or (array.ndim == 3 and array.shape[2] == 3),
            f"{path.name}: expected HxW grayscale or HxWx3 RGB, received {array.shape}.")
    require(array.shape[0] >= 2 and array.shape[1] >= 2, f"{path.name}: image is too small.")
    require(np.issubdtype(array.dtype, np.number) and array.dtype.kind not in {"c", "b"},
            f"{path.name}: expected real numeric pixels.")
    require(bool(np.isfinite(array).all()), f"{path.name}: non-finite pixels (NaN/Inf) found.")
    metadata = {
        "path": str(path), "sha256": digest(path),
        "shape": list(array.shape), "dtype": str(array.dtype), "mode": mode,
        "pixel_min": float(np.min(array)), "pixel_max": float(np.max(array)),
    }
    return array, metadata


def normalized_pixels(array: np.ndarray, value_range: list, label: str) -> np.ndarray:
    require(isinstance(value_range, list) and len(value_range) == 2,
            f"{label}: value_range must be [minimum, maximum].")
    lo = finite_number(value_range[0], f"{label}.value_range[0]")
    hi = finite_number(value_range[1], f"{label}.value_range[1]")
    require(hi > lo, f"{label}: value_range maximum must exceed its minimum.")
    amin, amax = float(np.min(array)), float(np.max(array))
    require(amin >= lo and amax <= hi,
            f"{label}: pixel range [{amin}, {amax}] falls outside declared [{lo}, {hi}].")
    return (array.astype(np.float64) - lo) / (hi - lo)


def parse_roi(value: Any, width: int, height: int, label: str) -> tuple[int, int, int, int]:
    require(isinstance(value, list) and len(value) == 4,
            f"{label}: ROI must be [x, y, width, height] in source pixels.")
    require(all(isinstance(v, int) and not isinstance(v, bool) for v in value),
            f"{label}: ROI coordinates and dimensions must be integers.")
    x, y, w, h = value
    require(x >= 0 and y >= 0 and w > 0 and h > 0,
            f"{label}: ROI needs a nonnegative origin and positive width/height.")
    require(x + w <= width and y + h <= height,
            f"{label}: ROI {value} exceeds image width={width}, height={height}.")
    return x, y, w, h


def validate_config(config_path: Path, *, require_publication_text: bool = True) -> dict:
    cfg = load_json(config_path)
    require(cfg.get("schema_version") == 1, "schema_version must equal 1.")
    figure_id = ident(cfg.get("figure_id"), "figure_id")
    require(cfg.get("resampling_policy") == "none",
            "resampling_policy must be 'none'. Supply images already aligned on the same pixel grid.")
    require(cfg.get("alignment_confirmed") is True,
            "Set alignment_confirmed=true after checking that all method images share the same scene and pixel coordinates.")
    require(cfg.get("display_interpolation", "none") in {"none", "nearest", "bilinear"},
            "display_interpolation must be none, nearest or bilinear.")
    methods = cfg.get("methods")
    require(isinstance(methods, list) and 2 <= len(methods) <= 8,
            "methods must be an ordered list of 2 to 8 method objects.")
    method_ids = []
    for index, method in enumerate(methods):
        require(isinstance(method, dict), f"methods[{index}] must be an object.")
        method_ids.append(ident(method.get("id"), f"methods[{index}].id"))
        require(isinstance(method.get("label"), str) and bool(method["label"].strip()),
                f"methods[{index}].label is required.")
    require(len(method_ids) == len(set(method_ids)), "Method IDs must be unique.")
    if "method_order" in cfg:
        require(cfg["method_order"] == method_ids,
                "method_order must exactly match the methods list, including order.")
    focus = cfg.get("focus_method")
    require(focus in method_ids, "focus_method must name a method in the ordered methods list.")
    baseline = cfg.get("baseline_method")
    require(baseline in method_ids and baseline != focus,
            "baseline_method must name a method distinct from focus_method.")

    residual = cfg.get("residuals", {})
    require(isinstance(residual, dict), "residuals must be an object.")
    mode = residual.get("mode", "auto")
    require(mode in {"auto", "required", "off"}, "residuals.mode must be auto, required or off.")
    reference = residual.get("reference_method")
    require(reference is None or reference in method_ids,
            "residuals.reference_method must be null or name a listed method.")
    if reference is not None:
        require(reference not in {focus, baseline},
                "The reference method must be distinct from focus and baseline.")
    require(mode != "required" or reference is not None,
            "Residuals are required but no reference_method was provided.")
    active_residuals = mode != "off" and reference is not None
    require(not active_residuals or residual.get("exact_reference_confirmed") is True,
            "Set residuals.exact_reference_confirmed=true for an exact, pixel-aligned ground-truth reference.")
    formula = residual.get("formula", "mean_absolute_channel_difference")
    require(formula == "mean_absolute_channel_difference",
            "Supported residual formula: mean_absolute_channel_difference.")
    require(residual.get("scope", "roi") == "roi", "residuals.scope must equal 'roi'.")
    cmap = residual.get("colormap", "magma")
    require(cmap in matplotlib.colormaps, f"Unknown residual colormap: {cmap}")

    layout = cfg.get("layout", {})
    require(isinstance(layout, dict), "layout must be an object.")
    layout_defaults = {
        "width_mm": 180, "margin_mm": 6, "column_gap_mm": 4,
        "overview_height_mm": 32, "detail_max_height_mm": 30,
        "font_pt": 8.2, "title_font_pt": 12, "output_dpi": 300,
        "proof_dpi": 96, "case_columns": 1, "case_gap_mm": 5,
    }
    layout = {**layout_defaults, **layout}
    for key in layout_defaults:
        layout[key] = finite_number(layout[key], f"layout.{key}", 0.1)
    require(50 <= layout["width_mm"] <= 600, "layout.width_mm must be between 50 and 600.")
    require(layout["font_pt"] >= 6, "layout.font_pt must be at least 6 for this template.")
    require(72 <= layout["output_dpi"] <= 1200, "layout.output_dpi must be between 72 and 1200.")
    require(72 <= layout["proof_dpi"] <= 600, "layout.proof_dpi must be between 72 and 600.")
    require(layout["case_columns"] in {1, 2}, "layout.case_columns must equal 1 or 2.")
    layout["case_columns"] = int(layout["case_columns"])
    group_w = (layout["width_mm"] - 2 * layout["margin_mm"]
               - (layout["case_columns"] - 1) * layout["case_gap_mm"]) / layout["case_columns"]
    cell_w = (group_w - (len(methods) - 1) * layout["column_gap_mm"]) / len(methods)
    require(cell_w >= 18,
            f"Only {cell_w:.1f} mm is available per method. Increase width or split the methods into panels.")

    cases = cfg.get("cases")
    require(isinstance(cases, list) and 1 <= len(cases) <= 12, "cases must list 1 to 12 image cases.")
    require(len(cases) >= layout["case_columns"], "layout.case_columns exceeds the number of cases.")
    loaded = []
    seen_cases = set()
    sources = [config_path.resolve()]
    for case_index, case in enumerate(cases):
        require(isinstance(case, dict), f"cases[{case_index}] must be an object.")
        cid = ident(case.get("id"), f"cases[{case_index}].id")
        require(cid not in seen_cases, f"Duplicate case ID: {cid}")
        seen_cases.add(cid)
        require(isinstance(case.get("label"), str) and bool(case["label"].strip()),
                f"Case {cid}: label is required.")
        images = case.get("images")
        require(isinstance(images, dict) and set(images) == set(method_ids),
                f"Case {cid}: images must contain exactly {method_ids}; received {list(images) if isinstance(images, dict) else images}.")
        value_range = case.get("value_range", cfg.get("value_range"))
        raw, norm, image_metadata = {}, {}, {}
        for mid in method_ids:
            entry = images[mid]
            require(isinstance(entry, (str, dict)), f"Case {cid}/{mid}: image must be a path or an object.")
            path_value = entry if isinstance(entry, str) else entry.get("path")
            path = local_path(path_value, config_path.parent, f"{cid}/{mid}")
            expected_sha = None if isinstance(entry, str) else entry.get("expected_sha256")
            array, metadata = load_pixels(path, expected_sha)
            raw[mid], image_metadata[mid] = array, metadata
            norm[mid] = normalized_pixels(array, value_range, f"{cid}/{mid}")
            sources.append(path)
        first_shape = raw[method_ids[0]].shape
        require(all(raw[m].shape == first_shape for m in method_ids),
                f"Case {cid}: image dimensions/channels differ: "
                + ", ".join(f"{m}={raw[m].shape}" for m in method_ids)
                + ". This renderer performs no image alignment or resampling.")
        h, width = first_shape[:2]
        roi = parse_roi(case.get("roi"), width, h, cid)
        x, y, rw, rh = roi
        crops = {m: raw[m][y:y+rh, x:x+rw].copy() for m in method_ids}
        norm_crops = {m: norm[m][y:y+rh, x:x+rw].copy() for m in method_ids}
        annotations = case.get("annotations", [])
        require(isinstance(annotations, list), f"Case {cid}: annotations must be a list.")
        annotation_ids = set()
        for ann in annotations:
            require(isinstance(ann, dict), f"Case {cid}: annotation must be an object.")
            aid = ident(ann.get("id"), f"{cid}.annotation.id")
            require(aid not in annotation_ids, f"Case {cid}: duplicate annotation ID {aid}.")
            annotation_ids.add(aid)
            require(ann.get("view", "roi") in {"roi", "full"}, f"{cid}/{aid}: view must be roi or full.")
            mids = ann.get("methods")
            require(isinstance(mids, list) and bool(mids) and all(isinstance(m, str) for m in mids)
                    and len(set(mids)) == len(mids)
                    and set(mids).issubset(method_ids), f"{cid}/{aid}: methods must list distinct known IDs.")
            for endpoint in ("target", "tail"):
                xy = ann.get(endpoint)
                require(isinstance(xy, list) and len(xy) == 2, f"{cid}/{aid}: {endpoint} must be [x, y].")
                xx, yy = [finite_number(v, f"{cid}/{aid}.{endpoint}") for v in xy]
                require(0 <= xx < width and 0 <= yy < h, f"{cid}/{aid}: {endpoint} is outside the source image.")
                if ann.get("view", "roi") == "roi":
                    require(x <= xx < x+rw and y <= yy < y+rh,
                            f"{cid}/{aid}: {endpoint} is outside the shared ROI.")
            require(ann["target"] != ann["tail"], f"{cid}/{aid}: target and tail must differ.")
            if "color" in ann:
                require(colors.is_color_like(ann["color"]), f"{cid}/{aid}: invalid annotation color.")
            require(isinstance(ann.get("label", ""), str), f"{cid}/{aid}: label must be text.")

        residual_arrays, metrics = {}, {}
        if active_residuals:
            ref = norm_crops[reference]
            for mid in method_ids:
                if mid == reference:
                    continue
                delta = np.abs(norm_crops[mid] - ref)
                error = delta.mean(axis=2) if delta.ndim == 3 else delta
                residual_arrays[mid] = error
                metrics[mid] = float(error.mean())
        loaded.append({
            "spec": case, "id": cid, "shape": first_shape, "roi": roi,
            "raw": raw, "normalized": norm, "crops": crops, "normalized_crops": norm_crops,
            "sources": image_metadata, "residual_arrays": residual_arrays,
            "roi_mae": metrics, "annotations": annotations, "value_range": value_range,
        })
    residual_max = max((float(e.max()) for c in loaded
                        for e in c["residual_arrays"].values()), default=0.0)
    vmax_setting = residual.get("vmax", "data_max")
    if vmax_setting == "data_max":
        vmax = residual_max if residual_max > 0 else finite_number(
            residual.get("zero_error_vmax", 1.0), "residuals.zero_error_vmax", 1e-12)
    else:
        vmax = finite_number(vmax_setting, "residuals.vmax", 1e-12)
        require(vmax >= residual_max,
                f"residuals.vmax={vmax} clips an observed residual of {residual_max}.")
    require(vmax <= 1, "Normalized residual scale maximum must be <= 1.")
    title = cfg.get("title", "Aligned qualitative comparison")
    if require_publication_text:
        require(isinstance(title, str) and title.strip(), "title must be nonempty text.")
    cfg["title"] = title
    if require_publication_text:
        text = cfg.get("caption", {})
        require(isinstance(text, dict), "caption must be an object.")
        placeholder = re.compile(r"\[(?:the specific|the structures|dataset|methods|Explain|Connect|Summarize|the paper|the approved|N\b)[^\]]*\]", re.IGNORECASE)
        for name in ("topic", "selection", "takeaway", "demo_note", "body_example"):
            value = text.get(name, "")
            require(isinstance(value, str), f"caption.{name} must be text.")
            require(not placeholder.search(value), f"caption.{name} contains an unfilled template placeholder.")
        for name in ("topic", "takeaway", "body_example"):
            require(text.get(name, "").strip(), f"caption.{name} must contain completed publication text.")
    return {
        "config": cfg, "config_path": config_path, "figure_id": figure_id,
        "methods": methods, "method_ids": method_ids, "focus": focus, "baseline": baseline,
        "reference": reference, "active_residuals": active_residuals, "layout": layout,
        "cell_width_mm": cell_w, "case_group_width_mm": group_w, "cases": loaded, "source_paths": sources,
        "residual_max": residual_max, "residual_vmax": vmax, "residual_cmap": cmap,
    }


def source_guard(output: Path, model: dict) -> None:
    for source in model["source_paths"]:
        require(output != source and not source.is_relative_to(output),
                f"Output directory {output} contains a source/config file. Choose a separate output folder.")


def gain_description(case: dict, model: dict) -> tuple[str, float | None]:
    if not model["active_residuals"]:
        return "", None
    base = case["roi_mae"][model["baseline"]]
    ours = case["roi_mae"][model["focus"]]
    if base > 0:
        relative = (base - ours) / base * 100
        if relative > 0.005:
            return f"{relative:.1f}% lower MAE", relative
        if relative < -0.005:
            return f"{-relative:.1f}% higher MAE", relative
        return "Matched ROI MAE", relative
    if ours == 0:
        return "Exact ROI match", None
    return f"ROI MAE {ours:.4f}", None


def add_image(fig, rect, array, *, gid, focus, interpolation, border=True):
    ax = fig.add_axes(rect)
    h, w = array.shape[:2]
    ax.imshow(array, cmap="gray" if array.ndim == 2 else None, vmin=0, vmax=1,
              interpolation=interpolation, origin="upper",
              extent=(-0.5, w-0.5, h-0.5, -0.5))
    ax.set_gid(gid)
    ax.set_xlim(-0.5, w-0.5)
    ax.set_ylim(h-0.5, -0.5)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(border)
        spine.set_linewidth(1.15 if focus else 0.5)
        spine.set_edgecolor(FOCUS if focus else "#B6C2C6")
    return ax


def fit_rect(left_mm, top_mm, cell_w_mm, max_h_mm, shape, total_w_mm, total_h_mm):
    aspect = shape[1] / shape[0]
    w = min(cell_w_mm, max_h_mm * aspect)
    h = w / aspect
    left = left_mm + (cell_w_mm-w)/2
    top = top_mm + (max_h_mm-h)/2
    return [left/total_w_mm, 1-(top+h)/total_h_mm, w/total_w_mm, h/total_h_mm]


def annotate_case(ax, case, method_id, view):
    x, y, _, _ = case["roi"]
    for ann in case["annotations"]:
        if method_id not in ann["methods"] or ann.get("view", "roi") != view:
            continue
        ox, oy = (x, y) if view == "roi" else (0, 0)
        target = (ann["target"][0]-ox, ann["target"][1]-oy)
        tail = (ann["tail"][0]-ox, ann["tail"][1]-oy)
        artist = ax.annotate(
            ann.get("label", ""), xy=target, xytext=tail,
            xycoords="data", textcoords="data", ha="center", va="center",
            color=ann.get("color", ROI_COLOR), fontsize=6.4, fontweight="bold",
            arrowprops={"arrowstyle": "-|>", "color": ann.get("color", ROI_COLOR),
                        "lw": 1.1, "mutation_scale": 9, "shrinkA": 0, "shrinkB": 0},
            annotation_clip=False,
        )
        artist.set_gid(f"annotation_{case['id']}_{method_id}_{ann['id']}")
        if artist.arrow_patch is not None:
            artist.arrow_patch.set_path_effects([
                patheffects.Stroke(linewidth=2.0, foreground="white", alpha=0.9),
                patheffects.Normal(),
            ])
            artist.arrow_patch.set_gid(f"arrow_{case['id']}_{method_id}_{ann['id']}")



def create_grouped_figure(model: dict):
    """Lay out complete comparison groups side by side at their intended size."""
    layout, methods, cases = model["layout"], model["methods"], model["cases"]
    W, margin = layout["width_mm"], layout["margin_mm"]
    group_w, cell_w = model["case_group_width_mm"], model["cell_width_mm"]
    ncols, group_gap = layout["case_columns"], layout["case_gap_mm"]
    gap, font = layout["column_gap_mm"], layout["font_pt"]
    top_height = 12.5
    geometry_per_case = []
    for case in cases:
        overview_h = min(layout["overview_height_mm"], cell_w)
        rw, rh = case["roi"][2:]
        detail_h = min(layout["detail_max_height_mm"], cell_w * rh / rw)
        case_h = 14 + overview_h + 5.5 + detail_h + 5
        if model["active_residuals"]:
            case_h += 13 + detail_h
        geometry_per_case.append((overview_h, detail_h, case_h))
    row_heights = [max(g[2] for g in geometry_per_case[i:i+ncols])
                   for i in range(0, len(cases), ncols)]
    H = top_height + sum(row_heights) + 4
    require(H <= 1000, "The figure exceeds 1000 mm height. Split the cases into separate figures.")
    geometry_log = []
    with plt.rc_context({
        "font.family": "DejaVu Sans", "font.size": font,
        "svg.fonttype": "none", "svg.image_inline": True,
        "pdf.fonttype": 42, "ps.fonttype": 42,
        "axes.unicode_minus": True, "savefig.facecolor": "white",
        "figure.facecolor": "white",
    }):
        fig = plt.figure(figsize=(W/25.4, H/25.4), dpi=layout["output_dpi"])
        fig.text(margin/W, 1-3.8/H, model["config"]["title"], ha="left", va="top",
                 fontsize=layout["title_font_pt"], color=INK, weight="bold")
        interpolation = model["config"].get("display_interpolation", "none")
        for i, case in enumerate(cases):
            row, group_col = divmod(i, ncols)
            cursor = top_height + sum(row_heights[:row])
            group_left = margin + group_col * (group_w + group_gap)
            overview_h, detail_h, _ = geometry_per_case[i]
            method_top = cursor + 6.5
            full_top = cursor + 14
            crop_label_top = full_top + overview_h + 2
            crop_top = full_top + overview_h + 5.5
            residual_label_top = crop_top + detail_h + 3.5
            residual_top = residual_label_top + 9.5
            fig.text(group_left/W, 1-cursor/H,
                     f"({chr(ord('a')+i)})  {case['spec']['label']}",
                     ha="left", va="top", fontsize=font+0.2, weight="bold", color=INK)
            fig.text(group_left/W, 1-crop_label_top/H,
                     case["spec"].get("detail_label", "Aligned detail"),
                     ha="left", va="top", fontsize=font-0.25, color=MUTED)
            for col, method in enumerate(methods):
                mid = method["id"]
                focus = mid == model["focus"]
                left = group_left + col * (cell_w + gap)
                if focus:
                    block_top = method_top-1.5
                    block_bottom = cursor + row_heights[row]-1
                    fig.add_artist(Rectangle(
                        (left/W, 1-block_bottom/H), cell_w/W,
                        (block_bottom-block_top)/H, transform=fig.transFigure,
                        facecolor="#F0F8F7", edgecolor="none", zorder=-10,
                        gid=f"ours_column_background_{case['id']}"))
                    fig.add_artist(Rectangle(
                        (left/W, 1-(full_top-1.2)/H), cell_w/W, 0.5/H,
                        transform=fig.transFigure, color=FOCUS, linewidth=0))
                fig.text((left+cell_w/2)/W, 1-method_top/H, method["label"],
                         ha="center", va="top", fontsize=font+0.2,
                         weight="bold" if focus else "medium",
                         color=FOCUS if focus else INK)
                full_rect = fit_rect(left, full_top, cell_w, overview_h,
                                     case["shape"], W, H)
                ax = add_image(fig, full_rect, case["normalized"][mid],
                               gid=f"{case['id']}_{mid}_full", focus=focus,
                               interpolation=interpolation)
                x, y, rw, rh = case["roi"]
                patch = Rectangle((x-0.5, y-0.5), rw, rh, fill=False,
                                  edgecolor=ROI_COLOR, linewidth=1.05)
                patch.set_gid(f"roi_box_{case['id']}_{mid}")
                patch.set_path_effects([
                    patheffects.Stroke(linewidth=1.65, foreground="#16232B"),
                    patheffects.Normal()])
                ax.add_patch(patch)
                annotate_case(ax, case, mid, "full")
                crop_rect = fit_rect(left, crop_top, cell_w, detail_h,
                                     case["crops"][mid].shape, W, H)
                crop_ax = add_image(fig, crop_rect, case["normalized_crops"][mid],
                                    gid=f"{case['id']}_{mid}_roi", focus=focus,
                                    interpolation=interpolation)
                annotate_case(crop_ax, case, mid, "roi")
                geometry_log.append({
                    "case_id": case["id"], "method_id": mid,
                    "case_group_column": group_col, "case_group_row": row,
                    "full_rect_mm": [full_rect[0]*W, full_rect[1]*H,
                                     full_rect[2]*W, full_rect[3]*H],
                    "roi_rect_mm": [crop_rect[0]*W, crop_rect[1]*H,
                                    crop_rect[2]*W, crop_rect[3]*H],
                })
                if not model["active_residuals"]:
                    continue
                if mid == model["reference"]:
                    fig.text((left+cell_w/2)/W, 1-residual_label_top/H,
                             "Shared residual\nscale", ha="center", va="top",
                             fontsize=font-0.4, color=MUTED, linespacing=1.15)
                    bar_top = residual_top + detail_h*0.42
                    cax = fig.add_axes([(left+1)/W, 1-(bar_top+2.4)/H,
                                        (cell_w-2)/W, 2.4/H])
                    sm = plt.cm.ScalarMappable(
                        norm=colors.Normalize(0, model["residual_vmax"]),
                        cmap=model["residual_cmap"])
                    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
                    cb.locator = MaxNLocator(nbins=2, min_n_ticks=2)
                    cb.update_ticks()
                    cb.set_ticks([float(t) for t in cb.get_ticks()
                                  if 0 <= t <= model["residual_vmax"]])
                    cb.ax.tick_params(labelsize=font-0.8, length=2, pad=1)
                    cb.outline.set_linewidth(0.4)
                    fig.text((left+cell_w/2)/W, 1-(residual_top+1)/H,
                             "Mean |I - reference|", ha="center", va="top",
                             fontsize=max(6, font-1.5), color=MUTED)
                    fig.text((left+cell_w/2)/W, 1-(bar_top+7)/H,
                             f"0 to {model['residual_vmax']:.3g}\nNormalized units",
                             ha="center", va="top", fontsize=font-0.9,
                             linespacing=1.2, color=MUTED)
                    continue
                fig.text((left+cell_w/2)/W, 1-residual_label_top/H,
                         f"ROI MAE {case['roi_mae'][mid]:.4f}", ha="center", va="top",
                         fontsize=font-0.35, weight="bold" if focus else "medium",
                         color=FOCUS if focus else INK)
                sublabel = gain_description(case, model)[0] if focus else "Absolute residual"
                fig.text((left+cell_w/2)/W, 1-(residual_label_top+4.1)/H,
                         sublabel, ha="center", va="top", fontsize=font-0.4,
                         weight="bold" if focus else "normal",
                         color=FOCUS if focus else MUTED)
                error_rect = fit_rect(left, residual_top, cell_w, detail_h,
                                      case["residual_arrays"][mid].shape, W, H)
                eax = fig.add_axes(error_rect)
                eax.imshow(case["residual_arrays"][mid], cmap=model["residual_cmap"],
                            vmin=0, vmax=model["residual_vmax"],
                            interpolation=interpolation)
                eax.set_gid(f"{case['id']}_{mid}_residual")
                eax.set_xticks([]); eax.set_yticks([])
                for spine in eax.spines.values():
                    spine.set_linewidth(1.15 if focus else 0.5)
                    spine.set_edgecolor(FOCUS if focus else "#B6C2C6")
                geometry_log[-1]["residual_rect_mm"] = [
                    error_rect[0]*W, error_rect[1]*H, error_rect[2]*W, error_rect[3]*H]
        fig.canvas.draw()
    return fig, {"width_mm": W, "height_mm": H, "cell_width_mm": cell_w,
                 "case_group_width_mm": group_w, "case_columns": ncols,
                 "font_pt": font, "geometry": geometry_log}


def create_figure(model: dict):
    if model["layout"]["case_columns"] > 1:
        return create_grouped_figure(model)
    layout, methods, cases = model["layout"], model["methods"], model["cases"]
    W, margin, cell_w = layout["width_mm"], layout["margin_mm"], model["cell_width_mm"]
    gap, font = layout["column_gap_mm"], layout["font_pt"]
    top_height = 18.5
    case_geometries = []
    for case in cases:
        overview_h = min(layout["overview_height_mm"], cell_w)
        rw, rh = case["roi"][2:]
        detail_h = min(layout["detail_max_height_mm"], cell_w*rh/rw)
        case_h = 6 + overview_h + 5.5 + detail_h + 3.5
        if model["active_residuals"]:
            case_h += 9.5 + detail_h
        case_h += 6
        case_geometries.append((overview_h, detail_h, case_h))
    H = top_height + sum(row[2] for row in case_geometries) + 4
    require(H <= 1000, "The figure exceeds 1000 mm height. Split the cases into separate figures.")
    with plt.rc_context({
        "font.family": "DejaVu Sans", "font.size": font,
        "svg.fonttype": "none", "svg.image_inline": True,
        "pdf.fonttype": 42, "ps.fonttype": 42,
        "axes.unicode_minus": True,
        "savefig.facecolor": "white", "figure.facecolor": "white",
    }):
        fig = plt.figure(figsize=(W/25.4, H/25.4), dpi=layout["output_dpi"])
        fig.text(margin/W, 1-4/H, model["config"]["title"], ha="left", va="top",
                 fontsize=layout["title_font_pt"], color=INK, weight="bold")
        for col, method in enumerate(methods):
            left = margin + col*(cell_w+gap)
            is_focus = method["id"] == model["focus"]
            fig.text((left+cell_w/2)/W, 1-12/H, method["label"], ha="center", va="top",
                     fontsize=font+0.6, weight="bold" if is_focus else "medium",
                     color=FOCUS if is_focus else INK)
            if is_focus:
                fig.add_artist(Rectangle(
                    (left/W, 1-(H-3)/H), cell_w/W, (H-14)/H,
                    transform=fig.transFigure, facecolor="#F0F8F7",
                    edgecolor="none", zorder=-10, gid="ours_column_background"))
                fig.add_artist(Rectangle((left/W, 1-17/H), cell_w/W, 0.55/H,
                                         transform=fig.transFigure, color=FOCUS, linewidth=0))
        cursor = top_height
        geometry_log = []
        interpolation = model["config"].get("display_interpolation", "none")
        for i, (case, geometry) in enumerate(zip(cases, case_geometries)):
            overview_h, detail_h, case_h = geometry
            panel_letter = chr(ord("a")+i) if i < 26 else str(i+1)
            fig.text(margin/W, 1-cursor/H, f"({panel_letter})  {case['spec']['label']}",
                     ha="left", va="top", fontsize=font+0.2, weight="bold", color=INK)
            full_top = cursor+6
            crop_label_top = full_top+overview_h+2
            crop_top = full_top+overview_h+5.5
            residual_label_top = crop_top+detail_h+3.5
            residual_top = residual_label_top+9.5
            fig.text(margin/W, 1-crop_label_top/H,
                     case["spec"].get("detail_label", "Aligned detail"),
                     ha="left", va="top", fontsize=font-0.25, color=MUTED)
            for col, method in enumerate(methods):
                mid = method["id"]; focus = mid == model["focus"]
                left = margin + col*(cell_w+gap)
                full_rect = fit_rect(left, full_top, cell_w, overview_h, case["shape"], W, H)
                ax = add_image(fig, full_rect, case["normalized"][mid],
                               gid=f"{case['id']}_{mid}_full", focus=focus, interpolation=interpolation)
                x, y, rw, rh = case["roi"]
                patch = Rectangle((x-0.5, y-0.5), rw, rh, fill=False,
                                  edgecolor=ROI_COLOR, linewidth=1.05)
                patch.set_gid(f"roi_box_{case['id']}_{mid}")
                patch.set_path_effects([patheffects.Stroke(linewidth=1.65, foreground="#16232B"), patheffects.Normal()])
                ax.add_patch(patch)
                annotate_case(ax, case, mid, "full")
                crop_rect = fit_rect(left, crop_top, cell_w, detail_h, case["crops"][mid].shape, W, H)
                crop_ax = add_image(fig, crop_rect, case["normalized_crops"][mid],
                                    gid=f"{case['id']}_{mid}_roi", focus=focus, interpolation=interpolation)
                annotate_case(crop_ax, case, mid, "roi")
                geometry_log.append({
                    "case_id": case["id"], "method_id": mid,
                    "full_rect_mm": [full_rect[0]*W, full_rect[1]*H, full_rect[2]*W, full_rect[3]*H],
                    "roi_rect_mm": [crop_rect[0]*W, crop_rect[1]*H, crop_rect[2]*W, crop_rect[3]*H],
                })
                if not model["active_residuals"]:
                    continue
                if mid == model["reference"]:
                    fig.text((left+cell_w/2)/W, 1-residual_label_top/H, "Shared residual scale",
                             ha="center", va="top", fontsize=font-0.2, weight="medium", color=MUTED)
                    colorbar_top = residual_top+detail_h*0.38
                    cax = fig.add_axes([(left+2)/W, 1-(colorbar_top+2.4)/H, (cell_w-4)/W, 2.4/H])
                    sm = plt.cm.ScalarMappable(norm=colors.Normalize(0, model["residual_vmax"]),
                                               cmap=model["residual_cmap"])
                    cb = fig.colorbar(sm, cax=cax, orientation="horizontal")
                    cb.locator = MaxNLocator(nbins=3, min_n_ticks=2)
                    cb.update_ticks()
                    # Keep ticks inside the scale; the exact endpoint is named below.
                    ticks = [float(t) for t in cb.get_ticks() if 0 <= t <= model["residual_vmax"]]
                    cb.set_ticks(ticks)
                    cb.ax.tick_params(labelsize=font-0.7, length=2, pad=1)
                    cb.outline.set_linewidth(0.4)
                    fig.text((left+cell_w/2)/W, 1-(residual_top+detail_h*0.02)/H,
                             "Mean |I - reference|", ha="center", va="top",
                             fontsize=max(6, font-1.5), color=MUTED)
                    fig.text((left+cell_w/2)/W, 1-(colorbar_top+8)/H,
                             f"0 to {model['residual_vmax']:.3g}\nNormalized units",
                             ha="center", va="top", fontsize=font-0.8, linespacing=1.5, color=MUTED)
                    continue
                mae = case["roi_mae"][mid]
                fig.text((left+cell_w/2)/W, 1-residual_label_top/H, f"ROI MAE  {mae:.4f}",
                         ha="center", va="top", fontsize=font-0.1,
                         weight="bold" if focus else "medium", color=FOCUS if focus else INK)
                if focus:
                    gain_text, _ = gain_description(case, model)
                    fig.text((left+cell_w/2)/W, 1-(residual_label_top+4.1)/H, gain_text,
                             ha="center", va="top", fontsize=font-0.1, weight="bold", color=FOCUS)
                else:
                    fig.text((left+cell_w/2)/W, 1-(residual_label_top+4.1)/H, "Absolute residual",
                             ha="center", va="top", fontsize=font-0.6, color=MUTED)
                error_rect = fit_rect(left, residual_top, cell_w, detail_h,
                                      case["residual_arrays"][mid].shape, W, H)
                eax = fig.add_axes(error_rect)
                eax.imshow(case["residual_arrays"][mid], cmap=model["residual_cmap"],
                            vmin=0, vmax=model["residual_vmax"], interpolation=interpolation)
                eax.set_gid(f"{case['id']}_{mid}_residual")
                eax.set_xticks([]); eax.set_yticks([])
                for spine in eax.spines.values():
                    spine.set_linewidth(1.15 if focus else 0.5)
                    spine.set_edgecolor(FOCUS if focus else "#B6C2C6")
                geometry_log[-1]["residual_rect_mm"] = [error_rect[0]*W, error_rect[1]*H,
                                                        error_rect[2]*W, error_rect[3]*H]
            cursor += case_h
        fig.canvas.draw()
    return fig, {"width_mm": W, "height_mm": H, "cell_width_mm": cell_w,
                 "font_pt": font, "geometry": geometry_log}


def text_outputs(model: dict, stage: Path) -> dict:
    cfg, caption = model["config"], model["config"].get("caption", {})
    methods = {m["id"]: m["label"] for m in model["methods"]}
    topic = caption.get("topic", "Qualitative comparison on aligned image cases.")
    demo_note = caption.get("demo_note", "")
    selection = caption.get("selection", "")
    reading = ("Columns follow the declared method order. Amber boxes mark one shared source-pixel ROI "
               "per case; the second row enlarges that region with matched display settings.")
    if any(c["annotations"] for c in model["cases"]):
        reading += " Arrows identify the configured detail locations."
    if model["active_residuals"]:
        reading += (
            f" Residuals compare each method with {methods[model['reference']]} using the mean "
            "absolute channel difference after the declared pixel range is mapped to [0, 1]. "
            f"All displayed residuals share the range 0–{model['residual_vmax']:.6g}; "
            "ROI MAE is the mean over pixels in the displayed crop."
        )
    takeaway = caption.get("takeaway", "")
    automatic_results = []
    if model["active_residuals"]:
        for c in model["cases"]:
            ours = c["roi_mae"][model["focus"]]
            base = c["roi_mae"][model["baseline"]]
            gain, relative = gain_description(c, model)
            automatic_results.append(
                f"For {c['spec']['label']}, {methods[model['focus']]} has ROI MAE {ours:.6f} "
                f"versus {base:.6f} for {methods[model['baseline']]} ({gain})."
            )
    conclusion = takeaway.strip()
    first_sentence = topic.rstrip(".")
    if demo_note:
        first_sentence += "; " + demo_note[0].lower() + demo_note[1:].rstrip(".")
    first_sentence += "."
    second_sentence = (selection.rstrip(".") + "; " if selection else "")
    second_sentence += "amber boxes locate the matched crops and arrows mark the selected details."
    if not any(c["annotations"] for c in model["cases"]):
        second_sentence = second_sentence.replace(" and arrows mark the selected details", "")
    residual_sentence = ""
    if model["active_residuals"]:
        residual_sentence = (
            f"Residuals show mean absolute channel differences to {methods[model['reference']]} "
            f"after the declared pixel range is mapped to [0, 1], using one 0–{model['residual_vmax']:.3g} "
            "scale; labels give ROI MAE and its relative change from the baseline."
        )
    full = " ".join(x for x in [first_sentence, second_sentence, residual_sentence, conclusion] if x)
    (stage/"caption.md").write_text(full+"\n", encoding="utf-8")
    (stage/"body_template.md").write_text(
        "# Body paragraph\n\n"
        "We compare [methods] on [dataset / evaluation setting] to examine [the paper's specific challenge]. "
        "Figure [N] shows [the approved visible finding], with the matched crops locating the relevant detail. "
        "[Connect this finding to the method component and corresponding quantitative experiment.]\n\n"
        "## Values computed from the displayed crops\n\n"
        + ("\n".join(automatic_results) if automatic_results else
           "Use the approved qualitative finding and its quantitative experiment reference here.")
        + "\n", encoding="utf-8")
    body_example = " ".join([caption["body_example"].strip(), *automatic_results])
    (stage/"body_example.md").write_text(body_example+"\n", encoding="utf-8")
    generated = {
        "topic": topic, "selection": selection, "reading_instructions": reading,
        "one_sentence_conclusion": conclusion, "computed_results": automatic_results,
        "body_example": body_example,
        "method_order": model["method_ids"], "figure_id": model["figure_id"],
    }
    (stage/"caption_fields.json").write_text(json.dumps(generated, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    return generated


def save_numeric_layers(model: dict, stage: Path) -> list[dict]:
    crop_dir, residual_dir = stage/"roi_crops", stage/"residual_arrays"
    crop_dir.mkdir()
    if model["active_residuals"]:
        residual_dir.mkdir()
    records = []
    for case in model["cases"]:
        for mid in model["method_ids"]:
            stem = f"{case['id']}__{mid}"
            raw_path = crop_dir/(stem+".npy")
            np.save(raw_path, case["crops"][mid], allow_pickle=False)
            preview_path = crop_dir/(stem+".png")
            preview = np.rint(case["normalized_crops"][mid]*255).astype(np.uint8)
            Image.fromarray(preview).save(preview_path)
            row = {
                "case_id": case["id"], "method_id": mid,
                "roi_xywh": list(case["roi"]), "raw_crop": raw_path.relative_to(stage).as_posix(),
                "display_crop": preview_path.relative_to(stage).as_posix(),
                "display_export": "8-bit preview with the common declared range; exact source values are in .npy",
            }
            if mid in case["residual_arrays"]:
                rp = residual_dir/(stem+".npy")
                np.save(rp, case["residual_arrays"][mid], allow_pickle=False)
                row["residual_array"] = rp.relative_to(stage).as_posix()
                row["roi_mae"] = case["roi_mae"][mid]
            records.append(row)
    return records


def build(config_path: str | Path, output_dir: str | Path | None = None, *,
          overwrite: bool = False) -> dict:
    config_path = Path(config_path).expanduser().resolve()
    model = validate_config(config_path)
    if output_dir is None:
        output = local_path(model["config"].get("output_dir", "outputs/"+model["figure_id"]),
                            config_path.parent, "output_dir")
    else:
        output = Path(output_dir).expanduser().resolve()
    source_guard(output, model)
    if output.exists():
        require(output.is_dir(), f"Output path is not a directory: {output}")
        require(overwrite or not any(output.iterdir()),
                f"Output directory is not empty: {output}. Use --overwrite for a generated output folder.")
        if any(output.iterdir()):
            existing_audit = output/"audit.json"
            require(existing_audit.is_file(),
                    f"{output}: --overwrite only replaces a folder created by this renderer (audit.json required).")
            prior = load_json(existing_audit)
            require(prior.get("generator") == "qualitative_grid" and
                    prior.get("figure_id") == model["figure_id"],
                    f"{output}: existing audit belongs to a different artifact.")
    output.parent.mkdir(parents=True, exist_ok=True)
    original_hashes = {str(p): digest(p) for p in model["source_paths"]}
    stage = Path(tempfile.mkdtemp(prefix=".qualitative-grid-", dir=str(output.parent)))
    try:
        numeric = save_numeric_layers(model, stage)
        fig, geometry = create_figure(model)
        stem = model["figure_id"]
        metadata_pdf = {"Title": model["config"]["title"], "Author": "Qualitative grid scaffold",
                        "Creator": "render_grid.py", "CreationDate": None, "ModDate": None}
        with plt.rc_context({"svg.fonttype": "none", "svg.image_inline": True, "svg.hashsalt": "qualitative_grid_v1", "pdf.fonttype": 42}):
            fig.savefig(stage/(stem+".pdf"), metadata=metadata_pdf)
            fig.savefig(stage/(stem+".svg"), metadata={"Date": None})
            fig.savefig(stage/(stem+".png"), dpi=model["layout"]["output_dpi"])
        plt.close(fig)
        proof_dpi = model["layout"]["proof_dpi"]
        with fitz.open(stage/(stem+".pdf")) as document:
            page = document[0]
            page.get_pixmap(matrix=fitz.Matrix(proof_dpi/72, proof_dpi/72),
                           alpha=False).save(stage/(stem+"_actual_size.png"))
            pdf_info = {
                "page_count": len(document), "width_mm": page.rect.width/72*25.4,
                "height_mm": page.rect.height/72*25.4,
                "fonts": [list(item) for item in page.get_fonts(full=True)],
                "text": page.get_text(),
                "proof_dpi": proof_dpi,
            }
        text = text_outputs(model, stage)
        for p in model["source_paths"]:
            require(digest(p) == original_hashes[str(p)], f"Source changed during rendering: {p}")
        summary_cases = []
        for case in model["cases"]:
            gain, relative = gain_description(case, model)
            summary_cases.append({
                "case_id": case["id"], "label": case["spec"]["label"], "roi_xywh": list(case["roi"]),
                "shape": list(case["shape"]), "value_range": case["value_range"],
                "sources": case["sources"], "roi_mae": case["roi_mae"],
                "focus_gain_text": gain, "focus_relative_reduction_percent": relative,
                "annotations": case["annotations"],
            })
        audit = {
            "schema_version": 1, "generator": "qualitative_grid", "generator_version": VERSION,
            "figure_id": model["figure_id"], "status": "GENERATED_AUTHOR_SELFCHECK",
            "created_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "config_path": str(config_path), "config_sha256": digest(config_path),
            "script_sha256": digest(Path(__file__).resolve()),
            "runtime": {"python": platform.python_version(), "platform": platform.platform(),
                        "numpy": np.__version__, "Pillow": Image.__version__,
                        "matplotlib": matplotlib.__version__, "PyMuPDF": fitz.VersionBind},
            "method_order": model["method_ids"], "focus_method": model["focus"],
            "baseline_method": model["baseline"], "reference_method": model["reference"],
            "resampling_policy": "none", "alignment_confirmed": True,
            "display_interpolation": model["config"].get("display_interpolation", "none"),
            "residuals": {
                "active": model["active_residuals"], "scope": "roi",
                "exact_reference_confirmed": model["active_residuals"],
                "formula": "mean_c(abs((prediction-reference)/(value_max-value_min)))",
                "color_map": model["residual_cmap"], "vmin": 0,
                "vmax": model["residual_vmax"], "observed_max": model["residual_max"],
                "all_zero": model["active_residuals"] and model["residual_max"] == 0,
                "shared_across_all_cases_and_methods": True,
            },
            "figure_geometry": geometry, "pdf": pdf_info, "cases": summary_cases,
            "numeric_layers": numeric, "caption_fields": text,
            "source_hashes_unchanged": True, "outputs": [],
            "independent_review": "Not performed by this generator.",
        }
        for file in sorted(stage.rglob("*")):
            if file.is_file():
                audit["outputs"].append({"path": file.relative_to(stage).as_posix(),
                                         "sha256": digest(file), "bytes": file.stat().st_size})
        (stage/"audit.json").write_text(json.dumps(audit, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
        if not output.exists():
            stage.replace(output)
        else:
            # Only renderer-owned previous outputs are replaced. Unknown files stay intact.
            previous = load_json(output/"audit.json") if (output/"audit.json").is_file() else {}
            previous_paths = {"audit.json"}
            removable = []
            for record in previous.get("outputs", []):
                relative = Path(record["path"])
                require(not relative.is_absolute() and ".." not in relative.parts,
                        "Existing audit contains an unsafe output path.")
                old = output/relative
                require(old.resolve().is_relative_to(output), "Existing output path escapes the output directory.")
                previous_paths.add(relative.as_posix())
                if old.is_file():
                    removable.append(old)
            replacements = []
            for file in sorted(stage.rglob("*")):
                if file.is_file():
                    relative = file.relative_to(stage)
                    dest = output/relative
                    require(dest.resolve().is_relative_to(output), "Output path escapes through a symbolic link.")
                    require(not dest.exists() or relative.as_posix() in previous_paths,
                            f"Output would overwrite an untracked file: {dest}")
                    replacements.append((file, dest))
            for old in removable:
                old.unlink()
            for file, dest in replacements:
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(file, dest)
            shutil.rmtree(stage)
        return {"output_dir": str(output), "figure_id": stem,
                "artifacts": [str(output/(stem+ext)) for ext in (".pdf", ".svg", ".png")],
                "audit": str(output/"audit.json"), "status": audit["status"]}
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path(__file__).with_name("demo_with_gt.json"),
                        help="JSON config; relative image paths are based on this file.")
    parser.add_argument("--output", type=Path, default=None,
                        help="Output directory. Relative CLI paths use the caller's current directory.")
    parser.add_argument("--overwrite", action="store_true", help="Replace outputs previously created by this renderer.")
    args = parser.parse_args(argv)
    try:
        result = build(args.config, args.output, overwrite=args.overwrite)
    except (GridInputError, OSError) as exc:
        print(json.dumps({"status": "INPUT_ERROR", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
