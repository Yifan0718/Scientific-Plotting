#!/usr/bin/env python3
"""Author self-checks for exact crops, residuals, contracts, and portable CLI use."""
from __future__ import annotations
import argparse
import copy
import datetime as dt
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image
import fitz

from render_grid import build, validate_config, GridInputError, digest

ROOT = Path(__file__).resolve().parent


def fixture(path: Path):
    path.mkdir(parents=True, exist_ok=True)
    reference = np.zeros((8, 10, 3), dtype=np.uint8) + [20, 30, 40]
    reference = reference.astype(np.uint8)
    ours = reference + np.array([1, 2, 3], dtype=np.uint8)
    baseline = reference + 10
    for mid, array in (("baseline", baseline), ("ours", ours), ("reference", reference)):
        Image.fromarray(array).save(path/(mid+".png"))
    cfg = {
        "schema_version": 1, "figure_id": "test_grid", "title": "Known image comparison",
        "methods": [{"id": "baseline", "label": "Baseline"},
                    {"id": "ours", "label": "Ours"},
                    {"id": "reference", "label": "Reference"}],
        "method_order": ["baseline", "ours", "reference"],
        "focus_method": "ours", "baseline_method": "baseline",
        "resampling_policy": "none", "alignment_confirmed": True,
        "display_interpolation": "none", "value_range": [0, 255],
        "residuals": {"mode": "required", "reference_method": "reference", "exact_reference_confirmed": True,
                      "vmax": "data_max", "zero_error_vmax": 1.0},
        "cases": [{"id": "known", "label": "Known channels", "roi": [2, 1, 5, 4],
                   "images": {m: m+".png" for m in ("baseline", "ours", "reference")},
                   "annotations": [{"id": "detail", "view": "roi",
                                    "methods": ["baseline", "ours", "reference"],
                                    "target": [3, 2], "tail": [5, 3]}]}],
        "layout": {"width_mm": 180, "output_dpi": 96, "proof_dpi": 96},
        "caption": {"topic": "Known-value demonstration.", "takeaway": "Ours has lower ROI MAE.", "body_example": "The matched crops localize the measured error reduction."},
    }
    return cfg, {"reference": reference, "ours": ours, "baseline": baseline}


