#!/usr/bin/env python3
"""Read-only schema-2 figure/version/review validation; not quality certification."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import sys

DIMENSIONS = ("science_data", "reader_understanding", "visual_style",
              "actual_size", "text_consistency", "reproducibility")
REQUIRED_KINDS = {"editable_source", "publication_export", "raster_preview",
                  "manuscript_page_preview", "caption", "manuscript_context"}
VISUAL_KINDS = {"publication_export", "raster_preview", "manuscript_page_preview"}
CORE_SCALES = {"full_resolution", "detail", "actual_size", "manuscript_page"}
ALL_SCALES = CORE_SCALES | {"grayscale", "color_accessibility"}
SEVERITIES = {"P0": 0, "P1": 1, "P2": 2}
SCOPES = {"analysis_reproduction", "plot_reproduction", "schematic"}
PLOT_INPUT_ROLES = {"summary_table", "source_summary", "model_output"}


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def validate(record, root):
    errors = []
    root = root.resolve()

    def fail(message):
        errors.append(message)

    def text(value):
        return isinstance(value, str) and bool(value.strip())

    def obj(value, label):
        if not isinstance(value, dict):
            fail(label + ": must be an object")
            return {}
        return value

    def seq(value, label, nonempty=False):
        if not isinstance(value, list):
            fail(label + ": must be a list")
            return []
        if nonempty and not value:
            fail(label + ": must not be empty")
        return value

    def strings(value, label, nonempty=False):
        values = seq(value, label, nonempty)
        if any(not text(x) for x in values):
            fail(label + ": entries must be non-empty strings")
        return [x for x in values if text(x)]

    def timestamp(value, label):
        try:
            if not text(value):
                raise ValueError()
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if parsed.tzinfo is None or parsed.utcoffset() is None:
                raise ValueError()
            return parsed
        except (ValueError, TypeError):
            fail(label + ": timezone-aware ISO 8601 timestamp required")
            return None

    def file_path(rel, label):
        if not text(rel):
            fail(label + ": missing evidence path")
            return None
        p = root / rel
        if (Path(rel).is_absolute() or ".." in Path(rel).parts or "\\" in rel
                or not p.resolve().is_relative_to(root)):
            fail(label + ": path must be relative and under root")
            return None
        q = p
        while q != root:
            if q.is_symlink():
                fail(label + ": symbolic links are not permitted")
                return None
            q = q.parent
        if not p.is_file() or not p.stat().st_size:
            fail(label + ": missing/empty file " + rel)
            return None
        return p

    def artifact(item, label):
        item = obj(item, label)
        p = file_path(item.get("path"), label)
        value = item.get("sha256")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
            fail(label + ": invalid SHA-256")
            return None
        if p and sha(p) != value:
            fail(label + ": artifact hash mismatch")
            return None
        # Identity follows the checked file, not the spelling supplied in JSON.
        # file_path has already rejected symlinks, traversal and outside paths.
        # Do not casefold: distinct case-sensitive POSIX filenames stay distinct.
        return (p.resolve().relative_to(root).as_posix(), value) if p else None

    def evidence(items, label):
        for rel in strings(items, label, nonempty=True):
            file_path(rel, label)

    record = obj(record, "release record")
    if record.get("schema_version") != 2:
        fail("Unsupported schema_version; use schema 2")
    if not text(record.get("release_id")):
        fail("release_id is missing")
    if record.get("status") != "READY_FOR_GATE":
        fail("status must be READY_FOR_GATE after actual work")
    ids = strings(record.get("figure_ids"), "figure_ids", nonempty=True)
    if len(ids) != len(set(ids)):
        fail("figure_ids must be unique")
    figures = set(ids)
    versions = obj(record.get("figure_versions"), "figure_versions")
    if set(versions) != figures or any(not text(v) for v in versions.values()):
        fail("figure_versions must identify exactly one final version per figure")
    evidence(record.get("spec_files"), "spec_files")

    # Freeze objects before final review; release never regenerates them.
    final = seq(record.get("final_artifacts"), "final_artifacts", nonempty=True)
    final_keys, final_kinds, exact_final, seen_final = {}, {}, {}, set()
    for i, raw in enumerate(final):
        item = obj(raw, "final artifact")
        key = artifact(item, "final artifact " + str(i))
        fid, version, kind = item.get("figure_id"), item.get("version_id"), item.get("kind")
        if fid not in figures or version != versions.get(fid) or not text(kind):
            fail("Final artifact: unknown figure, incorrect version, or missing kind")
            continue
        ident = (fid, version, kind, key[0] if key else item.get("path"))
        if ident in seen_final:
            fail("Duplicate final artifact: " + str(ident))
        seen_final.add(ident)
        if key:
            final_keys.setdefault(fid, set()).add(key)
            final_kinds.setdefault(fid, set()).add(kind)
            exact_final.setdefault(fid, set()).add((kind, key))
    for fid in figures:
        missing = REQUIRED_KINDS - final_kinds.get(fid, set())
        if missing:
            fail(fid + ": missing final artifact kinds " + ", ".join(sorted(missing)))

    # Six dimensions for every exact final figure version, not only the bundle.
    quality, scale_requirements, scale_exceptions = {}, {}, {}
    for raw in seq(record.get("quality_checks"), "quality_checks", nonempty=True):
        item = obj(raw, "quality check")
        fid = item.get("figure_id")
        if fid not in figures or item.get("version_id") != versions.get(fid):
            fail("quality_checks: unknown figure or incorrect final version")
            continue
        if fid in quality:
            fail(fid + ": duplicate quality_checks entry")
        quality[fid] = item
        requirements = obj(item.get("scale_requirements"), fid + " scale_requirements")
        if set(requirements) != ALL_SCALES:
            fail(fid + ": scale_requirements must explicitly address all six scales")
        required, exceptions = set(), {}
        for scale in ALL_SCALES:
            requirement = obj(requirements.get(scale), fid + " " + scale)
            if requirement.get("required") is True:
                required.add(scale)
            elif requirement.get("required") is False and scale not in CORE_SCALES:
                if not text(requirement.get("reason")):
                    fail(fid + " " + scale + ": not-applicable reason is missing")
                evidence(requirement.get("evidence_paths"), fid + " " + scale + " applicability")
                exceptions[scale] = requirement.get("reason")
            else:
                fail(fid + " " + scale + ": required boolean is missing or a core scale was waived")
        scale_requirements[fid], scale_exceptions[fid] = required, exceptions
        checks = obj(item.get("checks"), fid + " quality checks")
        for dim in DIMENSIONS:
            check = obj(checks.get(dim), fid + " " + dim)
            if check.get("status") != "PASS":
                fail(fid + " " + dim + ": must be PASS")
            evidence(check.get("evidence_paths"), fid + " " + dim)
    for fid in figures - set(quality):
        fail(fid + ": no per-figure quality_checks")

    # Panel inventory is an independent coverage declaration, never inferred
    # from the submitted validations (which could themselves omit a panel).
    panel_inventory = {}
    declared_panels = obj(record.get("figure_panel_ids", {}), "figure_panel_ids")
    for fid, raw_ids in declared_panels.items():
        if fid not in figures:
            fail("figure_panel_ids: unknown figure " + str(fid))
            continue
        panels = strings(raw_ids, fid + " declared panel_ids")
        if len(panels) != len(set(panels)):
            fail(fid + ": duplicate declared panel_id")
        panel_inventory[fid] = set(panels)
    spec_map = obj(record.get("figure_spec_files", {}), "figure_spec_files")
    for fid, rel in spec_map.items():
        if fid not in figures:
            fail("figure_spec_files: unknown figure " + str(fid))
            continue
        p = file_path(rel, fid + " figure spec")
        if not p:
            continue
        spec = obj(json.loads(p.read_text(encoding="utf-8")), fid + " figure spec")
        if spec.get("figure_id") != fid:
            fail(fid + ": figure spec identity mismatch")
        panels = []
        for panel in seq(spec.get("panels"), fid + " spec panels"):
            pid = panel if isinstance(panel, str) else obj(panel, fid + " spec panel").get("panel_id")
            if pid is None and isinstance(panel, dict):
                pid = panel.get("id")
            if not text(pid):
                fail(fid + ": spec panel needs a non-empty panel_id/id")
            else:
                panels.append(pid)
        if len(panels) != len(set(panels)):
            fail(fid + ": duplicate panel_id in figure spec")
        if fid in panel_inventory and panel_inventory[fid] != set(panels):
            fail(fid + ": release panel inventory differs from figure spec")
        panel_inventory[fid] = set(panels)

    input_uses = {}

    def canonical_kind(kind):
        if kind == "summary_table":
            return "source_summary"
        if kind in ("raw_data", "raw_samples", "original_observations"):
            return "raw_observations"
        return kind

    def source_selector(inp, label):
        raw = inp.get("source_selector")
        if raw is None:
            return None
        selector = obj(raw, label + " source_selector")
        kind = selector.get("type")
        if kind in ("sheet", "npz_array"):
            if set(selector) != {"type", "name"} or not text(selector.get("name")):
                fail(label + ": sheet/npz_array selector needs only type and non-empty name")
                return None
            name = selector["name"]
            # Excel sheet names are case-insensitive; NPZ array keys are not.
            key = (kind, name.casefold() if kind == "sheet" else name)
        elif kind == "hdf5_dataset":
            path = selector.get("path")
            if (set(selector) != {"type", "path"} or not text(path)
                    or not path.startswith("/") or ".." in path.split("/")):
                fail(label + ": HDF5 selector needs an absolute internal dataset path")
                return None
            key = (kind, "/" + "/".join(x for x in path.split("/") if x and x != "."))
        elif kind == "json_pointer":
            pointer = selector.get("pointer")
            if (set(selector) != {"type", "pointer"} or not isinstance(pointer, str)
                    or (pointer and not pointer.startswith("/")) or re.search(r"~(?![01])", pointer)):
                fail(label + ": JSON selector needs a valid JSON Pointer")
                return None
            key = (kind, pointer)
        elif kind == "csv_columns":
            columns = strings(selector.get("columns"), label + " selector columns", nonempty=True)
            if set(selector) != {"type", "columns"} or len(columns) != len(set(columns)):
                fail(label + ": CSV selector needs type and unique column names")
                return None
            key = (kind, tuple(sorted(columns)))
        else:
            fail(label + ": unsupported internal source_selector type")
            return None
        if not text(inp.get("source_locator")) or not text(inp.get("source_version", inp.get("version"))):
            fail(label + ": selected subsource needs a source locator and version")
        evidence(inp.get("provenance_evidence_paths"), label + " selected subsource provenance")
        return key

    def validate_data_leaf(item, label):
        scope = item.get("scope")
        if scope not in SCOPES:
            fail(label + ": each data scope must be analysis_reproduction, plot_reproduction, or schematic")
        roles = set()
        for raw_input in seq(item.get("frozen_inputs"), label + " frozen_inputs", nonempty=True):
            inp = obj(raw_input, label + " frozen input")
            key = artifact(inp, label + " frozen input")
            role = inp.get("input_role")
            if not text(role):
                fail(label + ": frozen input_role is missing")
                continue
            roles.add(role)
            if canonical_kind(role) == "raw_observations":
                roles.add("raw_observations")
            source_kind = inp.get("source_kind", role)
            if not text(source_kind):
                fail(label + ": source_kind is invalid")
                continue
            nature = canonical_kind(source_kind)
            if (role in PLOT_INPUT_ROLES or canonical_kind(role) == "raw_observations") and nature != canonical_kind(role):
                fail(label + ": input_role conflicts with its original source_kind")
            selector = source_selector(inp, label)
            if key:
                uses = input_uses.setdefault(key, set())
                for prior_nature, prior_selector in uses:
                    conflict = ({nature, prior_nature} & {"raw_observations"}
                                and {nature, prior_nature} & {"source_summary", "model_output"})
                    if conflict and (selector is None or prior_selector is None or selector == prior_selector):
                        fail(label + ": same frozen subsource was relabeled, or conflicting source identities lack internal selectors")
                uses.add((nature, selector))
            if scope == "plot_reproduction" and role in PLOT_INPUT_ROLES:
                if not text(inp.get("source_kind")):
                    fail(label + ": reported plotting input needs explicit source_kind")
                if not text(inp.get("source_locator")) or not text(inp.get("source_version", inp.get("version"))):
                    fail(label + ": reported plotting input needs source_locator and source_version")
                evidence(inp.get("provenance_evidence_paths"), label + " reported input provenance")
        strings(item.get("verified_operations"), label + " verified_operations", nonempty=True)
        unverified = strings(item.get("unverified_operations"), label + " unverified_operations")
        raw_seen, recomputed = item.get("raw_observations_accessed"), item.get("underlying_analysis_recomputed")
        if not isinstance(raw_seen, bool) or not isinstance(recomputed, bool):
            fail(label + ": data scope flags must be boolean")
        if scope == "analysis_reproduction":
            if raw_seen is not True or recomputed is not True or "raw_observations" not in roles:
                fail(label + ": analysis_reproduction needs original observations and recomputation")
        elif scope == "plot_reproduction":
            if not roles & PLOT_INPUT_ROLES or "raw_observations" in roles or recomputed is not False or not unverified:
                fail(label + ": plot_reproduction needs reported summary/model output and explicit unverified analysis")
        elif scope == "schematic":
            if "scientific_definition" not in roles or recomputed is not False:
                fail(label + ": schematic needs scientific definitions and must not claim statistical recomputation")
        evidence(item.get("evidence_paths"), label + " data validation")
        return scope

    validation_scopes, validation_panels = {}, {}
    for raw in seq(record.get("data_validation"), "data_validation", nonempty=True):
        item = obj(raw, "data validation")
        fid, scope = item.get("figure_id"), item.get("scope")
        if fid not in figures or item.get("version_id") != versions.get(fid):
            fail("data_validation: unknown figure or incorrect final version")
            continue
        if fid in validation_scopes:
            fail(fid + ": duplicate data_validation entry")
        validation_scopes[fid] = scope
        expected_panels = panel_inventory.get(fid, set())
        if scope == "mixed":
            leaf_fields = {"frozen_inputs", "verified_operations", "unverified_operations",
                           "raw_observations_accessed", "underlying_analysis_recomputed"}
            if leaf_fields & set(item):
                fail(fid + ": mixed container must keep verification claims inside each panel scope")
            if not expected_panels:
                fail(fid + ": mixed scope needs a complete independent panel inventory")
            seen_panels = {}
            for raw_panel in seq(item.get("panel_scopes"), fid + " panel_scopes", nonempty=True):
                panel = obj(raw_panel, fid + " panel scope")
                pid = panel.get("panel_id")
                if not text(pid):
                    fail(fid + ": panel scope needs panel_id")
                    continue
                if pid in seen_panels:
                    fail(fid + ": duplicate validation for panel " + pid)
                seen_panels[pid] = validate_data_leaf(panel, fid + "/" + pid)
            if set(seen_panels) != expected_panels:
                fail(fid + ": mixed panel coverage mismatch; missing=" +
                     ",".join(sorted(expected_panels - set(seen_panels))) + "; unexpected=" +
                     ",".join(sorted(set(seen_panels) - expected_panels)))
            validation_panels[fid] = seen_panels
        else:
            validate_data_leaf(item, fid)
            if item.get("panel_scopes"):
                fail(fid + ": panel_scopes requires a mixed container")
            if expected_panels:
                covered = strings(item.get("panel_ids"), fid + " uniform-scope panel_ids", nonempty=True)
                if len(covered) != len(set(covered)) or set(covered) != expected_panels:
                    fail(fid + ": uniform data scope does not cover all declared panels")
                validation_panels[fid] = {pid: scope for pid in covered}
            elif item.get("panel_ids"):
                fail(fid + ": panel_ids supplied without an independent panel inventory")
    for fid in figures - set(validation_scopes):
        fail(fid + ": no data_validation scope")

    rebuild = obj(record.get("rebuild"), "rebuild")
    freeze_times = {}
    for raw in seq(rebuild.get("figures"), "rebuild figures", nonempty=True):
        entry = obj(raw, "figure rebuild")
        fid = entry.get("figure_id")
        if fid not in figures or entry.get("version_id") != versions.get(fid):
            fail("rebuild: unknown figure or incorrect final version")
            continue
        if fid in freeze_times:
            fail(fid + ": duplicate rebuild entry")
        if entry.get("status") != "PASS" or entry.get("clean_directory") is not True:
            fail(fid + ": clean-directory rebuild must PASS")
        evidence(entry.get("evidence_paths"), fid + " rebuild")
        rebuilt_at = timestamp(entry.get("completed_at"), fid + " rebuild completed_at")
        frozen_at = timestamp(entry.get("frozen_at"), fid + " frozen_at")
        freeze_times[fid] = (rebuilt_at, frozen_at)
        if rebuilt_at and frozen_at and rebuilt_at > frozen_at:
            fail(fid + ": freeze must follow the completed clean rebuild")
        snapshot = set()
        for item in seq(entry.get("frozen_snapshot"), fid + " frozen_snapshot", nonempty=True):
            key = artifact(item, fid + " rebuild frozen snapshot")
            if key:
                snapshot.add(key)
        if snapshot != final_keys.get(fid, set()):
            fail(fid + ": rebuild frozen_snapshot must match its final_artifacts by path/hash")
    for fid in figures - set(freeze_times):
        fail(fid + ": no clean rebuild and freeze record")
    packaging = obj(record.get("packaging"), "packaging")
    if (packaging.get("content_policy") != "FROZEN_ARTIFACTS_ONLY"
            or packaging.get("regenerate_during_packaging") is not False):
        fail("Packaging must use frozen artifacts without regeneration")

    # Multiple roles in one round may jointly cover dimensions and scales.
    rounds = seq(record.get("review_rounds"), "review_rounds", nonempty=True)
    numbers, seen_ids, context_rounds, reviews, findings = [], set(), {}, [], {}
    finding_times = {}
    coverage = {fid: set() for fid in figures}
    for raw_round in rounds:
        item = obj(raw_round, "review round")
        number = item.get("round")
        if isinstance(number, bool) or not isinstance(number, int) or number < 1:
            fail("Review round must be a positive integer")
            continue
        numbers.append(number)
        for rel in strings(item.get("records"), "round records", nonempty=True):
            p = file_path(rel, "review record")
            if not p:
                continue
            try:
                review = obj(json.loads(p.read_text(encoding="utf-8")), rel)
            except (ValueError, OSError):
                fail("Invalid review JSON: " + rel)
                continue
            rid = review.get("review_id")
            if not text(rid) or rid in seen_ids:
                fail(rel + ": review_id must be non-empty and unique")
                continue
            seen_ids.add(rid)
            if review.get("schema_version") != 2 or review.get("round") != number:
                fail(rel + ": schema or round mismatch")
            if review.get("fresh_context") is not True or review.get("uninvolved_in_creation") is not True:
                fail(rel + ": reviewer independence not affirmed")
            for field in ("reviewer_id", "context_id", "role", "evidence_note"):
                if not text(review.get(field)):
                    fail(rel + ": " + field + " is missing")
            context = review.get("context_id")
            if text(context):
                context_rounds.setdefault(context, set()).add(number)
            started = timestamp(review.get("started_at"), rel + " started_at")
            completed = timestamp(review.get("completed_at"), rel + " completed_at")
            if started and completed and started >= completed:
                fail(rel + ": review must have a positive time interval")
            if review.get("result") not in ("PASS", "BLOCKED"):
                fail(rel + ": result must be PASS or BLOCKED")
            viewing = obj(review.get("actual_viewing"), rel + " actual_viewing")
            if viewing.get("images_seen") is not True:
                fail(rel + ": actual image viewing not affirmed")
            rf = strings(review.get("figure_ids"), rel + " figure_ids", nonempty=True)
            if not set(rf).issubset(figures) or len(rf) != len(set(rf)):
                fail(rel + ": unknown or duplicate figure coverage")
            views = {}
            for raw in seq(review.get("viewed_artifacts"), rel + " viewed_artifacts", nonempty=True):
                art = obj(raw, rel + " viewed artifact")
                key = artifact(art, rel + " viewed artifact")
                fid, version, kind = art.get("figure_id"), art.get("version_id"), art.get("kind")
                if fid not in rf or not text(version) or not text(kind):
                    fail(rel + ": viewed artifact lacks matching figure/version/kind")
                    continue
                if key:
                    views.setdefault((fid, version), set()).add((kind, key))
            entries, present, figure_intervals = [], set(), {}
            for raw in seq(review.get("figure_checks"), rel + " figure_checks", nonempty=True):
                fc = obj(raw, rel + " figure check")
                fid, version = fc.get("figure_id"), fc.get("version_id")
                if fid not in rf or not text(version):
                    fail(rel + ": figure_checks lacks matching figure/version")
                    continue
                if (fid, version) in present:
                    fail(rel + ": duplicate per-figure/version check")
                present.add((fid, version))
                entry_start, entry_end = started, completed
                has_start, has_end = "started_at" in fc, "completed_at" in fc
                if has_start != has_end:
                    fail(rel + ": per-figure timing requires both started_at and completed_at")
                if has_start:
                    entry_start = timestamp(fc.get("started_at"), rel + " " + fid + " started_at")
                if has_end:
                    entry_end = timestamp(fc.get("completed_at"), rel + " " + fid + " completed_at")
                if entry_start and entry_end and entry_start >= entry_end:
                    fail(rel + ": " + fid + " must have a positive review interval")
                if (entry_start and started and entry_start < started) or (entry_end and completed and entry_end > completed):
                    fail(rel + ": per-figure review interval lies outside its review record")
                figure_intervals[(fid, version)] = (entry_start, entry_end)
                observed = views.get((fid, version), set())
                if not {k for k, _ in observed} & VISUAL_KINDS:
                    fail(rel + ": " + fid + " has no inspected image of its reviewed version")
                checks = obj(fc.get("checks"), rel + " checks")
                if not checks:
                    fail(rel + ": " + fid + " has no assigned checks")
                passed, blocked = set(), set()
                for dim, check in checks.items():
                    check = obj(check, rel + " " + dim)
                    if dim not in DIMENSIONS or check.get("status") not in ("PASS", "BLOCKED"):
                        fail(rel + ": invalid dimension/status")
                    if check.get("status") == "PASS":
                        passed.add(dim)
                    elif check.get("status") == "BLOCKED":
                        blocked.add(dim)
                    if check.get("status") == "BLOCKED" and review.get("result") == "PASS":
                        fail(rel + ": PASS review contains a BLOCKED assigned check")
                    evidence(check.get("evidence_paths"), rel + " " + dim)
                scales = set(strings(fc.get("scales_checked"), rel + " scales_checked"))
                if not scales.issubset(ALL_SCALES):
                    fail(rel + ": unknown scale name")
                if "actual_size" in scales and not text(fc.get("actual_size_method")):
                    fail(rel + ": actual size viewing method is missing")
                if "reader_understanding" in passed:
                    for field in ("reader_restatement_without_caption", "reader_restatement_with_caption"):
                        if not text(fc.get(field)):
                            fail(rel + ": reader review lacks " + field)
                if not text(fc.get("evidence_note")):
                    fail(rel + ": per-figure evidence_note is missing")
                if observed and checks and fid in coverage:
                    coverage[fid].add(number)
                entries.append({"figure_id": fid, "version_id": version, "passed": passed,
                                "blocked": blocked,
                                "scales": scales, "views": observed,
                                "started": entry_start, "completed": entry_end})
            if {fid for fid, _ in present} != set(rf):
                fail(rel + ": figure_ids and figure_checks do not match")
            reviews.append({"id": rid, "round": number, "result": review.get("result"),
                            "started": started, "completed": completed, "entries": entries})
            local_finding_pairs = set()
            for raw in seq(review.get("findings"), rel + " findings"):
                finding = obj(raw, rel + " finding")
                local_id = finding.get("id")
                key = (rid, local_id) if text(local_id) else None
                if key is None or key in findings:
                    fail(rel + ": finding IDs must be non-empty and unique within review")
                    continue
                fid, version = finding.get("figure_id"), finding.get("version_id")
                if (fid, version) not in present or finding.get("severity") not in SEVERITIES:
                    fail(rel + ": finding has unknown figure/version/severity")
                else:
                    local_finding_pairs.add((fid, version))
                if not text(finding.get("defect_id")) or not text(finding.get("description")):
                    fail(rel + ": finding needs defect_id and description")
                evidence(finding.get("evidence_paths"), rel + " finding evidence")
                findings[key] = finding
                begin, end = figure_intervals.get((fid, version), (None, None))
                available_at = end
                if finding.get("observed_at") is not None:
                    available_at = timestamp(finding.get("observed_at"), rel + " finding observed_at")
                    if available_at and ((begin and available_at < begin) or (end and available_at > end)):
                        fail(rel + ": finding observed_at lies outside its figure review interval")
                finding_times[key] = available_at
            # Keep the failed observation connected to its issue history. A
            # finding for another figure, version, or reviewer cannot stand in
            # for a BLOCKED check, even if that other finding is fully closed.
            # The shared findings -> defects validation below checks closure.
            blocked_pairs = {(entry["figure_id"], entry["version_id"])
                             for entry in entries if entry["blocked"]}
            if review.get("result") == "BLOCKED" and not blocked_pairs:
                fail(rel + ": BLOCKED review has no BLOCKED assigned check")
            for fid, version in sorted(blocked_pairs - local_finding_pairs):
                fail(rel + ": BLOCKED " + fid + "/" + version +
                     " has no matching finding in this review")
    if len(numbers) != len(set(numbers)):
        fail("Round numbers must be unique at release level; put same-round roles in records")
    if numbers and sorted(numbers) != list(range(1, max(numbers) + 1)):
        fail("Release rounds must be consecutive starting at 1")
    for context, nums in context_rounds.items():
        if len(nums) > 1:
            fail("Review context reused across rounds: " + context)

    # Iteration is a time sequence for each figure, not a count of simultaneous
    # reviewers. Different roles may overlap within a round. Different figures
    # need not wait for each other; explicit per-figure intervals avoid turning
    # a long multi-figure report into an artificial global synchronization point.
    round_windows = {fid: {} for fid in figures}
    for review in reviews:
        for entry in review["entries"]:
            fid = entry["figure_id"]
            if fid in round_windows and entry["started"] and entry["completed"]:
                window = round_windows[fid].setdefault(review["round"], {"starts": [], "ends": []})
                window["starts"].append(entry["started"])
                window["ends"].append(entry["completed"])
    for fid, windows in round_windows.items():
        order = sorted(windows)
        for previous, following in zip(order, order[1:]):
            if min(windows[following]["starts"]) < max(windows[previous]["ends"]):
                fail(fid + ": review round " + str(following) +
                     " starts before round " + str(previous) + " has finished")

    # Each figure has its own last round; other figures may continue iterating.
    coverage_report, final_review_times = {}, {}
    for fid in sorted(figures):
        seen = coverage[fid]
        rebuilt_at, frozen_at = freeze_times.get(fid, (None, None))
        if len(seen) < 3:
            fail(fid + ": fewer than 3 independent review rounds")
        last = max(seen) if seen else None
        dims, scales, checked = set(), set(), set()
        for review in reviews:
            for entry in review["entries"]:
                if entry["figure_id"] != fid or review["round"] != last:
                    continue
                if entry["version_id"] != versions.get(fid):
                    fail(fid + ": last review round includes a stale version")
                    continue
                exact_views = entry["views"] & exact_final.get(fid, set())
                if not {kind for kind, _ in exact_views} & VISUAL_KINDS:
                    fail(fid + ": final assigned checks did not inspect an image at its final hash")
                # A shared report can be BLOCKED because another figure still
                # needs work. This figure's last-round assigned checks must all
                # pass, including when a second role also passed that dimension.
                if entry["blocked"]:
                    fail(fid + ": last review round has BLOCKED assigned checks")
                start = entry["started"]
                if start and frozen_at and start < frozen_at:
                    fail(fid + ": final review started before the rebuilt artifact was frozen")
                if start and rebuilt_at and start < rebuilt_at:
                    fail(fid + ": clean rebuild must finish before final image review")
                dims.update(entry["passed"])
                scales.update(entry["scales"])
                checked.update(exact_views)
                if entry["completed"]:
                    final_review_times.setdefault(fid, []).append(entry["completed"])
        missing = set(DIMENSIONS) - dims
        if missing:
            fail(fid + ": final-round dimensions missing " + ", ".join(sorted(missing)))
        required = scale_requirements.get(fid, CORE_SCALES)
        if required - scales:
            fail(fid + ": final-round scales missing " + ", ".join(sorted(required - scales)))
        missing_objects = exact_final.get(fid, set()) - checked
        if missing_objects:
            fail(fid + ": final artifacts not inspected at final hashes: " +
                 ", ".join(sorted(kind + ":" + key[0] for kind, key in missing_objects)))
        coverage_report[fid] = {"rounds": sorted(seen), "final_round": last,
            "final_version": versions.get(fid), "final_dimensions": sorted(dims),
            "final_scales": sorted(scales), "required_scales": sorted(required),
            "not_applicable_scales": scale_exceptions.get(fid, {}),
            "data_scope": validation_scopes.get(fid),
            "panel_scopes": validation_panels.get(fid, {}),
            "round_time_windows": [{"round": number,
                "started_at": min(window["starts"]).isoformat(),
                "completed_at": max(window["ends"]).isoformat()}
                for number, window in sorted(round_windows[fid].items())]}

    defects, defect_ids, source_map, closure_times = {}, set(), {}, {}
    for raw in seq(record.get("defects"), "defects"):
        defect = obj(raw, "defect")
        ident = defect.get("id")
        if not text(ident) or ident in defect_ids:
            fail("Defect IDs must be non-empty and unique")
            continue
        defect_ids.add(ident)
        defects[ident] = defect
        df = strings(defect.get("figure_ids"), ident + " figure_ids", nonempty=True)
        if not set(df).issubset(figures):
            fail(ident + ": unknown figure")
        severity, status = defect.get("severity"), defect.get("status")
        if severity not in SEVERITIES:
            fail(ident + ": invalid severity")
        if not (status == "CLOSED" or (severity == "P2" and status == "ACCEPTED_WITH_RATIONALE")):
            fail(ident + ": unresolved defect")
        if not text(defect.get("resolution")) or defect.get("independently_verified") is not True:
            fail(ident + ": closure needs a resolution and independent verification")
        evidence(defect.get("verification_paths"), ident + " verification")
        by_figure = defect.get("verified_at_by_figure")
        if by_figure is not None:
            by_figure = obj(by_figure, ident + " verified_at_by_figure")
            if defect.get("verified_at") is not None:
                fail(ident + ": use either verified_at or verified_at_by_figure, not both")
            if set(by_figure) != set(df):
                fail(ident + ": verified_at_by_figure must cover exactly the affected figures")
            closure_times[ident] = {fid: timestamp(by_figure.get(fid), ident + " " + fid + " verified_at") for fid in df}
        else:
            verified_at = timestamp(defect.get("verified_at"), ident + " verified_at")
            closure_times[ident] = dict.fromkeys(df, verified_at)
        verified = obj(defect.get("verified_versions"), ident + " verified_versions")
        if set(verified) != set(df) or any(verified.get(fid) != versions.get(fid) for fid in df):
            fail(ident + ": closure must name each affected final figure version")
        for fid in df:
            verified_at = closure_times[ident].get(fid)
            frozen_at = freeze_times.get(fid, (None, None))[1]
            if verified_at and frozen_at and verified_at < frozen_at:
                fail(ident + ": " + fid + " closure predates the final version freeze")
            times = final_review_times.get(fid, [])
            if verified_at and times and verified_at > max(times):
                fail(ident + ": defect closure occurred after the affected figure's final review")
        for raw_source in seq(defect.get("source_findings"), ident + " source_findings"):
            source = obj(raw_source, ident + " source finding")
            key = (source.get("review_id"), source.get("finding_id"))
            if not all(text(v) for v in key):
                fail(ident + ": invalid source finding identity")
                continue
            if key in source_map:
                fail(ident + ": source finding mapped more than once")
            source_map[key] = ident
            if key not in findings:
                fail(ident + ": source finding does not exist in supplied reviews")
    for key, finding in findings.items():
        did = finding.get("defect_id")
        defect = defects.get(did, {})
        if not defect or source_map.get(key) != did:
            fail("Untracked review finding: " + str(key))
            continue
        if finding.get("figure_id") not in defect.get("figure_ids", []):
            fail(did + ": defect omits an affected finding figure")
        available_at = finding_times.get(key)
        verified_at = closure_times.get(did, {}).get(finding.get("figure_id"))
        if available_at and verified_at and verified_at < available_at:
            fail(did + ": closure predates source finding availability: " + str(key))
        if (finding.get("severity") in SEVERITIES and defect.get("severity") in SEVERITIES
                and SEVERITIES[defect["severity"]] > SEVERITIES[finding["severity"]]):
            fail(did + ": severity was downgraded from its source finding")
    if not text(record.get("known_scope")):
        fail("known_scope is missing")
    return {"status": "TECHNICAL_RECORD_PASS" if not errors else "BLOCKED",
            "scope": "Record, path, version, coverage and hash consistency only; no scientific or aesthetic certification.",
            "figure_coverage": coverage_report, "findings_checked": len(findings),
            "defects_checked": len(defects), "errors": errors}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("record", type=Path)
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args()
    result = validate(json.loads(args.record.read_text(encoding="utf-8")), args.root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "TECHNICAL_RECORD_PASS" else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False))
        sys.exit(2)
