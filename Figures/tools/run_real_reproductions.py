"""Rebuild selected real-paper figures from inputs in a new directory.

The report records execution and output identities. Scientific and visual
approval comes from the independent review records, never from this runner.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from workflow_freeze import verify as verify_workflow_freeze
from case_selection import load as load_final_selection,RELATIVE_PATH as SELECTION_PATH

PACKAGE = Path(__file__).resolve().parents[1]
SUITE = PACKAGE / 'examples/real_paper_reproductions'
PROFILES = ('paper-serif', 'coordinated-sans', 'computer-modern', 'latin-modern', 'manuscript')
METHOD_INPUTS = (
    'title.tex', 'caption.tex', 'body.tex', 'sources.json', 'scientific_brief.md',
    'tensor_layout.json', 'build.py', 'scene.py', 'extraction.json', 'asset_trace.json',
    'source_typography_measurement.json', 'original_reference.png',
    'original_reference.pdf', 'original_reference_recipe.md',
)
METHOD_TOOLS = (
    'method_renderer.py', 'root_method_cases.py', 'root_extra_methods.py',
    'method_scenes_b.py', 'method_candidate_review.py',
)


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def discover() -> dict[str, tuple[str, Path]]:
    result = {}
    for family, prefix in (('methods', 'M'), ('quantitative', 'Q'), ('qualitative', 'V')):
        for root in (SUITE / family, SUITE / family / 'cases'):
            if not root.exists():
                continue
            for path in sorted(root.iterdir()):
                match = re.match(r'^(' + prefix + r'\d{2})(?:_|$)', path.name)
                if path.is_dir() and match:
                    case_id = match.group(1)
                    if case_id in result:
                        raise ValueError('Duplicate input case: ' + case_id)
                    result[case_id] = (family, path)
    return result


def copy_file(source: Path, target: Path) -> None:
    if source.is_symlink():
        raise ValueError('Source inputs must be ordinary files: ' + str(source))
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def stage_methods(workspace: Path, cases: list[Path]) -> Path:
    examples = workspace / 'examples'
    for name in ('paper_fonts.tex', 'figure_typography.tex', 'pdf_text_placement.py'):
        copy_file(PACKAGE / 'examples' / name, examples / name)
    rel = Path('fig1_paper_suite/tools/tex_engine.py')
    copy_file(PACKAGE / 'examples' / rel, examples / rel)
    target = examples / 'real_paper_reproductions'
    copy_file(SUITE / 'STYLE_CLASSIFICATION.json', target / 'STYLE_CLASSIFICATION.json')
    for name in METHOD_TOOLS:
        copy_file(SUITE / 'tools' / name, target / 'tools' / name)
    # Additional case-local builders may import a dedicated scene module.
    # Explicit scene modules are source inputs, not generated TeX or previews.
    for source in (SUITE / 'tools').glob('method_scene_*.py'):
        copy_file(source, target / 'tools' / source.name)
    for case in cases:
        dest = target / 'methods' / case.name
        dest.mkdir(parents=True)
        for name in METHOD_INPUTS:
            if (case / name).is_file():
                copy_file(case / name, dest / name)
        if (case / 'assets').exists():
            for source in sorted((case / 'assets').rglob('*')):
                if source.is_file() and '__pycache__' not in source.parts:
                    copy_file(source, dest / 'assets' / source.relative_to(case / 'assets'))
    return target


def snapshot(root: Path) -> dict[str, str]:
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}


def execute(argv: list[str], cwd: Path, log: Path, environment: dict[str, str]) -> dict:
    started = utcnow()
    with log.open('w', encoding='utf-8', newline='\n') as stream:
        completed = subprocess.run(argv, cwd=cwd, env=environment,
                                   stdout=stream, stderr=subprocess.STDOUT,
                                   timeout=14400)
    return {'argv': argv, 'started_at_utc': started, 'completed_at_utc': utcnow(),
            'returncode': completed.returncode, 'log': log.name, 'log_sha256': sha(log)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='A new directory; previous evidence is never overwritten.')
    parser.add_argument('--cases', nargs='+', help='Explicit whole-figure IDs, for example M03 Q01 V01.')
    parser.add_argument('--families', nargs='+', choices=('methods', 'quantitative', 'qualitative'))
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--jobs', type=int, default=2)
    parser.add_argument('--engine', default=os.environ.get('PAPER_TEX_ENGINE', 'pdflatex'))
    parser.add_argument('--tex-env', type=Path)
    parser.add_argument('--font-profile', choices=PROFILES, default='paper-serif')
    parser.add_argument('--paper-fonts', type=Path)
    parser.add_argument('--workflow-freeze', type=Path,
                        help='Exact frozen workflow record; required for final benchmark credit.')
    parser.add_argument('--final-selection', action='store_true',
                        help='Build precisely the explicitly selected final cases, retaining excluded candidates only as history.')
    args = parser.parse_args()
    available = discover()
    if args.jobs < 1:
        parser.error('--jobs must be positive')
    selection = load_final_selection(PACKAGE,available) if args.final_selection or args.workflow_freeze else None
    selected = set(args.cases or (selection['selected_case_ids'] if selection else available))
    if selected - set(available):
        parser.error('Unknown cases: ' + ', '.join(sorted(selected - set(available))))
    if args.families:
        selected = {case for case in selected if available[case][0] in args.families}
    if not selected:
        parser.error('No cases selected')
    if selection and selected!=set(selection['selected_case_ids']):
        parser.error('Final validation must build exactly the complete final selection; use an unfrozen explicit --cases build for development.')
    if args.list:
        for case in sorted(selected):
            print(case, available[case][0], available[case][1].name)
        return 0
    if args.output is None:
        parser.error('--output is required for a rebuild')
    if args.font_profile == 'manuscript' and args.paper_fonts is None:
        parser.error('--font-profile manuscript requires --paper-fonts')
    output = args.output.expanduser().resolve()
    if output.exists():
        parser.error('Output already exists; choose a new directory')
    if PACKAGE.is_relative_to(output) or output.is_relative_to(PACKAGE):
        parser.error('Output must be outside the source package and must not contain it')
    if args.tex_env and not args.tex_env.is_file():
        parser.error('--tex-env file is absent')
    if args.paper_fonts and not args.paper_fonts.is_file():
        parser.error('--paper-fonts file is absent')
    freeze_record = None
    freeze_before = None
    if args.workflow_freeze:
        if not args.workflow_freeze.is_file():
            parser.error('--workflow-freeze file is absent')
        freeze_record = json.loads(args.workflow_freeze.read_text(encoding='utf-8'))
        freeze_before = verify_workflow_freeze(PACKAGE, freeze_record)
        if freeze_before['status'] != 'INPUT_LOCK_PASS':
            parser.error('Frozen workflow changed: ' + '; '.join(freeze_before['errors'][:12]))
        if selected!=set(freeze_record.get('case_ids',[])):
            parser.error('Selected cases differ from the exact frozen final-case selection')
        frozen_at = datetime.fromisoformat(freeze_record['frozen_at_utc'].replace('Z', '+00:00'))
        if frozen_at > datetime.now(timezone.utc):
            parser.error('Workflow freeze is dated after this build')
    started = utcnow()
    output.mkdir(parents=True)
    workspace = output / 'workspace'
    workspace.mkdir()
    logs = output / 'logs'
    logs.mkdir()
    unrelated = output / 'unrelated working directory 中文'
    unrelated.mkdir()
    environment = os.environ.copy()
    environment.update(PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1')
    if freeze_record:
        copy_file(args.workflow_freeze.resolve(), output / 'WORKFLOW_FREEZE.json')
        environment.update(SOURCE_DATE_EPOCH=str(freeze_record['source_date_epoch']),
                           FORCE_SOURCE_DATE='1')
    common = ['--engine', args.engine, '--font-profile', args.font_profile]
    if args.tex_env:
        common += ['--tex-env', str(args.tex_env.resolve())]
    if args.paper_fonts:
        copied = output / 'inputs/manuscript_fonts.tex'
        copy_file(args.paper_fonts.resolve(), copied)
        common += ['--paper-fonts', str(copied)]
    commands, records = [], []
    method_ids = sorted(case for case in selected if available[case][0] == 'methods')
    method_suite = None
    if method_ids:
        method_suite = stage_methods(workspace, [available[case][1] for case in method_ids])
    initial = snapshot(workspace)
    write_json(output / 'STAGED_INPUTS.json', {'created_at_utc': utcnow(), 'sha256': initial,
               'contains_generated_figures': False})

    def build_method(case: str) -> tuple[dict, dict]:
        directory = method_suite / 'methods' / available[case][1].name
        if (directory / 'build.py').exists():
            argv = [sys.executable, '-X', 'utf8', str(directory / 'build.py'), *common]
        else:
            argv = [sys.executable, '-X', 'utf8', str(method_suite / 'tools/root_method_cases.py'),
                    '--case', case, *common]
        command = execute(argv, unrelated, logs / (case + '.txt'), environment)
        record = {'case_id': case, 'family': 'methods', 'returncode': command['returncode'],
                  'directory': directory.relative_to(output).as_posix()}
        return command, record

    def build_family(family: str) -> tuple[list, list]:
        # Each family has its own output tree, log and input inventory.
        # Return both lists to the coordinator; workers never mutate the report.
        commands, records = [], []
        ids = sorted(case for case in selected if available[case][0] == family)
        if not ids:
            return commands, records
        entry = SUITE / family / 'rebuild.py'
        if not entry.is_file():
            records.extend({'case_id': case, 'family': family, 'returncode': 1,
                            'error': 'No clean rebuild entry point'} for case in ids)
            return commands, records
        target = workspace / 'examples/real_paper_reproductions' / family
        target.parent.mkdir(parents=True, exist_ok=True)
        argv = [sys.executable, '-X', 'utf8', str(entry), '--output', str(target),
                '--cases', *ids, *common]
        try:
            command = execute(argv, unrelated, logs / (family + '.txt'), environment)
            command['entry_point_sha256'] = sha(entry)
            commands.append(command)
            for case in ids:
                directory = target / case
                if not directory.is_dir():
                    matches = list(target.glob('cases/' + case + '*')) + list(target.glob(case + '_*'))
                    if len(matches) == 1:
                        directory = matches[0]
                records.append({'case_id': case, 'family': family, 'returncode': command['returncode'],
                                'directory': directory.relative_to(output).as_posix()})
        except Exception as exc:
            records.extend({'case_id': case, 'family': family, 'returncode': 1,
                            'error': str(exc)} for case in ids)
        print(family, len(ids), 'cases processed', flush=True)
        return commands, records

    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        families = ('quantitative', 'qualitative')
        # Submit long jobs first without exceeding the requested concurrency.
        parallel = args.jobs > 1
        running = [executor.submit(build_family, f) for f in families] if parallel else []
        pending = {executor.submit(build_method, case): case for case in method_ids}
        for future in as_completed(pending):
            case = pending[future]
            try:
                command, record = future.result()
                commands.append(command)
            except Exception as exc:
                record = {'case_id': case, 'family': 'methods', 'returncode': 1, 'error': str(exc)}
            records.append(record)
            print(case, 'BUILT' if record['returncode'] == 0 else 'FAILED', flush=True)
        for pos, family in enumerate(families):
            calls, cases = running[pos].result() if parallel else build_family(family)
            commands.extend(calls)
            records.extend(cases)

    for record in records:
        record['release_count_eligible'] = False
        record['artifacts'] = {}
        if 'directory' in record:
            directory = output / record['directory']
            for name in ('figure.pdf', 'figure.png', 'paper.pdf', 'build_report.json'):
                path = directory / name
                if path.is_file() and path.stat().st_size:
                    record['artifacts'][name] = {'path': path.relative_to(output).as_posix(), 'sha256': sha(path)}
                else:
                    record['returncode'] = 1
                    record.setdefault('missing_outputs', []).append(name)
        record['status'] = 'BUILT_NOT_QUALITY_APPROVED' if record['returncode'] == 0 else 'BUILD_FAILED'
    changed = [name for name, digest in initial.items()
               if not (workspace / name).is_file() or sha(workspace / name) != digest]
    family_input_verification = {}
    for family in ('quantitative', 'qualitative'):
        family_root = workspace / 'examples/real_paper_reproductions' / family
        manifest = family_root / 'rebuild_report.json'
        if not any(available[case][0] == family for case in selected):
            continue
        if not manifest.is_file():
            changed.append(family + ': missing staged-input manifest')
            continue
        family_report = json.loads(manifest.read_text(encoding='utf-8'))
        mutations = []
        for relative, digest in family_report.get('inputs_sha256', {}).items():
            staged = family_root / relative
            if not staged.is_file() or sha(staged) != digest:
                mutations.append(relative)
        if not family_report.get('inputs_sha256'):
            mutations.append('missing input hash inventory')
        changed.extend(family + '/' + name for name in mutations)
        family_input_verification[family] = {
            'input_count': len(family_report.get('inputs_sha256', {})),
            'mutations': mutations,
            'manifest_sha256': sha(manifest),
        }
    # Case build.py files and scientific inputs are immutable during construction.
    freeze_after = verify_workflow_freeze(PACKAGE, freeze_record) if freeze_record else None
    success = (len(records) == len(selected) and not changed
               and all(r['returncode'] == 0 for r in records)
               and (freeze_after is None or freeze_after['status'] == 'INPUT_LOCK_PASS'))
    packages = {}
    for name in ('numpy', 'matplotlib', 'Pillow', 'PyMuPDF'):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    report = {'schema_version': 1, 'status': 'BUILT_NOT_QUALITY_APPROVED' if success else 'BUILD_FAILED',
              'started_at_utc': started, 'completed_at_utc': utcnow(),
              'runner_sha256': sha(Path(__file__)), 'native_platform_executed': sys.platform,
              'platform': platform.platform(), 'machine': platform.machine(), 'python': sys.version,
              'packages': packages, 'font_profile': args.font_profile,
              'tex_env_sha256': sha(args.tex_env) if args.tex_env else None,
              'engine': args.engine, 'source_date_epoch': environment.get('SOURCE_DATE_EPOCH'),
              'selected_case_ids': sorted(selected), 'commands': commands,
              'final_case_selection': ({'path':SELECTION_PATH,'sha256':sha(PACKAGE/SELECTION_PATH),
                                        'excluded_case_ids':[x['case_id'] for x in selection['excluded_candidates']]}
                                       if selection else None),
              'staged_input_mutations': changed, 'records': sorted(records, key=lambda r: r['case_id']),
              'family_input_verification': family_input_verification,
              'independent_quality_approval': False, 'release_count': 0}
    report['workflow_freeze'] = ({
        'epoch_id': freeze_record['epoch_id'],
        'record_sha256': sha(output / 'WORKFLOW_FREEZE.json'),
        'frozen_at_utc': freeze_record['frozen_at_utc'],
        'verified_before_build': freeze_before['status'],
        'verified_after_build': freeze_after['status'],
        'input_mutations': freeze_after['errors'],
    } if freeze_record else None)
    write_json(output / 'RUN_REPORT.json', report)
    print(report['status'], len(records), flush=True)
    return 0 if success else 1


if __name__ == '__main__':
    raise SystemExit(main())
