"""Collect compact PDFs, previews, logs and automatic provenance from real builds.

Pass build directories in chronological order; a later successful build replaces
the collected version of the same figure id. Source editing files remain in the
project instead of being copied into every figure's release directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build', action='append', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    out = args.output.resolve()
    if out.exists():
        p.error('Use a new release directory')
    chosen = {}
    builds = []
    for path in args.build:
        path = path.resolve(strict=True)
        report_path = path / 'BUILD_REPORT.json'
        report = json.loads(report_path.read_text(encoding='utf-8'))
        if report['status'] != 'PASS_BUILD_AND_GEOMETRY':
            raise ValueError('Collect successful completed builds only: ' + str(path))
        builds.append({k: v for k, v in report.items() if k != 'entries'})
        builds[-1]['build_report_sha256'] = sha(report_path)
        for entry in report['entries']:
            chosen[entry['id']] = (path / entry['id'], entry)
    out.mkdir(parents=True)
    manifest = {'builds': builds, 'figures': [],
                'visual_review': 'See the separately authored independent visual review records.'}
    index = ['# Compiled figure and manuscript pages', '',
             'These are actual TeX outputs at the declared native figure size. The source figures, captions and body text remain in the project.', '',
             '| Case | Native width | Manuscript pages | PDF and preview |',
             '|---|---:|---:|---|']
    for figure_id, (source, entry) in chosen.items():
        target = out / figure_id
        target.mkdir()
        products = []
        for kind in ('figure', 'paper'):
            job = source / kind
            mappings = [('main.pdf', kind + '.pdf'), ('main.log', kind + '.log')]
            for img in sorted(job.glob('page_*.png')):
                mappings.append((img.name, kind + '_' + img.name))
            for old, new in mappings:
                shutil.copy2(job / old, target / new)
                products.append({'path': (Path(figure_id) / new).as_posix(),
                                 'sha256': sha(target / new), 'bytes': (target / new).stat().st_size})
        record = {**entry, 'products': products}
        (target / 'record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        width = entry['figure']['dimensions_tex_pt']['figure_width_pt'] * 25.4 / 72.27
        manifest['figures'].append(record)
        index.append(f"| {figure_id} | {width:.2f} mm | {entry['paper']['pdf']['page_count']} | "
                     f"[figure]({figure_id}/figure.pdf) · [paper]({figure_id}/paper.pdf) · "
                     f"[page 1]({figure_id}/paper_page_1_144dpi.png) |")
    (out / 'MANIFEST.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (out / 'INDEX.md').write_text('\n'.join(index) + '\n', encoding='utf-8')
    print(json.dumps({'status': 'COLLECTED', 'figures': len(chosen), 'output': str(out)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
