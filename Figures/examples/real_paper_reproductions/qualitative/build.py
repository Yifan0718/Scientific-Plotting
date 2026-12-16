"""Rebuild published scientific panels with independent TeX labels and layout.

No model inference or synthetic scientific data. See each case's extraction_recipe.json.
Use: python build.py [V01 ...] ; the distributed assets make rebuilding offline possible.
"""
from pathlib import Path
import argparse, base64, hashlib, html, io, json, math, os, re, subprocess, sys
from datetime import datetime, timezone
import fitz
from PIL import Image, ImageChops
BASE = Path(__file__).resolve().parent
PRIVATE = BASE / 'private'
CASES = BASE / 'cases'
MM_TO_PT = 72 / 25.4

def digest(b):
    return hashlib.sha256(b).hexdigest()

def dump(p, x):
    Path(p).write_text(json.dumps(x, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def pxhash(im):
    return digest(im.tobytes())

def load_assets(case, folder):
    """Verify and load frozen panel pixels; no source PDF or network is used."""
    trace = json.loads((folder / 'asset_trace.json').read_text(encoding='utf-8'))
    records = {a['asset_id']: a for a in trace['assets']}
    assert set(records) == {a['id'] for a in case['assets']}, 'Asset inventory mismatch'
    for a in case['assets']:
        fp = folder / 'assets' / a['file']
        raw = fp.read_bytes()
        im = Image.open(io.BytesIO(raw)).convert('RGB')
        r = records[a['id']]
        assert digest(raw) == r['asset_file_sha256'], (case['id'], a['id'], 'file hash')
        assert pxhash(im) == r['asset_pixel_sha256'], (case['id'], a['id'], 'pixel hash')
        assert list(im.size) == r['dimensions']
        a['pixel_dimensions'] = list(im.size)
        a['pixel_sha256'] = pxhash(im)
        a['png_sha256'] = digest(raw)
        if a.get('native_text'):
            native=r.get('native_text_asset',{})
            assert native.get('expected_text')==a['native_text'], 'Native prompt text identity mismatch'
            for field,key in [('tex_pdf','pdf_sha256'),('tex_source','tex_sha256'),('font_metadata','metadata_sha256')]:
                name=a.get(field)
                assert isinstance(name,str) and Path(name).name==name and '\\' not in name, 'Unsafe native text asset filename'
                assert digest((folder/'assets'/name).read_bytes())==native.get(key), (a['id'],field,'hash')
            native_pdf=fitz.open(folder/'assets'/a['tex_pdf'])
            assert len(native_pdf)==1 and native_pdf[0].get_text().strip()==a['native_text'], 'Native prompt PDF text mismatch'
            for font in native_pdf[0].get_fonts(full=True):
                assert font[2]!='Type3' and native_pdf.extract_font(font[0])[3], 'Native prompt font not embedded'
            pix=native_pdf[0].get_pixmap(dpi=native['preview_dpi'],alpha=False)
            derived=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
            assert pxhash(derived)==r['asset_pixel_sha256'], 'Native text PNG preview differs from native PDF'
    assert digest((folder / 'original_reference.png').read_bytes()) == trace['original_reference']['sha256']

def tex_environment(override=None):
    env = os.environ.copy()
    if override:
        env.update(json.loads(Path(override).read_text(encoding='utf-8')))
    env['SOURCE_DATE_EPOCH'] = '1735689600'
    env['FORCE_SOURCE_DATE'] = '1'
    env['TZ'] = 'UTC'
    return env

def run_tex(folder, filename, env):
    engine = env.get('PAPER_TEX_ENGINE') or os.environ.get('PAPER_TEX_ENGINE') or 'pdflatex'
    r = subprocess.run([engine, '-interaction=nonstopmode', '-halt-on-error', '-file-line-error', '-no-shell-escape', filename], cwd=folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8')
    forbidden = re.findall('(?:Missing character:[^\\n]*|[^\\n]*Font Warning[^\\n]*|Overfull \\\\[hv]box[^\\n]*)', r.stdout)
    if forbidden:
        (folder / 'tex_quality_error.txt').write_text(r.stdout, encoding='utf-8')
        raise RuntimeError('TeX quality gate: ' + filename + '; ' + ' | '.join(forbidden))
    return r

def texescape(s):
    if s.startswith('$') and s.endswith('$'):
        return s
    for x, y in [('&', '\\&'), ('%', '\\%'), ('_', '\\_'), ('#', '\\#')]:
        s = s.replace(x, y)
    return s

def tc(s):
    s = s.lstrip('#')
    return '{rgb,255:red,' + str(int(s[:2], 16)) + ';green,' + str(int(s[2:4], 16)) + ';blue,' + str(int(s[4:], 16)) + '}'

class Drawing:

    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.ops = []

    def text(self, x, y, s, size=8.5, anchor='start', bold=False, color='#202326'):
        self.ops.append(dict(type='text', x=x, y=y, text=s, size=size, anchor=anchor, bold=bold, color=color))

    def image(self, asset, x, y, w, h=None,tex_pdf=None,outer_sep_pt=None):
        if h is None:
            h = w * asset['pixel_dimensions'][1] / asset['pixel_dimensions'][0]
        native=tex_pdf or asset.get('tex_pdf')
        if native:
            assert asset.get('native_text') and native==asset.get('tex_pdf'), 'Native PDF must be declared by the verified text asset'
        if outer_sep_pt is not None:
            assert outer_sep_pt == 0, 'Only an explicit zero image-node outer separation is supported'
        self.ops.append(dict(type='image', asset=asset['id'], file='assets/' + asset['file'], x=x, y=y, w=w, h=h,
                             **({'tex_pdf':'assets/'+native,'native_text':asset['native_text']} if native else {}),
                             **({'outer_sep_pt':outer_sep_pt} if outer_sep_pt is not None else {})))
        return h

    def line(self, x1, y1, x2, y2, color='#AEB5BD', width=0.18, arrow=False):
        self.ops.append(dict(type='line', x1=x1, y1=y1, x2=x2, y2=y2, color=color, width=width, arrow=arrow))

    def rect(self, x, y, w, h, color='#316B8E', width=0.28, fill=None):
        self.ops.append(dict(type='rect', x=x, y=y, w=w, h=h, color=color, width=width, fill=fill))

def make_drawing(case):
    d = Drawing(*case['size_mm'])
    a = {a['id']: a for a in case['assets']}
    for op in case['drawing']:
        k = op['type']
        args = {x: y for x, y in op.items() if x != 'type'}
        if k == 'image':
            args['asset'] = a[args.pop('asset')]
        getattr(d, k)(**args)
    return d

def write_outputs(case, folder):
    d = make_drawing(case)
    dump(folder / 'layout.json', dict(size_mm=[d.w, d.h], font='TeX via shared paper_fonts.tex and figure_typography.tex', text_source='figure.tex', elements=d.ops))
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{d.w}mm" height="{d.h}mm" viewBox="0 0 {d.w} {d.h}">', '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#616970"/></marker></defs>', '<rect width="100%" height="100%" fill="white"/>']
    tex = ['\\pdfinfoomitdate=1', '\\pdftrailerid{}', '\\pdfsuppressptexinfo=15', '\\documentclass[tikz,border=0pt]{standalone}', '\\input{../../paper_fonts.tex}', '\\input{../../figure_typography.tex}', '\\usepackage{graphicx,xcolor}', '\\usetikzlibrary{arrows.meta}', '\\begin{document}', '\\begin{tikzpicture}[x=1mm,y=-1mm]', f'\\useasboundingbox (0,0) rectangle ({d.w},{d.h});']
    label_count = 0
    for n, o in enumerate(d.ops):
        if o['type'] == 'image':
            data = base64.b64encode((folder / o['file']).read_bytes()).decode()
            svg.append(f'''<image id="{o['asset']}" x="{o['x']}" y="{o['y']}" width="{o['w']}" height="{o['h']}" xlink:href="{o['file']}"/>''')
            outer_sep = ',outer sep=%spt' % o['outer_sep_pt'] if 'outer_sep_pt' in o else ''
            tex.append('\\node[anchor=north west,inner sep=0pt%s] at (%s,%s) {\\includegraphics[width=%smm,height=%smm]{%s}};' % (outer_sep, o['x'], o['y'], o['w'], o['h'], o.get('tex_pdf',o['file'])))
        elif o['type'] == 'text':
            label_count += 1
            pt = o['size']
            svgsize = pt * 25.4 / 72
            lines = o['text'].split('\n')
            weight = '700' if o['bold'] else '400'
            text = html.escape(lines[0])
            anchor = {'start': 'north west', 'middle': 'north', 'end': 'north east'}[o['anchor']]
            svg.append(f'''<text x="{o['x']}" y="{o['y'] + svgsize * 0.79}" font-family="Nimbus Roman, Times New Roman, serif" font-size="{svgsize}" text-anchor="{o['anchor']}" font-weight="{weight}" fill="{o['color']}">''')
            for j, s in enumerate(lines):
                svg.append(f'''<tspan x="{o['x']}" dy="{(0 if j == 0 else svgsize * 1.15)}">{html.escape(s)}</tspan>''')
            svg.append('</text>')
            color = o['color'].lstrip('#')
            body = '\\\\'.join((texescape(s) for s in lines))
            cmd = '\\bfseries ' if o['bold'] else ''
            align = {'start': 'left', 'middle': 'center', 'end': 'right'}[o['anchor']]
            tex.append(f"\\node[anchor={anchor},inner sep=0pt,align={align},text={{rgb,255:red,{int(color[:2], 16)};green,{int(color[2:4], 16)};blue,{int(color[4:], 16)}}},font=\\FigureFontFamily\\fontsize{{{pt}}}{{{pt * 1.15}}}\\selectfont {cmd}] at ({o['x']},{o['y']}) {{{body}}};")
        elif o['type'] == 'line':
            marker = ' marker-end="url(#arrow)"' if o['arrow'] else ''
            svg.append(f'''<line x1="{o['x1']}" y1="{o['y1']}" x2="{o['x2']}" y2="{o['y2']}" stroke="{o['color']}" stroke-width="{o['width']}"{marker}/>''')
            arrow = '-{Stealth[length=1.6mm,width=1.2mm]},' if o['arrow'] else ''
            tex.append(f"\\draw[{arrow}draw={tc(o['color'])},line width={o['width']}mm] ({o['x1']},{o['y1']}) -- ({o['x2']},{o['y2']});")
        elif o['type'] == 'rect':
            svg.append(f'''<rect x="{o['x']}" y="{o['y']}" width="{o['w']}" height="{o['h']}" fill="{o['fill'] or 'none'}" stroke="{o['color']}" stroke-width="{o['width']}"/>''')
            fill = ',fill=' + tc(o['fill']) if o['fill'] else ''
            if o['width'] == 0:
                tex.append(f"\\path[draw=none{fill}] ({o['x']},{o['y']}) rectangle ({o['x'] + o['w']},{o['y'] + o['h']});")
            else:
                tex.append(f"\\draw[draw={tc(o['color'])},line width={o['width']}mm{fill}] ({o['x']},{o['y']}) rectangle ({o['x'] + o['w']},{o['y'] + o['h']});")
    svg.append('</svg>')
    tex += ['\\end{tikzpicture}', '\\end{document}']
    (folder / 'figure_live_text.svg').write_text('\n'.join(svg), encoding='utf-8')
    (folder / 'figure.tex').write_text('\n'.join(tex) + '\n', encoding='utf-8')
    env = tex_environment(os.environ.get('REAL_QUAL_TEX_ENV_JSON'))
    r = run_tex(folder, 'figure.tex', env)
    if r.returncode:
        (folder / 'build_error.txt').write_text(r.stdout, encoding='utf-8')
        raise RuntimeError(case['id'] + ': TeX build failed; ' + r.stdout[-1500:])
    pdf = fitz.open(folder / 'figure.pdf')
    page = pdf[0]
    page.get_pixmap(matrix=fitz.Matrix(2.5, 2.5), alpha=False).save(folder / 'figure.png')
    (folder / 'figure.svg').write_text(page.get_svg_image(text_as_path=True), encoding='utf-8')
    fonts = page.get_fonts(full=True)
    ref = Image.open(folder / 'original_reference.png').convert('RGB')
    red = Image.open(folder / 'figure.png').convert('RGB')
    common = red.width
    old = ref.resize((common, round(ref.height * common / ref.width)), Image.Resampling.LANCZOS)
    gap = 60
    head = 65
    compare = Image.new('RGB', (common * 2 + gap, max(old.height, red.height) + head), 'white')
    compare.paste(old, (0, head))
    compare.paste(red, (common + gap, head))
    from PIL import ImageDraw, ImageFont
    font = ImageFont.load_default(size=26)
    draw = ImageDraw.Draw(compare)
    draw.text((2, 10), 'Published figure', fill='#202326', font=font)
    draw.text((common + gap + 2, 10), 'Reconstructed layout', fill='#202326', font=font)
    compare.save(folder / 'comparison.png')
    compare.resize((1800, round(compare.height * 1800 / compare.width)), Image.Resampling.BICUBIC).save(folder / 'comparison_preview.png')
    dump(folder / 'build_validation.json', dict(build_success=True, manual_visual_status='PENDING', font_family_requested='TeX via shared paper_fonts.tex and figure_typography.tex', embedded_pdf_fonts=[list(f) for f in fonts], vector_label_count=label_count,
        science_panel_count=sum(not a.get('native_text') for a in case['assets']),
        native_prompt_text_asset_count=sum(bool(a.get('native_text')) for a in case['assets']),
        source_figure_used_as_output_panel=False, images_pixel_modified=False, physical_size_mm=[d.w, d.h], svg_text_policy='figure.svg preserves exact TeX glyph outlines; editable labels remain in figure.tex and layout.json. Native author-prompt text fragments retain their own TeX source and embedded-font PDF; PNG is a browser preview only. figure_live_text.svg is an additional editable-text working copy, not the typography authority.', comparison_protocol='Original and reconstruction displayed at the same final figure width; not equalized by object area. Original is only in the comparison artifact.', final_files={f: digest((folder / f).read_bytes()) for f in ['figure.pdf', 'figure.svg', 'figure.png', 'figure.tex']}, created_utc=datetime.now(timezone.utc).isoformat()))
    for ext in ['aux', 'log']:
        p = folder / ('figure.' + ext)
        if p.exists():
            p.unlink()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='*')
    ap.add_argument('--engine', help='pdfLaTeX-compatible executable path; defaults to PAPER_TEX_ENGINE or pdflatex')
    ap.add_argument('--tex-env-json', help='Existing TeX environment JSON mapping')
    args = ap.parse_args()
    if args.engine:
        os.environ['PAPER_TEX_ENGINE'] = args.engine
    if args.tex_env_json:
        os.environ['REAL_QUAL_TEX_ENV_JSON'] = str(Path(args.tex_env_json).resolve())
    defs = json.loads((BASE / 'case_definitions.json').read_text(encoding='utf-8'))
    for case in defs:
        if args.ids and case['id'] not in args.ids:
            continue
        folder = CASES / case['id']
        folder.mkdir(parents=True, exist_ok=True)
        load_assets(case, folder)
        dump(folder / 'case.json', case)
        write_outputs(case, folder)
        print(case['id'], 'built', flush=True)
if __name__ == '__main__':
    main()
