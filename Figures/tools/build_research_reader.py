#!/usr/bin/env python3
"""Build an offline reader from completed, audited paper analyses.

Rendering an analysis does not perform reading, approve a figure, or create a
new paper record. The exact source Markdown and its SHA remain authoritative.
"""
from __future__ import annotations
import argparse
import csv
import datetime
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def markdown_code_mask(text: str) -> bytearray:
    """Use Pandoc's own GFM source positions to protect every code container."""
    parsed = subprocess.run(
        ['pandoc', '--from=gfm+sourcepos-tex_math_dollars-tex_math_gfm', '--to=json'],
        input=text, capture_output=True, text=True, check=True,
    )
    if parsed.stderr.strip():
        raise ValueError('Resolve Markdown source-position warning: ' + parsed.stderr)
    document = json.loads(parsed.stdout)
    lines = text.splitlines(keepends=True)
    starts, offset = [], 0
    for line in lines:
        starts.append(offset)
        offset += len(line)

    def source_offset(line_number: int, column: int) -> int:
        # CommonMark can report virtual trailing blank lines for a code block
        # that reaches EOF (including an unclosed fence). They map to real EOF.
        if line_number >= len(lines) + 1 and column == 1:
            return len(text)
        if not 1 <= line_number <= len(lines):
            raise ValueError('Pandoc code source position is outside the Markdown')
        line = lines[line_number - 1]
        index, visual_column = 0, 1
        # Pandoc/CommonMark columns count Unicode characters and expand tabs
        # to four-column stops. Source strings and recorded hashes stay intact.
        while index < len(line) and visual_column < column:
            visual_column += 4 - (visual_column - 1) % 4 if line[index] == '\t' else 1
            index += 1
        return starts[line_number - 1] + index

    mask = bytearray(len(text))
    pending = [(document, [])]
    while pending:
        node, enclosing_positions = pending.pop()
        if isinstance(node, dict):
            kind = node.get('t')
            positions = enclosing_positions
            if kind in {'Div', 'Span', 'Code', 'CodeBlock'}:
                own_positions = [value for key, value in node['c'][0][2] if key == 'data-pos']
                positions = own_positions or enclosing_positions
            # Raw HTML blocks are not parsed as Markdown by GFM. Their source
            # positions are carried by the surrounding native Div, not the
            # RawBlock itself; do not insert visible backslashes into them.
            if kind in {'Code', 'CodeBlock', 'RawBlock'}:
                if not positions:
                    raise ValueError('Pandoc did not report a code source position')
                for positions_string in positions:
                    for span in positions_string.split(';'):
                        match = re.fullmatch(r'(\d+):(\d+)-(\d+):(\d+)', span)
                        if not match:
                            raise ValueError('Unsupported Pandoc code source position: ' + span)
                        line0, col0, line1, col1 = map(int, match.groups())
                        start, stop = source_offset(line0, col0), source_offset(line1, col1)
                        mask[start:stop] = b'\1' * (stop - start)
            pending.extend((value, positions) for value in node.values())
        elif isinstance(node, list):
            pending.extend((value, enclosing_positions) for value in node)
    return mask


