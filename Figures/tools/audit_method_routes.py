#!/usr/bin/env python3
"""Locate possible diagram-route collisions for actual visual inspection.

This diagnostic reads native scene.json and figure.pdf pairs. It neither edits
figures nor awards quality credit. Text bounds are font boxes, not glyph ink;
gaps between words, arrowheads, curves and unregistered raw paths still require
the full-resolution and actual-size visual review.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import fitz


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def intersects_segment(a, b, rect):
    lo, hi = 0.0, 1.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    for p, q in ((-dx, a[0] - rect[0]), (dx, rect[2] - a[0]),
                 (-dy, a[1] - rect[1]), (dy, rect[3] - a[1])):
        if abs(p) < 1e-8:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                lo = max(lo, t)
            else:
                hi = min(hi, t)
            if lo > hi:
                return False
    return True


def inspect_case(directory):
    scene_path, pdf_path = directory / 'scene.json', directory / 'figure.pdf'
    scene = json.loads(scene_path.read_text(encoding='utf-8'))
    result = {
        'case_id': scene.get('case_id', directory.name),
        'scene': {'path': str(scene_path), 'sha256': sha(scene_path)},
        'pdf': {'path': str(pdf_path), 'sha256': sha(pdf_path)},
        'potential_collisions': [], 'quality_approval': False,
    }
    with fitz.open(pdf_path) as document:
        if len(document) != 1:
            result['status'] = 'UNSUPPORTED_MULTIPAGE_DIAGRAM'
            return result
        page = document[0]
        canvas = scene.get('canvas_mm', [])
        actual_mm = [page.rect.width * 25.4 / 72, page.rect.height * 25.4 / 72]
        result['pdf_size_mm'] = actual_mm
        if len(canvas) != 2 or any(abs(a - b) > .2 for a, b in zip(canvas, actual_mm)):
            result['status'] = 'COORDINATE_CALIBRATION_REQUIRES_INSPECTION'
            return result
        words = page.get_text('words')
    nodes = scene.get('nodes', [])
    nodes = list(nodes.values()) if isinstance(nodes, dict) else nodes
    by_id = {node.get('id'): node for node in nodes}
    for edge_index, edge in enumerate(scene.get('edges', [])):
        endpoints = [edge.get('source'), edge.get('target')]
        points = edge.get('points_mm', [])
        common = {'edge_index': edge_index, 'edge': endpoints, 'points_mm': points}
        for word in words:
            rect = [word[0] + .5, word[1] + 1, word[2] - .5, word[3] - 1]
            if rect[0] >= rect[2] or rect[1] >= rect[3]:
                continue
            segments = [([v * 72 / 25.4 for v in a], [v * 72 / 25.4 for v in b])
                        for a, b in zip(points, points[1:])]
            if any(intersects_segment(a, b, rect) for a, b in segments):
                result['potential_collisions'].append({
                    **common, 'kind': 'edge_text', 'text': word[4],
                    'text_bounds_pt': list(word[:4]),
                })
        for node in nodes:
            if node.get('id') in endpoints or node.get('kind') in ('point', 'group', 'denoising_network'):
                continue
            if 'center_mm' not in node or 'size_mm' not in node:
                continue
            cx, cy = node['center_mm']
            width, height = node['size_mm']
            rect = [cx - width / 2 + .4, cy - height / 2 + .4,
                    cx + width / 2 - .4, cy + height / 2 - .4]
            if rect[0] >= rect[2] or rect[1] >= rect[3]:
                continue
            # A container enclosing an endpoint is not a foreign processing box.
            if any(rect[0] <= by_id[key]['center_mm'][0] <= rect[2]
                   and rect[1] <= by_id[key]['center_mm'][1] <= rect[3]
                   for key in endpoints if key in by_id):
                continue
            if any(intersects_segment(a, b, rect) for a, b in zip(points, points[1:])):
                result['potential_collisions'].append({
                    **common, 'kind': 'edge_foreign_node',
                    'node_id': node.get('id'), 'node_bounds_mm': rect,
                })
    result['status'] = 'DIAGNOSTIC_COMPLETE_REQUIRES_VISUAL_REVIEW'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--methods', required=True, type=Path,
                        help='Native build workspace/examples/real_paper_reproductions/methods')
    parser.add_argument('--output', type=Path, help='New JSON report; existing reports are never overwritten')
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('Use a new output path; existing evidence is not overwritten')
    cases, errors, missing = [], [], []
    directories = sorted(path for path in args.methods.glob('M[0-9][0-9]*') if path.is_dir())
    if not directories:
        parser.error('No method case directories found')
    for directory in directories:
        if not (directory / 'scene.json').is_file() or not (directory / 'figure.pdf').is_file():
            missing.append(directory.name)
            continue
        try:
            cases.append(inspect_case(directory))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({'case': directory.name, 'error': str(exc)})
    report = {
        'schema_version': '1.5-method-route-diagnostic-1',
        'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'status': 'DIAGNOSTIC_COMPLETE' if not errors else 'READ_ERRORS',
        'tool_sha256': sha(__file__), 'checked_case_count': len(cases),
        'potential_collision_count': sum(len(case['potential_collisions']) for case in cases),
        'missing_native_scene_or_pdf': missing, 'errors': errors, 'cases': cases,
        'quality_approval': False,
        'interpretation': 'Candidates for visual inspection only. Zero candidates never substitutes for visual approval.',
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding='utf-8')
        print(json.dumps({key: report[key] for key in
                          ('status', 'checked_case_count', 'potential_collision_count', 'quality_approval')}))
    else:
        print(rendered, end='')
    return 2 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
