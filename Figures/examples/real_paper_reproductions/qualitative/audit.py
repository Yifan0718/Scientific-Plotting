"""Check file integrity, preserved panel pixels, PDF geometry and font embedding.

These checks deliberately make no visual-quality or independent-review claim.
"""
from pathlib import Path
import argparse, hashlib, io, json
import fitz
from PIL import Image
B = Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def ph(im):
    return hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()

def dump(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def check(cid):
    f = B / 'cases' / cid
    c = json.loads((f / 'case.json').read_text(encoding='utf-8'))
    tr = json.loads((f / 'asset_trace.json').read_text(encoding='utf-8'))
    layout = json.loads((f / 'layout.json').read_text(encoding='utf-8'))
    doc = fitz.open(f / 'figure.pdf')
    assert len(doc) == 1
    page = doc[0]
    refs = {a['asset_id']: a for a in tr['assets']}
    pixels = {}
    alpha_pixels = {}
    assets = [];native_text_assets=[]
    for a in c['assets']:
        p = f / 'assets' / a['file']
        im = Image.open(p).convert('RGB')
        r = refs[a['id']]
        assert sha(p) == r['asset_file_sha256'] and ph(im) == r['asset_pixel_sha256'], (cid, a['id'], 'asset bytes/pixels')
        assert list(im.size) == r['dimensions']
        if a.get('native_text'):
            native=r.get('native_text_asset',{})
            assert native.get('expected_text')==a['native_text']
            for field,key in [('tex_pdf','pdf_sha256'),('tex_source','tex_sha256'),('font_metadata','metadata_sha256')]:
                assert sha(f/'assets'/a[field])==native[key], (cid,a['id'],field,'native asset hash')
            assert a['native_text'] in page.get_text(), (cid,a['id'],'native prompt not present in final PDF text')
            native_text_assets.append({'id':a['id'],'expected_text':a['native_text'],
                'native_pdf_sha256':native['pdf_sha256'],'text_present_in_final_pdf':True,
                'preview_pixel_sha256':ph(im),'role':'author prompt text; not a scientific image output'})
        else:pixels[a['id']] = ph(im)
        asset_record = {'id': a['id'], 'sha256': sha(p), 'pixel_sha256': ph(im), 'dimensions': list(im.size)}
        if r.get('asset_alpha_pixel_sha256'):
            rgba = Image.open(p)
            assert rgba.mode == 'RGBA', (cid, a['id'], 'declared alpha asset must be RGBA')
            rgba_hash = hashlib.sha256(rgba.tobytes()).hexdigest()
            alpha_hash = hashlib.sha256(rgba.getchannel('A').tobytes()).hexdigest()
            assert rgba_hash == r['asset_rgba_pixel_sha256'], (cid, a['id'], 'RGBA pixels')
            assert alpha_hash == r['asset_alpha_pixel_sha256'], (cid, a['id'], 'alpha pixels')
            alpha_pixels[a['id']] = alpha_hash
            asset_record.update(rgba_pixel_sha256=rgba_hash, alpha_pixel_sha256=alpha_hash)
        assets.append(asset_record)
    decoded = {}
    decoded_alpha = {}
    for x in page.get_images(full=True):
        pix = fitz.Pixmap(doc, x[0])
        if pix.colorspace and pix.colorspace.n != 3:
            pix = fitz.Pixmap(fitz.csRGB, pix)
        im = Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB')
        decoded[x[0]] = ph(im)
        if x[1]:
            mask = fitz.Pixmap(doc, x[1])
            assert mask.colorspace and mask.colorspace.n == 1 and not mask.alpha
            decoded_alpha[x[0]] = hashlib.sha256(mask.samples).hexdigest()
    for asset, value in pixels.items():
        assert value in decoded.values(), (cid, asset, 'PDF pixel payload mismatch')
    alpha_verified = []
    for asset, value in alpha_pixels.items():
        matches = [xref for xref in decoded if decoded[xref] == pixels[asset] and decoded_alpha.get(xref) == value]
        assert matches, (cid, asset, 'PDF native SMask payload mismatch')
        alpha_verified.append({'id': asset, 'alpha_pixel_sha256': value, 'pdf_image_xrefs': matches})
    fonts = []
    for ft in page.get_fonts(full=True):
        data = doc.extract_font(ft[0])
        assert data[3] and ft[2] != 'Type3', (cid, 'unembedded or Type3 font', ft)
        fonts.append({'name': ft[3], 'type': ft[2], 'embedded_bytes': len(data[3])})
    w, h = c['size_mm']
    actual = [page.rect.width * 25.4 / 72, page.rect.height * 25.4 / 72]
    assert max(abs(actual[0] - w), abs(actual[1] - h)) < 0.015, (cid, 'physical dimensions', actual, c['size_mm'])
    for op in layout['elements']:
        if op['type'] == 'image':
            assert op['x'] >= -0.01 and op['y'] >= -0.01 and (op['x'] + op['w'] <= w + 0.01) and (op['y'] + op['h'] <= h + 0.01), (cid, 'image outside layout', op)
    text = []
    for block in page.get_text('dict')['blocks']:
        if block['type'] == 0:
            for line in block['lines']:
                for span in line['spans']:
                    bb = fitz.Rect(span['bbox'])
                    assert bb.x0 >= -0.5 and bb.y0 >= -0.5 and (bb.x1 <= page.rect.width + 0.5) and (bb.y1 <= page.rect.height + 0.5), (cid, 'text outside page', span)
                    text.append({'text': span['text'], 'bbox_pdf_pt': list(bb), 'size_pt': span['size']})
    paper = fitz.open(f / 'paper_page.pdf')
    assert len(paper) == 1
    result = {'case_id': cid, 'integrity_status': 'VERIFIED', 'visual_quality_status': 'NOT_DETERMINED_BY_SCRIPT', 'final_accepted': False, 'independent_review': False, 'asset_count': len(assets), 'asset_file_and_pixel_hashes_verified': True,
              'every_scientific_image_pixel_payload_present_in_figure_pdf': True,
              'scientific_image_asset_count':len(pixels),'native_text_assets':native_text_assets,
              'rgba_assets_native_pdf_smask_verified':alpha_verified,
              'source_reference_sha256': sha(f / 'original_reference.png'), 'assets': assets, 'fonts': fonts, 'actual_pdf_size_mm': actual, 'declared_size_mm': [w, h], 'image_bounds_verified': True, 'text_bounds_verified': True, 'pdf_text_spans': text, 'paper_page_count': len(paper)}
    dump(f / 'integrity.json', result)
    dump(f / 'build_report.json', {'status': 'candidate_built', 'case_id': cid, 'exit_code': 0, 'integrity': result, 'figure_pdf': 'figure.pdf', 'paper_pdf': 'paper.pdf', 'options': json.loads((B / 'BUILD_OPTIONS.json').read_text(encoding='utf-8')) if (B / 'BUILD_OPTIONS.json').exists() else {}, 'scientific_quality_pass': False, 'independent_quality_review': False})
    return result

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ids', nargs='*')
    a = ap.parse_args()
    ids = a.ids or [c['id'] for c in json.loads((B / 'case_definitions.json').read_text(encoding='utf-8'))]
    results = [check(cid) for cid in ids]
    outputs = ['figure.tex', 'figure.pdf', 'figure.svg', 'figure_live_text.svg', 'figure.png', 'figure_300dpi.png', 'figure_grayscale.png', 'comparison.png', 'original_at_same_width.png', 'caption.tex', 'body.tex', 'paper_page.tex', 'paper_page.pdf', 'paper.pdf', 'paper_page.png', 'build_report.json', 'sources.json', 'asset_trace.json', 'extraction_recipe.json', 'layout.json', 'scientific_brief.md', 'integrity.json', 'comparison_preview.png']
    manifest = {'status': 'CANDIDATE_REBUILT_INTEGRITY_VERIFIED', 'workflow_frozen': False, 'final_accepted_count': 0, 'independent_review': False, 'case_count': len(results), 'asset_count': sum((r['asset_count'] for r in results)), 'source_pdf_read_by_build': False, 'network_required': False, 'entrypoint': 'python rebuild.py --output NEWDIR [--cases V01 V02] [--engine PATH] [--tex-env JSON] [--font-profile PROFILE] [--paper-fonts TEX]', 'code_and_definition_inputs': {n: sha(B / n) for n in ['build.py', 'finalize.py', 'render_checks.py', 'audit.py', 'rebuild.py', 'paper_fonts.tex', 'default_paper_fonts.tex', 'figure_typography.tex', 'case_definitions.json', 'case_text.json']}, 'cases': [{'id': r['case_id'], 'integrity_status': r['integrity_status'], 'visual_quality_status': r['visual_quality_status'], 'outputs': {n: sha(B / 'cases' / r['case_id'] / n) for n in outputs}} for r in results]}
    dump(B / 'BUILD_MANIFEST.json', manifest)
    print('Candidate integrity verified:', len(results), 'cases,', manifest['asset_count'], 'assets; visual acceptance remains pending')
if __name__ == '__main__':
    main()
