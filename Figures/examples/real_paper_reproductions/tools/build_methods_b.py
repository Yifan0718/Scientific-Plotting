"""Rebuild M13--M24 candidates with portable Python subprocess calls.

This entry point produces build and comparison evidence. It never awards a
visual signoff or promotes debug outputs into the final-release figure count.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SUITE = TOOLS.parent
PROFILES = ['paper-serif', 'coordinated-sans', 'computer-modern', 'latin-modern', 'manuscript']


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cases', nargs='*', choices=[f'M{i}' for i in range(13, 25)])
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--engine', default='pdflatex')
    parser.add_argument('--tex-env', type=Path)
    parser.add_argument('--font-profile', choices=PROFILES, default='paper-serif')
    parser.add_argument('--paper-fonts', type=Path)
    parser.add_argument('--list', action='store_true', help='List selected cases without building.')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('--jobs must be at least 1')
    selected = set(args.cases or [f'M{i}' for i in range(13, 25)])
    cases = sorted(p for p in (SUITE / 'methods').glob('M*')
                   if p.is_dir() and p.name[:3] in selected)
    if {p.name[:3] for p in cases} != selected:
        parser.error('A requested case directory is absent.')
    if args.list:
        for case in cases:
            print(case.name)
        return 0

    # Imported only for an actual build, so --help and --list remain lightweight.
    from method_candidate_review import prepare

    def run(case: Path) -> dict:
        argv = [sys.executable, str(case / 'build.py'), '--engine', args.engine,
                '--font-profile', args.font_profile]
        if args.tex_env:
            argv += ['--tex-env', str(args.tex_env.resolve())]
        if args.paper_fonts:
            argv += ['--paper-fonts', str(args.paper_fonts.resolve())]
        result = subprocess.run(argv, cwd=case, capture_output=True, text=True,
                                encoding='utf-8', errors='replace', timeout=900)
        (case / 'public_build.log').write_text(result.stdout + '\n' + result.stderr,
                                              encoding='utf-8')
        record = {'case_id': case.name[:3], 'directory': str(case.relative_to(SUITE)),
                  'returncode': result.returncode, 'release_count_eligible': False}
        if result.returncode == 0:
            report = json.loads((case / 'build_report.json').read_text(encoding='utf-8'))
            prepare(case)
            record.update(status=report['status'], figure_pdf_sha256=sha(case / 'figure.pdf'),
                          paper_pdf_sha256=sha(case / 'paper.pdf'),
                          native_placement=report['native_placement']['status'])
        else:
            record['status'] = 'BUILD_FAILED'
            record['log'] = str((case / 'public_build.log').relative_to(SUITE))
        return record

    records = []
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run, case): case for case in cases}
        for future in as_completed(futures):
            case = futures[future]
            try:
                record = future.result()
            except Exception as exc:
                record = {'case_id': case.name[:3], 'directory': str(case.relative_to(SUITE)),
                          'status': 'BUILD_FAILED', 'returncode': 1,
                          'error': str(exc), 'release_count_eligible': False}
            records.append(record)
            print(record['case_id'], record['status'], flush=True)
    manifest = {'stage': 'candidate', 'release_count_eligible': False,
                'source_builder_sha256': sha(TOOLS / 'method_scenes_b.py'),
                'renderer_sha256': sha(TOOLS / 'method_renderer.py'),
                'font_profile': args.font_profile,
                'records': sorted(records, key=lambda item: item['case_id'])}
    (SUITE / 'methods_b_last_build.json').write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return 0 if all(item['returncode'] == 0 for item in records) else 1


if __name__ == '__main__':
    raise SystemExit(main())