def write_config(folder, cfg, name="config.json"):
    p = folder/name
    p.write_text(json.dumps(cfg, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    return p


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, default=ROOT/"SELF_CHECK.json")
    args = parser.parse_args(argv)
    report_path = args.report.expanduser().resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory(prefix="qualitative-selfcheck-", dir=report_path.parent) as temp_name:
        temp = Path(temp_name)
        counter = 0

        def check(name, fn):
            nonlocal counter
            counter += 1
            folder = temp/(f"{counter:02d} "+name+" Ω")
            cfg, arrays = fixture(folder)
            try:
                detail = fn(folder, cfg, arrays)
                results.append({"check": name, "status": "PASS", "detail": detail or "Verified."})
            except Exception as exc:
                results.append({"check": name, "status": "FAIL",
                                "detail": f"{type(exc).__name__}: {exc}"})

        def rejection(mutator, substring):
            def execute(folder, cfg, arrays):
                mutator(folder, cfg, arrays)
                path = write_config(folder, cfg)
                try:
                    validate_config(path)
                except GridInputError as exc:
                    assert substring.lower() in str(exc).lower(), str(exc)
                    return str(exc)
                raise AssertionError("Invalid input was accepted.")
            return execute

        def numeric_check(folder, cfg, arrays):
            model = validate_config(write_config(folder, cfg))
            case = model["cases"][0]
            for mid in arrays:
                np.testing.assert_array_equal(case["crops"][mid], arrays[mid][1:5, 2:7])
            np.testing.assert_allclose(case["residual_arrays"]["ours"],
                                       np.full((4, 5), 2/255), rtol=0, atol=1e-15)
            np.testing.assert_allclose(case["residual_arrays"]["baseline"],
                                       np.full((4, 5), 10/255), rtol=0, atol=1e-15)
            assert abs(case["roi_mae"]["ours"] - 2/255) < 1e-15
            assert abs(model["residual_vmax"] - 10/255) < 1e-15
            return "Exact shared crop; RGB channel mean residual 2/255 versus 10/255."

        check("known RGB crop and residual arithmetic", numeric_check)

        def gray_check(folder, cfg, arrays):
            for mid, v in (("reference", 10), ("baseline", 17), ("ours", 12)):
                np.save(folder/(mid+".npy"), np.full((7, 9), v, dtype=np.uint16))
                cfg["cases"][0]["images"][mid] = mid+".npy"
            cfg["value_range"] = [0, 65535]
            model = validate_config(write_config(folder, cfg))
            assert abs(model["cases"][0]["roi_mae"]["ours"] - 2/65535) < 1e-15
            assert model["cases"][0]["crops"]["ours"].dtype == np.uint16
            return "Grayscale uint16 source values preserved; one common 0–65535 normalization."

        check("grayscale uint16 exact values", gray_check)

        def zero_check(folder, cfg, arrays):
            for mid in ("baseline", "ours"):
                Image.fromarray(arrays["reference"]).save(folder/(mid+".png"))
            model = validate_config(write_config(folder, cfg))
            assert model["residual_max"] == 0
            assert model["residual_vmax"] == 1
            assert model["cases"][0]["roi_mae"] == {"baseline": 0, "ours": 0}
            out = folder/"zero_output"
            build(folder/"config.json", out)
            audit = json.loads((out/"audit.json").read_text(encoding="utf-8"))
            assert audit["residuals"]["all_zero"] is True
            assert audit["residuals"]["vmin"] == 0 and audit["residuals"]["vmax"] == 1
            return "All-zero residuals have a finite shared 0–1 scale and exact zero metrics."

        check("zero residual common scale", zero_check)

        def no_reference(folder, cfg, arrays):
            cfg["methods"] = cfg["methods"][:2]
            cfg["method_order"] = ["baseline", "ours"]
            cfg["residuals"] = {"mode": "auto", "reference_method": None}
            del cfg["cases"][0]["images"]["reference"]
            cfg["cases"][0]["annotations"][0]["methods"] = ["baseline", "ours"]
            path = write_config(folder, cfg)
            out = folder/"no_reference_output"
            build(path, out)
            audit = json.loads((out/"audit.json").read_text(encoding="utf-8"))
            assert not audit["residuals"]["active"]
            assert not (out/"residual_arrays").exists()
            assert "residuals" not in (out/"caption.md").read_text(encoding="utf-8").lower()
            assert audit["method_order"] == ["baseline", "ours"]
            return "Comparison-only grid rendered normally; its caption and files contain no residual panel."

        check("no reference normal comparison", no_reference)

        def export_check(folder, cfg, arrays):
            path = write_config(folder, cfg)
            source_before = {p: digest(p) for p in folder.glob("*.png")}
            out = folder/"export"
            build(path, out)
            audit = json.loads((out/"audit.json").read_text(encoding="utf-8"))
            assert source_before == {p: digest(p) for p in source_before}
            with fitz.open(out/"test_grid.pdf") as doc:
                assert len(doc) == 1
                assert abs(doc[0].rect.width/72*25.4-180) < 0.01
                assert "Ours" in doc[0].get_text()
                assert "80.0% lower MAE" in doc[0].get_text()
                assert len(doc[0].get_fonts()) > 0
            svg = ET.parse(out/"test_grid.svg")
            ns = {"s": "http://www.w3.org/2000/svg"}
            texts = svg.findall(".//s:text", ns)
            assert any("Ours" in "".join(t.itertext()) for t in texts)
            images = svg.findall(".//s:image", ns)
            assert len(images) >= 8
            for image in images:
                href = image.get("{http://www.w3.org/1999/xlink}href", "")
                assert href.startswith("data:image/png;base64,")
            ids = {e.get("id") for e in svg.iter() if e.get("id")}
            assert "roi_box_known_ours" in ids and "arrow_known_ours_detail" in ids
            np.testing.assert_array_equal(np.load(out/"roi_crops/known__ours.npy"),
                                          arrays["ours"][1:5, 2:7])
            assert "80.0% lower MAE" in audit["cases"][0]["focus_gain_text"]
            assert "80.0% lower mae" in (out/"body_example.md").read_text(encoding="utf-8").lower()
            assert audit["caption_fields"]["body_example"] == (out/"body_example.md").read_text(encoding="utf-8").strip()
            for item in audit["outputs"]:
                assert digest(out/item["path"]) == item["sha256"]
            with Image.open(out/"test_grid_actual_size.png") as im:
                assert abs(im.width-180/25.4*96) <= 1
            return "PDF physical width, fonts/text, SVG editable labels/embedded images, ROI/arrow IDs, PNG proof and output hashes checked."

        check("PDF SVG PNG numeric layer exports", export_check)

        def default_title(folder, cfg, arrays):
            cfg.pop("title")
            model = validate_config(write_config(folder, cfg))
            assert model["config"]["title"] == "Aligned qualitative comparison"
            return "Missing optional title receives the same validated default used by rendering."

        check("optional title default", default_title)
        check("missing conclusion rejected",
              rejection(lambda f,c,a: c["caption"].__setitem__("takeaway", ""), "caption.takeaway"))
        check("unfilled conclusion rejected",
              rejection(lambda f,c,a: c["caption"].__setitem__("takeaway", "Ours preserves [the specific structure established by the evidence]."), "placeholder"))
        check("missing manuscript paragraph rejected",
              rejection(lambda f,c,a: c["caption"].pop("body_example"), "caption.body_example"))
        check("unfilled manuscript paragraph rejected",
              rejection(lambda f,c,a: c["caption"].__setitem__("body_example", "[Explain how the visible finding connects to the method and experiment.]"), "placeholder"))
        check("unfilled topic rejected",
              rejection(lambda f,c,a: c["caption"].__setitem__("topic", "Comparison on [dataset / evaluation setting]."), "placeholder"))

        def repeat_svg(folder, cfg, arrays):
            path=write_config(folder, cfg)
            first, second = folder/"first_export", folder/"second_export"
            build(path, first);build(path, second)
            for suffix in (".svg", ".pdf", ".png"):
                assert (first/("test_grid"+suffix)).read_bytes() == (second/("test_grid"+suffix)).read_bytes()
            return "Repeated same-runtime SVG/PDF/PNG exports are byte-identical; SVG identifiers are deterministic."
        check("deterministic vector and raster exports", repeat_svg)
        check("Windows reserved filename rejected",
              rejection(lambda f,c,a: c.__setitem__("figure_id", "CON"), "reserved filename"))
        check("malformed annotation methods rejected",
              rejection(lambda f,c,a: c["cases"][0]["annotations"][0].__setitem__("methods", [{}]), "known IDs"))
        check("exact reference declaration required",
              rejection(lambda f,c,a: c["residuals"].pop("exact_reference_confirmed"), "exact_reference_confirmed"))

        def multiple_cases(folder, cfg, arrays):
            second = copy.deepcopy(cfg["cases"][0])
            second["id"] = "second"
            Image.fromarray(arrays["reference"] + 50).save(folder/"strong_baseline.png")
            second["images"]["baseline"] = "strong_baseline.png"
            cfg["cases"].append(second)
            model = validate_config(write_config(folder, cfg))
            assert abs(model["residual_vmax"] - 50/255) < 1e-15
            assert abs(model["cases"][0]["roi_mae"]["baseline"] - 10/255) < 1e-15
            return "One scale includes the maximum from the second case; first-case values remain unchanged."

        check("one residual scale across cases", multiple_cases)

        def grouped_layout(folder, cfg, arrays):
            second = copy.deepcopy(cfg["cases"][0])
            second.update({"id": "second", "label": "Second detail"})
            cfg["cases"].append(second)
            cfg["layout"].update({"case_columns": 2, "margin_mm": 4,
                                  "column_gap_mm": 2, "case_gap_mm": 5,
                                  "overview_height_mm": 28, "detail_max_height_mm": 24})
            out = folder/"grouped_output"
            build(write_config(folder, cfg), out)
            audit = json.loads((out/"audit.json").read_text(encoding="utf-8"))
            geo = audit["figure_geometry"]
            assert geo["case_columns"] == 2 and abs(geo["cell_width_mm"] - 26.5) < 1e-12
            assert geo["height_mm"] < 160
            assert {item["case_group_column"] for item in geo["geometry"]} == {0, 1}
            first = next(item for item in geo["geometry"] if item["case_id"] == "known" and item["method_id"] == "ours")
            second_geo = next(item for item in geo["geometry"] if item["case_id"] == "second" and item["method_id"] == "ours")
            assert second_geo["full_rect_mm"][0] > first["full_rect_mm"][0] + 70
            assert abs(first["roi_rect_mm"][2] - 26.5) < 1e-10
            np.testing.assert_array_equal(np.load(out/"roi_crops/second__ours.npy"), arrays["ours"][1:5, 2:7])
            assert "Second detail" in audit["pdf"]["text"]
            return "Two complete case groups occupy separate columns, preserving 26.5 mm image/crop widths and exact arrays."

        check("compact side by side case groups", grouped_layout)
        check("unsupported case layout rejected",
              rejection(lambda f,c,a: c["layout"].__setitem__("case_columns", 3), "case_columns"))

        check("duplicate method ids rejected",
              rejection(lambda f,c,a: c["methods"].__setitem__(1, copy.deepcopy(c["methods"][0])), "unique"))
        check("method order mismatch rejected",
              rejection(lambda f,c,a: c.__setitem__("method_order", ["ours", "baseline", "reference"]), "method_order"))
        check("missing method image rejected",
              rejection(lambda f,c,a: c["cases"][0]["images"].pop("ours"), "exactly"))
        check("unknown focus method rejected",
              rejection(lambda f,c,a: c.__setitem__("focus_method", "missing"), "focus_method"))
        check("identical focus baseline rejected",
              rejection(lambda f,c,a: c.__setitem__("baseline_method", "ours"), "distinct"))
        check("duplicate case ids rejected",
              rejection(lambda f,c,a: c["cases"].append(copy.deepcopy(c["cases"][0])), "duplicate case"))
        check("ROI beyond image rejected",
              rejection(lambda f,c,a: c["cases"][0].__setitem__("roi", [6, 1, 5, 4]), "exceeds"))
        check("negative ROI rejected",
              rejection(lambda f,c,a: c["cases"][0].__setitem__("roi", [-1, 1, 5, 4]), "nonnegative"))
        check("empty ROI rejected",
              rejection(lambda f,c,a: c["cases"][0].__setitem__("roi", [1, 1, 0, 4]), "positive"))
        check("fractional ROI rejected",
              rejection(lambda f,c,a: c["cases"][0].__setitem__("roi", [1.5, 1, 5, 4]), "integers"))
        check("resampling policy rejected",
              rejection(lambda f,c,a: c.__setitem__("resampling_policy", "resize_to_fit"), "resampling_policy"))
        check("alignment declaration required",
              rejection(lambda f,c,a: c.__setitem__("alignment_confirmed", False), "alignment_confirmed"))
        check("unsupported display interpolation rejected",
              rejection(lambda f,c,a: c.__setitem__("display_interpolation", "invented"), "display_interpolation"))
        check("unknown reference rejected",
              rejection(lambda f,c,a: c["residuals"].__setitem__("reference_method", "missing"), "reference_method"))
        check("required residual missing reference rejected",
              rejection(lambda f,c,a: c["residuals"].__setitem__("reference_method", None), "no reference"))
        check("residual color clipping rejected",
              rejection(lambda f,c,a: c["residuals"].__setitem__("vmax", 0.001), "clips"))
        check("false residual formula rejected",
              rejection(lambda f,c,a: c["residuals"].__setitem__("formula", "estimated_error"), "formula"))
        check("arrow outside ROI rejected",
              rejection(lambda f,c,a: c["cases"][0]["annotations"][0].__setitem__("target", [8, 6]), "outside the shared roi"))
        check("arrow unknown method rejected",
              rejection(lambda f,c,a: c["cases"][0]["annotations"][0].__setitem__("methods", ["missing"]), "known ids"))
        check("duplicate arrow id rejected",
              rejection(lambda f,c,a: c["cases"][0]["annotations"].append(copy.deepcopy(c["cases"][0]["annotations"][0])), "duplicate annotation"))
        check("pixel range mismatch rejected",
              rejection(lambda f,c,a: c.__setitem__("value_range", [0, 1]), "falls outside"))
        check("zero pixel range rejected",
              rejection(lambda f,c,a: c.__setitem__("value_range", [0, 0]), "exceed"))

        def bad_shape(f,c,a):
            Image.fromarray(np.zeros((9, 10, 3), dtype=np.uint8)).save(f/"ours.png")
        check("different sizes rejected", rejection(bad_shape, "dimensions/channels"))
        def bad_channels(f,c,a):
            Image.fromarray(np.zeros((8, 10), dtype=np.uint8)).save(f/"ours.png")
        check("different channel counts rejected", rejection(bad_channels, "dimensions/channels"))
        def alpha(f,c,a):
            Image.fromarray(np.zeros((8, 10, 4), dtype=np.uint8)).save(f/"ours.png")
        check("alpha input needs explicit preparation", rejection(alpha, "unsupported"))
        def nan_pixels(f,c,a):
            arr = np.zeros((8, 10, 3), dtype=np.float64); arr[1,2,0] = np.nan
            np.save(f/"nan.npy", arr); c["cases"][0]["images"]["ours"] = "nan.npy"
        check("NaN pixels rejected", rejection(nan_pixels, "non-finite"))
        def inf_pixels(f,c,a):
            arr = np.zeros((8, 10, 3), dtype=np.float64); arr[1,2,0] = np.inf
            np.save(f/"inf.npy", arr); c["cases"][0]["images"]["ours"] = "inf.npy"
        check("infinite pixels rejected", rejection(inf_pixels, "non-finite"))
        def orientation(f,c,a):
            image = Image.fromarray(a["ours"]); exif = Image.Exif(); exif[274] = 6
            image.save(f/"oriented.jpg", exif=exif)
            c["cases"][0]["images"]["ours"] = "oriented.jpg"
        check("EXIF orientation needs explicit preparation", rejection(orientation, "EXIF"))
        check("source hash mismatch rejected", rejection(
            lambda f,c,a: c["cases"][0]["images"].__setitem__("ours", {"path":"ours.png","expected_sha256":"0"*64}), "SHA-256"))

        def source_overwrite(folder,cfg,arrays):
            path = write_config(folder,cfg)
            before = {p: digest(p) for p in folder.glob("*.png")}
            try:
                build(path, folder, overwrite=True)
            except GridInputError as exc:
                assert "source/config" in str(exc)
            else:
                raise AssertionError("Source folder was accepted as output.")
            assert before == {p: digest(p) for p in before}
            return "Source-containing output directory rejected before writes; source hashes unchanged."
        check("output cannot overwrite source", source_overwrite)

        def unrelated_output(folder,cfg,arrays):
            path=write_config(folder,cfg)
            out=folder/"unrelated";out.mkdir();(out/"valuable.txt").write_text("keep", encoding="utf-8")
            try:
                build(path,out,overwrite=True)
            except GridInputError as exc:
                assert "audit.json" in str(exc)
            else: raise AssertionError("Unrelated folder accepted for overwrite.")
            assert (out/"valuable.txt").read_text(encoding="utf-8")=="keep"
            return "Unrelated nonempty folder preserved."
        check("overwrite requires owned output folder", unrelated_output)

        def owned_output(folder,cfg,arrays):
            path=write_config(folder,cfg);out=folder/"owned"
            build(path,out)
            extra=out/"notes.txt";extra.write_text("keep",encoding="utf-8")
            build(path,out,overwrite=True)
            assert extra.read_text(encoding="utf-8")=="keep"
            try: build(path,out)
            except GridInputError as exc: assert "not empty" in str(exc)
            else: raise AssertionError("Existing output accepted without --overwrite.")
            return "Explicit rebuild replaces generator files and preserves unrelated notes."
        check("owned output explicit rebuild", owned_output)

        def cli_paths(folder,cfg,arrays):
            path=write_config(folder,cfg,"input with spaces 中文.json")
            cwd=folder/"different cwd";cwd.mkdir()
            out=folder/"results with spaces 中文"
            run=subprocess.run([sys.executable,str(ROOT/"render_grid.py"),
                                "--config",str(path),"--output",str(out)],
                               cwd=cwd,capture_output=True,text=True,encoding="utf-8",check=False)
            assert run.returncode==0,run.stderr
            response=json.loads(run.stdout)
            assert response["figure_id"]=="test_grid"
            assert (out/"test_grid.pdf").is_file()
            return {"returncode":run.returncode,"paths":"Spaces and Unicode","cwd":"Different from script/config folders","shell":False}
        check("CLI arbitrary cwd spaces Unicode", cli_paths)

        def frozen_sources(folder,cfg,arrays):
            manifest=json.loads((ROOT/"ASSET_SOURCES.json").read_text(encoding="utf-8"))
            for entry in manifest["assets"]:
                assert digest(ROOT/entry["file"])==entry["sha256"]
            return {"assets_checked":[x["asset_id"] for x in manifest["assets"]]}
        check("offline reference images match provenance", frozen_sources)

    report = {
        "schema_version": 1, "review_type": "AUTHOR_SELFCHECK",
        "independent_review": False,
        "status": "PASS" if all(r["status"]=="PASS" for r in results) else "FAIL",
        "executed_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "runtime": {"python":platform.python_version(),"platform":platform.platform()},
        "platforms_actually_executed":[platform.system()],
        "recommended_ci_matrix":{"os":["ubuntu-latest","windows-latest","macos-latest"],"python":["3.11","3.12"]},
        "script_sha256":digest(ROOT/"render_grid.py"),"selfcheck_sha256":digest(Path(__file__).resolve()),
        "passed":sum(r["status"]=="PASS" for r in results),"total":len(results),"checks":results,
    }
    report_path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps({"report":str(report_path),"status":report["status"],
                      "passed":report["passed"],"total":report["total"]},ensure_ascii=False,indent=2))
    return 0 if report["status"]=="PASS" else 1


if __name__=="__main__":
    raise SystemExit(main())
