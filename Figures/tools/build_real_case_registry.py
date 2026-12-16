#!/usr/bin/env python3
"""Index real-paper WHOLE-figure inputs without granting quality approval."""
from __future__ import annotations
import argparse,hashlib,json,re
from pathlib import Path
from source_figure_identity import resolve as resolve_source_figure,source_figure_ids,SourceIdentityError
from case_selection import load as load_final_selection,RELATIVE_PATH as SELECTION_PATH


def read(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def original_ids(label):
    return source_figure_ids(label)


def build(root):
    suite=root/'examples/real_paper_reproductions'
    catalogue=read(root/'research/full_paper_library/catalogue.json')
    by_sha={}
    def register(digest,pid):
        if not digest:return
        if digest in by_sha and by_sha[digest]!=pid:raise ValueError('Same source PDF assigned to different papers')
        by_sha[digest]=pid
    for paper in catalogue['papers']:
        for source in paper['source_records']:register(source.get('pdf_sha256'),paper['paper_id'])
    for path in (root/'research/full_paper_library/papers').glob('*/analysis.json'):
        report=read(path);register(report.get('source',{}).get('pdf_sha256'),report['paper_id'])
    classifications={c['case_id']:c for c in read(suite/'STYLE_CLASSIFICATION.json')['cases']}
    rows=[];units={};ids=set()
    groups=[('methods',(suite/'methods').glob('M*/sources.json')),
            ('quantitative',(suite/'quantitative').glob('Q*/sources.json')),
            ('qualitative',(suite/'qualitative/cases').glob('V*/sources.json'))]
    for family,paths in groups:
        for path in sorted(paths):
            src=read(path);directory=path.parent;cid=directory.name.split('_')[0]
            if cid in ids:raise ValueError('Duplicate case ID '+cid)
            ids.add(cid)
            digest=src.get('pdf_sha256',src.get('source_pdf_sha256'));pid=by_sha.get(digest)
            if pid is None:raise ValueError(cid+': source PDF has no canonical paper identity')
            original=src.get('original_figure',src.get('figure_number'));local_ids=original_ids(original)
            paper=src.get('paper',{})
            classification=classifications.get(cid,{})
            report_path=root/'research/full_paper_library/papers'/pid/'analysis.json'
            try:
                identity=resolve_source_figure(root,report_path.relative_to(root).as_posix(),digest,original)
            except (SourceIdentityError,OSError,ValueError) as exc:
                # A development registry may enumerate an unfinished candidate,
                # but it must never invent cross-version identity or final credit.
                identity={'status':'UNRESOLVED','paper_id':pid,'source_pdf_sha256':digest,
                          'source_local_figure':str(original),'source_local_item_ids':local_ids,
                          'canonical_item_ids':[],'scientific_object_keys':[],
                          'source_reading_records':[],'reason':str(exc),'quality_approval':False}
            source_ids=identity['canonical_item_ids']
            for unit in identity['scientific_object_keys']:
                if unit in units:raise ValueError(cid+': original scientific figure already used by '+units[unit])
                units[unit]=cid
            source_reading=identity.get('source_reading_records',[])
            selected_report=source_reading[0]['path'] if len(source_reading)==1 else report_path.relative_to(root).as_posix()
            row={'case_id':cid,'family':family,'directory':directory.relative_to(suite).as_posix(),
                 'paper_id':pid,'paper_title':src.get('paper_title',paper.get('title')),
                 'paper_source_pdf_sha256':digest,'source_figure_label':original,
                 'source_local_figure':('Figure '+local_ids[0][1:] if len(local_ids)==1 and re.fullmatch(r'F\d+',local_ids[0]) else str(original)),
                 'source_local_item_ids':local_ids,'source_item_ids':source_ids,
                 'scientific_object_keys':identity['scientific_object_keys'],
                 'source_identity_resolution':identity,'counting_unit':'one whole-figure reconstruction case',
                 'maximum_benchmark_credit':1 if identity['status']=='RESOLVED' else 0,
                 'source_reference':{'path':path.relative_to(root).as_posix(),'sha256':sha(path)},
                 'full_reading_record_path':selected_report,
                 'canonical_paper_reading_record_path':report_path.relative_to(root).as_posix(),
                 'source_url':src.get('pdf_url',src.get('source_pdf_url',paper.get('url'))),
                 'native_figure_pdf':(directory/'figure.pdf').relative_to(root).as_posix(),
                 'native_manuscript_pdf':(directory/'paper.pdf').relative_to(root).as_posix(),
                 'caption_tex':(directory/'caption.tex').relative_to(root).as_posix(),
                 'body_tex':(directory/'body.tex').relative_to(root).as_posix(),
                 'author_style_classification':classification.get('strict_visual_classification',src.get('style')),
                 'public_paper_library_credit':'counted once by canonical paper, independently of this case',
                 'quality_approval':'NOT_GRANTED_BY_REGISTRY'}
            if identity.get('occurrences'):
                source_id_values={x['source_id'] for x in identity['occurrences']}
                if len(source_id_values)==1:row['source_id']=next(iter(source_id_values))
            if len(local_ids)>1:row['group_policy']='All listed complete source figures are preserved; their group counts once and reserves every original against duplicate credit.'
            if cid in {'M03','M09'}:row['additional_style_variant']='style_variants/'+cid+'_object_action'
            rows.append(row)
    selection=load_final_selection(root,ids)
    selected=set(selection['selected_case_ids'])
    exclusions={x['case_id']:x for x in selection['excluded_candidates']}
    for row in rows:
        row['final_selection']=row['case_id'] in selected
        if not row['final_selection']:
            exclusion=exclusions[row['case_id']]
            if row['paper_id']!=exclusion['paper_id']:raise ValueError('Excluded candidate paper identity changed')
            row['maximum_benchmark_credit']=0
            row['final_exclusion_reason']=exclusion['reason']
    return {'schema_version':'1.5-whole-figure-case-registry-1',
            'purpose':'Source identities and conservative counting units; final approval is established only by the frozen benchmark evidence.',
            'registered_case_count':len(rows),'family_counts':{f:sum(r['family']==f for r in rows) for f,_ in groups},
            'distinct_source_paper_count':len({r['paper_id'] for r in rows}),
            'public_source_paper_count':len({r['paper_id'] for r in rows}),
            'resolved_source_identity_count':sum(r['source_identity_resolution']['status']=='RESOLVED' for r in rows),
            'unresolved_source_identity_case_ids':[r['case_id'] for r in rows if r['source_identity_resolution']['status']!='RESOLVED'],
            'final_selection':{'path':SELECTION_PATH,'sha256':sha(root/SELECTION_PATH)},
            'final_selected_case_count':len(selected),
            'final_selected_case_ids':sorted(selected),
            'final_family_counts':{f:sum(r['family']==f and r['final_selection'] for r in rows) for f,_ in groups},
            'unresolved_final_case_ids':[r['case_id'] for r in rows if r['final_selection'] and r['source_identity_resolution']['status']!='RESOLVED'],
            'variant_credit':0,'registry_grants_final_credit':False,'cases':rows}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1])
    p.add_argument('--require-resolved',action='store_true',help='Require resolved source identity for every selected final case; excluded historical candidates retain zero credit.')
    a=p.parse_args();root=a.root.resolve();data=build(root)
    if a.require_resolved and data['unresolved_final_case_ids']:
        p.error('Unresolved selected source figure identities: '+', '.join(data['unresolved_final_case_ids']))
    dest=root/'examples/real_paper_reproductions/CASE_REGISTRY.json'
    dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# 真实论文整图案例索引','',
           '这里登记原论文、完整图号、来源与源码。登记不授予质量通过；最终计数以同一冻结版本的构建与独立终验记录为准。字体、尺寸、风格变体不增加案例数。','',
           f"正式选集收录 {data['final_selected_case_count']} 个案例；其余两例保留为附加案例。具体选择见 [FINAL_SELECTION.json](FINAL_SELECTION.json)。",'',
           '| ID | 原论文 | 完整原图及科学对象 | 类型 | 最终选择 | 图件与图文 |','|---|---|---|---|---|---|']
    for row in data['cases']:
        d=row['directory'];title=row['paper_title'].replace('|','\\|')
        figure=', '.join(row['source_local_item_ids'])
        if row['source_identity_resolution']['status']!='RESOLVED':figure+='（来源版本身份待核）'
        elif row['source_item_ids']!=row['source_local_item_ids'] or any(x.get('canonical_namespace') for x in row['source_identity_resolution']['occurrences']):
            figure+=' → '+', '.join(row['scientific_object_keys'])
        selected_text='正式案例' if row['final_selection'] else '附加案例：'+row['final_exclusion_reason']
        lines.append(f"| {row['case_id']} | {title} | {figure} | {row['family']} | {selected_text} | [图]({d}/figure.pdf) · [整页]({d}/paper.pdf) · [来源]({d}/sources.json) · [图注]({d}/caption.tex) · [正文]({d}/body.tex) |")
    lines+=['','V03完整复现原论文F3–F8，合组保守计为一个案例，所有这些原图均不另行重复计数。','',
            'MAE（M03）与CLIP（M09）的对象动作版见`style_variants/`，与各自原版共享同一个科学案例。所有执行入口见本目录README和手册第18章。','']
    (dest.parent/'CASE_INDEX.md').write_text('\n'.join(lines),encoding='utf-8')
    print(json.dumps({k:data[k] for k in ('registered_case_count','family_counts','distinct_source_paper_count','public_source_paper_count','resolved_source_identity_count','unresolved_source_identity_case_ids','final_selected_case_count','final_family_counts','unresolved_final_case_ids','registry_grants_final_credit')},ensure_ascii=False,indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
