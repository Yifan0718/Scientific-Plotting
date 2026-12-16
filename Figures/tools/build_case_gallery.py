#!/usr/bin/env python3
"""Build an offline, searchable gallery from exact native build outputs.

An acceptance report is optional for a development preview. A release gallery
requires a successful frozen-benchmark report and verifies all selected output
hashes against the actual clean-build record. This renderer grants no approval.
"""
from __future__ import annotations
import argparse
import base64
import datetime
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--artifact-prefix', default='.')
    parser.add_argument('--acceptance', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    workspace = args.workspace.resolve()
    suite = root / 'examples/real_paper_reproductions'
    registry = json.loads((suite / 'CASE_REGISTRY.json').read_text())
    rows = registry['cases'] if isinstance(registry, dict) else registry
    selection = json.loads((suite / 'FINAL_SELECTION.json').read_text())
    selected = selection.get('selected_case_ids') or selection.get('case_ids')
    if selected is None:
        raise ValueError('FINAL_SELECTION must declare the exact selected_case_ids')
    rows = [r for r in rows if r['case_id'] in selected]
    if len(rows) != len(set(selected)):
        raise ValueError('Final selection and case registry differ')
    run_path = workspace.parent / 'RUN_REPORT.json'
    run = json.loads(run_path.read_text())
    built = {r['case_id']: r for r in run['records']}
    if not set(selected).issubset(built):
        raise ValueError('Native build omits selected cases')
    acceptance = json.loads(args.acceptance.read_text()) if args.acceptance else None
    if acceptance is not None:
        if acceptance.get('status') != 'FROZEN_BENCHMARK_RECORD_PASS' or acceptance.get('errors'):
            raise ValueError('Release gallery needs a successful frozen-benchmark report')
        if set(acceptance.get('structurally_eligible_cases', [])) != set(selected):
            raise ValueError('Accepted cases must match the exact final selection')
        if acceptance.get('eligible_count') != len(selected):
            raise ValueError('Acceptance count differs from selected cases')
        if acceptance.get('epoch_id') != (run.get('workflow_freeze') or {}).get('epoch_id'):
            raise ValueError('Accepted epoch differs from the displayed native outputs')
    esc = html.escape
    family_name = {'methods': '方法与首图', 'quantitative': '定量图', 'qualitative': '定性与图像结果'}
    cards, records = [], []
    help_text = subprocess.run(['pandoc', '--help'], capture_output=True, text=True, check=True).stdout
    math_option = '--math-method=mathml' if '--math-method' in help_text else '--mathml'
    for row in sorted(rows, key=lambda x: x['case_id']):
        cid = row['case_id']
        record = built[cid]
        if record['returncode'] != 0:
            raise ValueError(f'{cid}: native build failed')
        for name in ('figure.pdf', 'figure.png', 'paper.pdf'):
            artifact = record['artifacts'][name]
            path = workspace.parent / artifact['path']
            if sha(path) != artifact['sha256']:
                raise ValueError(f'{cid}: {name} changed after native build')
        folder = workspace.parent / record['directory']
        figure = folder / 'figure.png'
        caption_path = folder / 'caption.tex'
        caption_tex = caption_path.read_text(encoding='utf-8')
        # Attribution is supplied by the adjacent exact source link, while the
        # manuscript's original citation and TeX remain in the linked files.
        caption_tex = re.sub(r'~?\\cite(?:p|t)?(?:\[[^\]]*\])?\{[^}]*\}', '', caption_tex)
        # Supply TeX's standard math aliases to Pandoc's math converter. The
        # native caption bytes stay untouched; the LaTeX reader also preserves
        # literal occurrences inside verbatim rather than replacing their text.
        caption_tex = r'\newcommand{\sb}{_}\newcommand{\sp}{^}' + '\n' + caption_tex
        caption = subprocess.run(['pandoc', '--from=latex', '--to=html5', math_option, '--wrap=none'],
                                 input=caption_tex, capture_output=True, text=True, check=True)
        if caption.stderr.strip():
            raise ValueError(f'{cid}: resolve caption conversion warning: {caption.stderr}')
        rel = folder.relative_to(workspace).as_posix()
        prefix = args.artifact_prefix.rstrip('/') + '/' + rel
        family = row['family']
        source_url = row.get('source_url', '')
        paper = row.get('paper_title', '')
        pid = row.get('paper_id', '')
        source_figure = row.get('source_figure_label', '')
        source_link = f'<a href="{esc(source_url, quote=True)}" target="_blank" rel="noreferrer">原论文 · 图 {esc(str(source_figure))}</a>' if source_url else ''
        reading_path = row.get('full_reading_record_path', '')
        reading_md = reading_path.replace('.json', '.md')
        if reading_md and not (root / reading_md).is_file():
            reading_md = reading_path
        reading_link = f'<a href="{esc(reading_md, quote=True)}">{esc(pid)} 全文阅读记录</a>' if reading_md else ''
        data = base64.b64encode(figure.read_bytes()).decode('ascii')
        cards.append(
            f'<article id="{cid}" data-case data-family="{esc(family)}"><header><div class="case-code">{cid} · {family_name[family]}</div>'
            f'<h2>{esc(paper)}</h2><p class="source">原图 {esc(str(source_figure))} · {esc(pid)} · {esc(row.get("author_style_classification", ""))}</p></header>'
            f'<figure><a href="{esc(prefix + "/figure.pdf", quote=True)}" aria-label="打开 {cid} 矢量图 PDF">'
            f'<img loading="lazy" src="data:image/png;base64,{data}" alt="{esc(cid + " — " + paper, quote=True)}"></a>'
            f'<figcaption>{caption.stdout}</figcaption></figure><div class="links">'
            f'<a href="{esc(prefix + "/figure.pdf", quote=True)}">矢量图 PDF</a>'
            f'<a href="{esc(prefix + "/paper.pdf", quote=True)}">图注与正文置入页</a>'
            f'<a href="{esc(prefix + "/figure.png", quote=True)}">完整 PNG</a>'
            f'<a href="{esc(prefix + "/caption.tex", quote=True)}">图注 TeX</a>'
            f'{source_link}{reading_link}</div><details><summary>来源与输出身份</summary>'
            f'<p class="hash">原论文 PDF SHA-256<br>{esc(str(row.get("paper_source_pdf_sha256", "")))}</p>'
            f'<p class="hash">本图 PDF SHA-256<br>{record["artifacts"]["figure.pdf"]["sha256"]}</p>'
            f'<p>完整原图是计数单位；面板、字体与尺寸变化不另计案例。</p></details></article>'
        )
        records.append({'case_id': cid, 'figure_png_sha256': sha(figure),
                        'figure_pdf_sha256': record['artifacts']['figure.pdf']['sha256'],
                        'caption_sha256': sha(caption_path)})
    counts = {family: sum(r['family'] == family for r in rows) for family in family_name}
    stage = f'{len(rows)} 幅完整原图复现' if acceptance else f'{len(rows)} 个整图案例 · 开发预览'
    status = ('本页展示统一冻结版本后的真实构建产物，全部案例已通过三轮独立实图验收。'
              if acceptance else '本页为开发预览；构建记录仅证明实际输出，最终质量和计数以三轮独立验收及放行记录为准。')
    css = '''
:root{--ink:#142d39;--muted:#526773;--accent:#125d79;--line:#dbe4e8;--soft:#f4f7f8}*{box-sizing:border-box}body{margin:0;color:var(--ink);background:#fff;font:16px/1.75 system-ui,-apple-system,"Noto Sans CJK SC","Microsoft YaHei",sans-serif}main{max-width:1250px;margin:auto;padding:42px 36px 70px}a{color:var(--accent);overflow-wrap:anywhere;text-underline-offset:3px}h1{font-size:36px;line-height:1.4;margin:10px 0 18px}h2{font-size:21px;line-height:1.5;margin:6px 0}.eyebrow{font-size:12px;letter-spacing:.08em;color:var(--muted)}.hero{border-bottom:2px solid var(--ink);padding-bottom:24px}.hero p{max-width:900px}.counts{display:flex;flex-wrap:wrap;gap:28px;margin:20px 0}.counts span{font-size:14px}.counts b{font-size:24px;margin-right:5px}.toolbar{display:flex;gap:12px;flex-wrap:wrap;padding:18px 0;background:#fff;position:sticky;top:0;z-index:2;border-bottom:1px solid var(--line)}input,select{font:inherit;padding:10px 12px;border:1px solid #8ba3af;border-radius:4px}input{flex:1;min-width:210px}a:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #bb7d14;outline-offset:3px}#count{font-size:13px;color:var(--muted);align-self:center}article{padding:30px 0 38px;border-bottom:1px solid var(--line);scroll-margin-top:100px}.case-code{font-size:13px;font-weight:650;color:var(--accent)}.source{font-size:12px;color:var(--muted);overflow-wrap:anywhere}figure{margin:18px 0}figure img{display:block;width:auto;max-width:100%;max-height:800px;margin:auto}figcaption{font:16px/1.75 Georgia,"Times New Roman",serif;margin-top:20px;padding:12px 18px;background:var(--soft);border-left:3px solid #8eaab6}figcaption p{margin:0}.links{display:flex;gap:16px;flex-wrap:wrap;font-size:13px}details{font-size:12px;color:var(--muted);margin-top:14px}summary{cursor:pointer}.hash{font:11px/1.6 ui-monospace,monospace;overflow-wrap:anywhere}math{font-size:1em}annotation{display:none}[hidden]{display:none!important}footer{font-size:13px;color:var(--muted);margin-top:24px}@media(max-width:680px){main{padding:24px 16px}h1{font-size:28px}h2{font-size:18px}.toolbar{position:static}figure img{max-height:none}figcaption{padding:10px;font-size:14px}.counts{gap:16px}}@media print{.toolbar,details,.links{display:none}main{padding:0}article{break-before:page}figure img{max-height:190mm}body{font-size:10pt}h2{font-size:14pt}figcaption{font-size:10pt;background:none}}
'''
    script = '''
const input=document.getElementById('search'),family=document.getElementById('family'),cards=[...document.querySelectorAll('[data-case]')],count=document.getElementById('count');const index=new Map(cards.map(c=>[c.id,c.textContent.toLocaleLowerCase()]));function filter(){const terms=input.value.trim().toLocaleLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const c of cards){const visible=(!family.value||c.dataset.family===family.value)&&terms.every(t=>index.get(c.id).includes(t));c.hidden=!visible;if(visible)n++;}count.textContent=n+' / '+cards.length+' 例';}input.addEventListener('input',filter);family.addEventListener('change',filter);filter();
'''
    output = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(stage)}</title><style>{css}</style></head><body><main><header class="hero"><div class="eyebrow">SCIENTIFIC FIGURES · WHOLE-FIGURE REPRODUCTIONS</div><h1>{esc(stage)}</h1><p>{status}</p><p>每幅图保留作者的方法、数据和主张，提供可编辑源码、原生 TeX 图注及论文置入页。图像结果使用可追溯的作者原始像素；布局、文字与标注分别制作。</p><div class="counts">{''.join(f'<span><b>{counts[f]}</b>{family_name[f]}</span>' for f in family_name)}</div><p><a href="HANDBOOK.html">绘图工作流手册</a> · <a href="RESEARCH_LIBRARY.html">150 篇完整阅读分析</a></p></header><section class="toolbar" aria-label="检索案例"><input id="search" type="search" aria-label="检索案例编号、论文或图意" placeholder="检索编号、论文、方法或图意"><select id="family" aria-label="选择图形类别"><option value="">全部图形</option>{''.join(f'<option value="{f}">{family_name[f]}</option>' for f in family_name)}</select><span id="count" aria-live="polite"></span></section>{''.join(cards)}<footer>本页图片与图注直接来自记录的原生构建产物。可单独离线阅读预览，PDF、TeX 和阅读记录链接在解压完整交付包后可用。</footer></main><script>{script}</script></body></html>'''
    target = args.output or root / 'CASE_GALLERY.html'
    target.write_text(output, encoding='utf-8')
    receipt = {'output': str(target.name), 'stage': 'RELEASE' if acceptance else 'DEVELOPMENT_PREVIEW',
               'sha256': sha(target), 'bytes': target.stat().st_size, 'cases': len(rows), 'counts': counts,
               'run_report_sha256': sha(run_path), 'registry_sha256': sha(suite/'CASE_REGISTRY.json'),
               'selection_sha256': sha(suite/'FINAL_SELECTION.json'),
               'acceptance_sha256': sha(args.acceptance) if args.acceptance else None,
               'created_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'outputs': records}
    (workspace.parent/'case_gallery_build.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='outputs'},ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
