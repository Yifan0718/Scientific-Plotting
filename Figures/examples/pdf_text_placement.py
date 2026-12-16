"""Verify an entire figure occurs unscaled in the actual manuscript PDF."""
from __future__ import annotations

def extract_pdf_glyphs(page):
    """Read actual PDF drawing glyphs, without heuristic line/word grouping."""
    result=[]
    for trace in page.get_texttrace():
        if trace.get('type')==3 or trace.get('opacity',1)<=0:
            continue
        for code,glyph_index,origin,bbox in trace['chars']:
            char=chr(code) if 0<=code<=0x10ffff else '\ufffd'
            if char.isspace():
                continue  # There is no drawn ink to verify for whitespace.
            result.append({'text':char,'unicode':code,'font':trace['font'],
                           'glyph_index':glyph_index,'size_pdf_bp':trace['size'],
                           'origin_pdf_bp':list(origin),'bbox_pdf_bp':list(bbox),
                           'direction':list(trace.get('dir',(1,0)))})
    return result


def verify_native_placement(figure_report,paper_report,tolerance_bp=0.12):
    """Prefer actual glyph identity/geometry; retain a legacy span-only route."""
    if ('glyphs' not in figure_report['pages'][0]
            or any('glyphs' not in page for page in paper_report['pages'])):
        report=_verify_span_placement(figure_report,paper_report,tolerance_bp)
        report['verification_basis']='legacy span grouping; rebuild for glyph-level proof'
        return report
    reference=figure_report['pages'][0]['glyphs']
    if not reference:
        return {'status':'FAIL','reason':'No auditable visible PDF glyphs'}
    first=reference[0]
    def identity(a,b):
        return (a['text']==b['text'] and a['font']==b['font']
                and abs(a['size_pdf_bp']-b['size_pdf_bp'])<0.02
                and max(abs(x-y) for x,y in zip(a['direction'],b['direction']))<1e-5)
    best={'status':'FAIL','matched_glyphs':0,'expected_glyphs':len(reference),
          'verification_basis':'actual PDF texttrace glyphs; Unicode, font, size, origin and bbox'}
    for page in paper_report['pages']:
        index={}
        for i,glyph in enumerate(page['glyphs']):
            index.setdefault((glyph['text'],glyph['font']),[]).append((i,glyph))
        anchors=[g for _,g in index.get((first['text'],first['font']),[]) if identity(first,g)]
        for anchor in anchors:
            dx=anchor['origin_pdf_bp'][0]-first['origin_pdf_bp'][0]
            dy=anchor['origin_pdf_bp'][1]-first['origin_pdf_bp'][1]
            matched=0;missing=[];used=set();max_error=0
            for ref in reference:
                box=[v+(dx if i%2==0 else dy) for i,v in enumerate(ref['bbox_pdf_bp'])]
                origin=[ref['origin_pdf_bp'][0]+dx,ref['origin_pdf_bp'][1]+dy]
                choices=[]
                for i,g in index.get((ref['text'],ref['font']),[]):
                    if i in used or not identity(ref,g):continue
                    error=max(*(abs(x-y) for x,y in zip(box,g['bbox_pdf_bp'])),
                              *(abs(x-y) for x,y in zip(origin,g['origin_pdf_bp'])))
                    if error<=tolerance_bp:choices.append((error,i))
                if choices:
                    error,i=min(choices);matched+=1;used.add(i);max_error=max(max_error,error)
                else:
                    missing.append({'text':ref['text'],'font':ref['font'],
                                    'size_pdf_bp':ref['size_pdf_bp'],
                                    'expected_origin_pdf_bp':origin})
            if matched>best['matched_glyphs']:
                best={'status':'PASS' if matched==len(reference) else 'FAIL','page':page['page'],
                      'matched_glyphs':matched,'expected_glyphs':len(reference),
                      'translation_pdf_bp':[dx,dy],'tolerance_pdf_bp':tolerance_bp,
                      'maximum_coordinate_error_pdf_bp':max_error,'missing':missing,
                      'verification_basis':'actual PDF texttrace glyphs; Unicode, font, size, origin and bbox'}
            if best['status']=='PASS':return best
    return best


def _verify_span_placement(figure_report,paper_report,tolerance_bp=0.12):
    """Locate every figure text span at one common translation in the manuscript.

    A successful TeX exit can still lose a full-width box through an output-routine
    conflict. Check the actual PDF, including the unscaled positions and sizes.
    """
    reference=[s for s in figure_report['pages'][0]['spans'] if s['text'].strip()]
    if not reference:return {'status':'FAIL','reason':'No auditable figure text spans'}
    first=reference[0]
    def same(a,b):
        return a['text']==b['text'] and a['font']==b['font'] and abs(a['size_pdf_bp']-b['size_pdf_bp'])<0.02
    best={'status':'FAIL','matched_spans':0,'expected_spans':len(reference)}
    for page in paper_report['pages']:
        for anchor in page['spans']:
            if not same(first,anchor):continue
            dx=anchor['bbox_pdf_bp'][0]-first['bbox_pdf_bp'][0]
            dy=anchor['bbox_pdf_bp'][1]-first['bbox_pdf_bp'][1]
            matched=0;missing=[];used=set()
            for ref in reference:
                shifted=[v+(dx if i%2==0 else dy) for i,v in enumerate(ref['bbox_pdf_bp'])]
                choices=[i for i,s in enumerate(page['spans']) if i not in used and same(ref,s)
                         and max(abs(a-b) for a,b in zip(shifted,s['bbox_pdf_bp']))<=tolerance_bp]
                if choices:matched+=1;used.add(choices[0])
                else:missing.append({'text':ref['text'],'font':ref['font'],'size_pdf_bp':ref['size_pdf_bp']})
            if matched>best['matched_spans']:
                best={'status':'PASS' if matched==len(reference) else 'FAIL','page':page['page'],
                      'matched_spans':matched,'expected_spans':len(reference),
                      'translation_pdf_bp':[dx,dy],'tolerance_pdf_bp':tolerance_bp,'missing':missing}
            if best['status']=='PASS':return best
    return best