def protect_currency_dollars(text: str) -> tuple[str, int]:
    """Escape bare numeric currency markers only in a non-code conversion copy.

    GFM can pair the first two dollars in ``$0.13, $0.47`` as math. A closing
    inline-math dollar must not be preceded by whitespace or followed by a
    digit. Preserve valid math, including numeric formulas. Code ranges come
    from Pandoc's GFM AST, including nested blockquotes, lists and indentation;
    no handwritten Markdown container parser or source-file edit is involved.
    """
    code = markdown_code_mask(text)
    parts, escaped = [], 0
    i, length = 0, len(text)
    while i < length:
        if code[i]:
            parts.append(text[i]); i += 1
            continue
        if text[i] == '\\':
            parts.append(text[i:i + 2]); i += 2
            continue
        if text.startswith('$$', i):
            end = text.find('$$', i + 2)
            stop = end + 2 if end >= 0 else i + 2
            parts.append(text[i:stop]); i = stop
            continue
        if text[i] == '$':
            end = i + 1
            while end < length:
                if code[end]:
                    end += 1
                    continue
                if text.startswith('\n\n', end) or text.startswith('\r\n\r\n', end):
                    end = length
                    break
                if text[end] == '\\':
                    end += 2
                    continue
                if text[end] == '$':
                    break
                end += 1
            closes_math = (end < length and end > i + 1 and
                           not text[end - 1].isspace() and
                           not text.startswith('$$', end) and
                           (end + 1 == length or not text[end + 1].isdigit()))
            if closes_math:
                parts.append(text[i:end + 1]); i = end + 1
                continue
            if i + 1 < length and text[i + 1].isdigit():
                parts.append(r'\$'); escaped += 1; i += 1
                continue
        parts.append(text[i]); i += 1
    return ''.join(parts), escaped


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    out = args.output or root / 'RESEARCH_LIBRARY.html'
    lib = root / 'research/full_paper_library'
    catalogue = json.loads((lib / 'catalogue.json').read_text(encoding='utf-8'))
    rows = [row for row in catalogue['papers'] if row.get('strict_core_eligible') is True]
    if len(rows) < 150:
        raise ValueError('The reader requires at least 150 papers approved by the strict library audit')
    metadata_path = lib / 'LITERATURE_150.csv'
    with metadata_path.open(encoding='utf-8-sig', newline='') as stream:
        metadata_rows = list(csv.DictReader(stream))
    metadata_by_id = {row['ID']: row for row in metadata_rows}
    if len(metadata_by_id) != len(rows) or set(metadata_by_id) != {row['paper_id'] for row in rows}:
        raise ValueError('The verified literature metadata must cover exactly the strict reading set')
    help_text = subprocess.run(['pandoc', '--help'], check=True, capture_output=True, text=True).stdout
    math_option = '--math-method=mathml' if '--math-method' in help_text else '--mathml'
    sections, nav, inventory = [], [], []
    total_items = 0
    total_currency_escapes = 0
    esc = html.escape
    for row in sorted(rows, key=lambda r: r['paper_id']):
        pid = row['paper_id']
        folder = lib / 'papers' / pid
        record = json.loads((folder / 'analysis.json').read_text(encoding='utf-8'))
        analysis = folder / record.get('analysis_file', 'analysis.md')
        if digest(analysis) != record['analysis_sha256']:
            raise ValueError(f'{pid}: analysis SHA does not match the actual reviewed Markdown')
        if record.get('status') != 'FULL_PAPER_ANALYZED':
            raise ValueError(f'{pid}: incomplete paper')
        source = record['source']
        text = analysis.read_text(encoding='utf-8')
        conversion_text, currency_escapes = protect_currency_dollars(text)
        total_currency_escapes += currency_escapes
        converted = subprocess.run(
            ['pandoc', '--from=gfm+tex_math_dollars', '--to=html5', math_option, '--wrap=none'],
            input=conversion_text, capture_output=True, text=True, check=True,
        )
        if converted.stderr.strip():
            raise ValueError(f'{pid}: Pandoc warning must be resolved: {converted.stderr}')
        body = converted.stdout
        # Namespace every heading/link so repeated F1/T1 titles remain local.
        body = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{pid}--{m.group(1)}"', body)
        body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pid}--{m.group(1)}"', body)
        def resolve_link(match: re.Match) -> str:
            target = html.unescape(match.group(1))
            if re.match(r'^(?:https?:|mailto:|#)', target):
                return match.group(0)
            # Markdown links are relative to the individual analysis directory.
            base, sep, fragment = target.partition('#')
            resolved = (analysis.parent / base).resolve()
            if not resolved.is_relative_to(root):
                return match.group(0)
            relative = resolved.relative_to(root).as_posix()
            return f'href="{esc(relative + (sep + fragment if sep else ""), quote=True)}"'
        body = re.sub(r'href="([^"]+)"', resolve_link, body)
        body = body.replace('<table>', '<div class="table-scroll" tabindex="0"><table>').replace('</table>', '</table></div>')
        title = row['title']
        items = record['confirmed_inventory']['total_items']
        total_items += items
        source_url = source.get('pdf_url') or source.get('source_url') or ''
        source_link = f'<a href="{esc(source_url, quote=True)}" target="_blank" rel="noreferrer">原始来源</a>' if source_url else ''
        md_link = analysis.relative_to(root).as_posix()
        json_link = (folder / 'analysis.json').relative_to(root).as_posix()
        version = source.get('version', '固定来源版本')
        pages = source.get('pdf_pages', '?')
        metadata_record = metadata_by_id[pid]
        venue = metadata_record['venue']
        year = metadata_record['年份']
        authors = metadata_record['作者']
        metadata = f'{esc(year)} · {esc(venue)} · 主阅读源 {pages} 页 · {items} 个图表/清单对象'
        sections.append(
            f'<article id="{pid}" data-paper><details><summary><span class="pid">{pid}</span>'
            f'<span><strong>{esc(title)}</strong><small>{metadata}</small></span></summary>'
            f'<div class="paper-body"><div class="source-box"><p>{esc(authors)}</p><p>{esc(str(version))}</p>'
            f'<p class="source-links">{source_link} <a href="{esc(md_link, quote=True)}">分析原文</a> '
            f'<a href="{esc(json_link, quote=True)}">阅读范围与来源记录</a></p>'
            f'<p class="hash">PDF SHA-256: {esc(str(source.get("pdf_sha256", "")))}</p></div>'
            f'{body}<p class="back"><a href="#top">返回检索</a></p></div></details></article>'
        )
        nav.append(f'<a href="#{pid}" data-nav="{pid}"><b>{pid}</b> {esc(title)}</a>')
        inventory.append({'paper_id': pid, 'analysis_path': md_link, 'analysis_sha256': record['analysis_sha256'], 'items': items, 'source_sha256': source.get('pdf_sha256'), 'currency_dollars_escaped_for_conversion': currency_escapes})
    css = '''
:root{--ink:#142d39;--muted:#526773;--accent:#125d79;--line:#dbe4e8;--soft:#f4f7f8}
*{box-sizing:border-box}html{scroll-padding-top:18px}body{margin:0;background:#fff;color:var(--ink);font:16px/1.8 system-ui,-apple-system,"Segoe UI","Noto Sans CJK SC","Microsoft YaHei",sans-serif}a{color:var(--accent);text-underline-offset:3px;overflow-wrap:anywhere}a:focus-visible,input:focus-visible,summary:focus-visible,button:focus-visible{outline:3px solid #bb7d14;outline-offset:3px}aside{position:fixed;left:0;top:0;bottom:0;width:285px;padding:24px 20px;background:var(--soft);border-right:1px solid var(--line);overflow:auto}aside h2{font-size:18px;margin:0 0 15px}aside a{display:block;font-size:12px;line-height:1.5;padding:7px 0;text-decoration:none}aside b{margin-right:5px}main{max-width:1320px;margin-left:285px;padding:40px 48px 70px}header{margin-bottom:30px;border-bottom:2px solid var(--ink);padding-bottom:25px}h1{font-size:32px;line-height:1.4;margin:12px 0}h2{font-size:24px;line-height:1.5}h3{font-size:20px;line-height:1.5}h4{font-size:17px}.eyebrow{color:var(--muted);letter-spacing:.07em;font-size:12px}.intro{max-width:850px}.toolbar{position:sticky;top:0;background:#fff;padding:12px 0 16px;z-index:2;border-bottom:1px solid var(--line)}label{font-weight:650;font-size:14px}input{width:100%;font:inherit;border:1px solid #8ca5b1;padding:12px 14px;border-radius:5px;margin-top:6px}.actions{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-top:10px}button{font-family:inherit;font-size:14px;line-height:1.5;padding:5px 10px;background:var(--soft);border:1px solid var(--line);border-radius:4px;cursor:pointer}#count{font-size:13px;color:var(--muted)}article{border-bottom:1px solid var(--line);scroll-margin-top:150px}summary{cursor:pointer;display:flex;align-items:start;gap:15px;list-style:none;padding:23px 4px}summary::before{content:'+';color:var(--accent);font-size:22px;line-height:1.2}details[open]>summary::before{content:'−'}summary strong{display:block;font-size:17px;font-weight:650;line-height:1.5}summary small{display:block;color:var(--muted);font-size:12px;margin-top:5px}.pid{font:13px/1.8 ui-monospace,monospace;white-space:nowrap;color:var(--accent)}.paper-body{padding:0 12px 35px 45px;overflow-wrap:anywhere}.source-box{border:1px solid var(--line);background:var(--soft);padding:12px 16px;margin-bottom:24px;font-size:13px}.source-box p{margin:5px 0}.source-links{display:flex;gap:16px;flex-wrap:wrap}.hash{font:11px/1.7 ui-monospace,monospace;color:var(--muted)}.table-scroll{overflow-x:auto;margin:20px 0}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:10px 12px;border:1px solid var(--line);vertical-align:top;text-align:left;min-width:75px}th{background:var(--soft)}pre{background:var(--soft);border:1px solid var(--line);padding:16px;overflow:auto;font-size:13px;line-height:1.6}code{font-family:ui-monospace,monospace;font-size:.9em}blockquote{border-left:3px solid #8da9b8;margin-left:0;padding-left:20px}img{max-width:100%;height:auto}math{font-size:1em}math[display="block"]{display:block;overflow-x:auto;padding:12px 0}annotation{display:none}.back{text-align:right;font-size:13px}footer{margin-top:30px;font-size:13px;color:var(--muted)}[hidden]{display:none!important}
@media(max-width:1000px){aside{width:220px}main{margin-left:220px;padding:28px}}
@media(max-width:760px){aside{display:none}main{margin:0;padding:24px 18px}h1{font-size:27px}.paper-body{padding-left:0}summary{gap:9px}.toolbar{position:static}article{scroll-margin-top:15px}td,th{min-width:115px}summary strong{font-size:16px}}
@media print{aside,.toolbar,.back{display:none}main{margin:0;padding:0;max-width:none}body{font-size:10pt}details>summary{break-after:avoid}article{break-before:page}details .paper-body{display:block!important;padding:0}pre{white-space:pre-wrap}a{color:inherit}}
'''
    script = '''
const input=document.getElementById('search'),articles=[...document.querySelectorAll('[data-paper]')],nav=[...document.querySelectorAll('[data-nav]')],count=document.getElementById('count');
const content=new Map(articles.map(a=>[a.id,a.textContent.toLocaleLowerCase()]));
function filter(){const terms=input.value.trim().toLocaleLowerCase().split(/\\s+/).filter(Boolean);let n=0;for(const a of articles){const visible=terms.every(t=>content.get(a.id).includes(t));a.hidden=!visible;if(visible)n++;}for(const link of nav)link.hidden=document.getElementById(link.dataset.nav).hidden;count.textContent=n+' / '+articles.length+' 篇';}
input.addEventListener('input',filter);document.getElementById('expand').addEventListener('click',()=>articles.filter(a=>!a.hidden).forEach(a=>a.querySelector('details').open=true));document.getElementById('collapse').addEventListener('click',()=>articles.forEach(a=>a.querySelector('details').open=false));
function reveal(){const id=decodeURIComponent(location.hash.slice(1));const node=document.getElementById(id);if(!node)return;const article=node.matches('[data-paper]')?node:node.closest('[data-paper]');if(article){if(article.hidden){input.value='';filter();}article.querySelector('details').open=true;requestAnimationFrame(()=>node.scrollIntoView());}}
window.addEventListener('hashchange',reveal);window.addEventListener('beforeprint',()=>articles.forEach(a=>a.querySelector('details').open=true));filter();reveal();
'''
    output = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{len(rows)}篇科研绘图精读库</title><style>{css}</style></head><body><aside><h2>完整论文精读库</h2><a href="HANDBOOK.html">返回绘图工作流手册</a><nav aria-label="论文目录">{''.join(nav)}</nav></aside><main id="top"><header><div class="eyebrow">SCIENTIFIC FIGURES · READING LIBRARY</div><h1>{len(rows)} 篇完整论文精读<br>逐图、逐表的表达经验</h1><p class="intro">从作者的问题、方法与主张出发，分析每幅图如何组织对象、关系、数据和阅读顺序。每篇保留固定版本、全文范围、正式补充材料处置与逐项分析；点击标题即可展开完整内容。</p><p class="intro">本页汇集 {total_items:,} 个图表与清单展示对象的分析。多面板及跨页图按完整编号合并；这些展示对象与最终图复现的计数分别维护。绘图忠实作者确定的主张，内部来源核对不会自动加入作者图文。</p><p><a href="HANDBOOK.html">绘图工作流手册</a> · <a href="research/full_paper_library/READING_INDEX.md">阅读索引</a> · <a href="research/full_paper_library/LITERATURE_150.csv">150 篇筛选表</a> · <a href="research/full_paper_library/SYNTHESIS_FOR_FIGURE_WORKFLOW.md">图形设计综合</a> · <a href="research/full_paper_library/formal_material_scope.json">文献范围</a></p></header><section class="toolbar" aria-label="检索论文"><label for="search">检索标题、方法、图表或具体表达经验</label><input id="search" type="search" placeholder="例如：Agent、memory、图例、字体、消融" autocomplete="off"><div class="actions"><span id="count" aria-live="polite"></span><button type="button" id="expand">展开检索结果</button><button type="button" id="collapse">收起全部</button></div></section>{''.join(sections)}<footer>分析原文、来源身份与阅读记录随包提供。此离线页面由已核对的分析文件生成，不增加阅读次数或图复现数量。</footer></main><script>{script}</script></body></html>'''
    out.write_text(output, encoding='utf-8')
    receipt = {'output': out.name, 'papers': len(rows), 'scientific_display_items': total_items,
               'sha256': digest(out), 'bytes': out.stat().st_size, 'mathml_count': output.count('<math'),
               'input_analyses': inventory, 'literature_metadata_sha256': digest(metadata_path),
               'currency_dollars_escaped_for_conversion': total_currency_escapes,
               'rendered_at_utc': datetime.datetime.now(datetime.timezone.utc).isoformat()}
    receipt_path = root / 'qa/V1_5/reading_reader_build.json'
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in receipt.items() if k != 'input_analyses'}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
