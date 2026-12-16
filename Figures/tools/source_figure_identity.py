"""Resolve a complete source figure by pinned PDF identity and local numbering.

Canonical reading-item IDs describe scientific objects, not a universal numbering
scheme across paper versions. This module checks authored mappings and reading
evidence; it does not infer visual equivalence from a figure number or filename.
"""
from __future__ import annotations
import hashlib,json,re
from pathlib import Path,PurePosixPath,PureWindowsPath

MAP_SCHEMA='1.5-source-figure-identity-map-1'
RESOLUTION_SCHEMA='1.5-source-figure-resolution-1'
FIGURE_ID=re.compile(r'(?:[A-Z]*F\d+|F[A-Z]+\d+|SuppF\d+|S\d+)')


class SourceIdentityError(ValueError):
    pass


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def source_figure_ids(label):
    text=str(label).strip()
    if FIGURE_ID.fullmatch(text):return [text]
    m=re.fullmatch(r'(\d+)[–-](\d+) \(complete [a-z-]+ comparison\)',text)
    if m:
        first,last=map(int,m.groups())
        if 1<=first<=last and last-first<100:return [f'F{i}' for i in range(first,last+1)]
    m=re.fullmatch(r'SuppFigure\s+(\d+)',text)
    if m:return ['SuppF'+m[1]]
    m=re.fullmatch(r'(?:Figure\s+)?(\d+)',text)
    if m:return ['F'+m[1]]
    raise SourceIdentityError('Use a complete original figure identity, without a panel suffix: '+text)


def safe_file(root,relative):
    if not isinstance(relative,str) or not relative or '\\' in relative:
        raise SourceIdentityError('Source evidence path must use relative POSIX spelling')
    p=PurePosixPath(relative);w=PureWindowsPath(relative)
    if p.is_absolute() or w.drive or '..' in p.parts or p.as_posix()!=relative:
        raise SourceIdentityError('Unsafe source evidence path: '+relative)
    target=root/p;current=target
    while current!=root:
        if current.is_symlink():raise SourceIdentityError('Symbolic-link source evidence: '+relative)
        current=current.parent
    if not target.is_file() or not target.resolve().is_relative_to(root):
        raise SourceIdentityError('Missing source evidence: '+relative)
    return target


def reference(root,path):return {'path':path.relative_to(root).as_posix(),'sha256':sha(path)}


def visual_events(report):
    events={}
    def walk(value):
        if isinstance(value,dict):
            for key,child in value.items():
                if key=='visual_events' and isinstance(child,list):
                    events.update({e.get('event_id'):e for e in child if isinstance(e,dict)})
                else:walk(child)
        elif isinstance(value,list):
            for child in value:walk(child)
    walk(report);return events


def read_complete_record(root,path,paper_id=None):
    try:report=json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError) as exc:raise SourceIdentityError('Unreadable reading record: '+str(exc)) from exc
    if not isinstance(report,dict) or report.get('status')!='FULL_PAPER_ANALYZED':
        raise SourceIdentityError('Source version does not have a complete paper-reading record')
    if paper_id and report.get('paper_id')!=paper_id:raise SourceIdentityError('Reading record belongs to a different paper')
    pages=report.get('source',{}).get('pdf_pages')
    if (not isinstance(pages,int) or isinstance(pages,bool) or pages<1
        or set(report.get('text_read_pages_1based',[]))!=set(range(1,pages+1))):
        raise SourceIdentityError('Source-version full-text reading coverage is incomplete')
    md_name=report.get('analysis_file','analysis.md')
    if not isinstance(md_name,str) or Path(md_name).is_absolute() or '..' in Path(md_name).parts:
        raise SourceIdentityError('Unsafe analysis text path')
    md=safe_file(root,(path.parent/md_name).relative_to(root).as_posix())
    if sha(md)!=report.get('analysis_sha256'):raise SourceIdentityError('Source-version analysis text hash mismatch')
    items=report.get('items',[]);inventory=report.get('confirmed_inventory',{})
    if (not isinstance(items,list) or inventory.get('total_items')!=len(items)
        or inventory.get('checked_against_full_text_and_pages') is not True):
        raise SourceIdentityError('Source-version whole-paper inventory is incomplete')
    by_id={x.get('item_id'):x for x in items if isinstance(x,dict)}
    if len(by_id)!=len(items):raise SourceIdentityError('Source-version item identities are duplicated or invalid')
    events=visual_events(report)
    for item in items:
        event=events.get(item.get('actual_view_event'),{})
        if (not event.get('actual_display_confirmed_by') or not event.get('source_pdf_sha256')
            or event.get('pdf_page_1based')!=item.get('pdf_page_1based')):
            raise SourceIdentityError('Source-version item lacks its actual view event: '+str(item.get('item_id')))
    return report,by_id,events


def resolve(root,main_analysis_path,source_pdf_sha256,source_figure_label):
    root=Path(root).resolve();main_path=safe_file(root,main_analysis_path)
    primary,primary_items,primary_events=read_complete_record(root,main_path)
    pid=primary.get('paper_id')
    if not isinstance(source_pdf_sha256,str) or not re.fullmatch('[0-9a-f]{64}',source_pdf_sha256):
        raise SourceIdentityError('Pinned source PDF SHA-256 is missing')
    local_ids=source_figure_ids(source_figure_label)
    mapping_path=main_path.parent/'source_figure_identity_map.json';mapping=None;mapping_ref=None
    if mapping_path.exists():
        mapping_path=safe_file(root,mapping_path.relative_to(root).as_posix())
        mapping=json.loads(mapping_path.read_text(encoding='utf-8'));mapping_ref=reference(root,mapping_path)
        if (not isinstance(mapping,dict) or mapping.get('schema_version')!=MAP_SCHEMA
            or mapping.get('paper_id')!=pid or not mapping.get('basis')
            or mapping.get('analysis_sha256')!=primary.get('analysis_sha256')):
            raise SourceIdentityError('Source-figure identity map is invalid or does not bind the current primary analysis')
    records={main_path:(primary,primary_items,primary_events)};occurrences=[];canonical=[];keys=[];reading_refs={}
    for local in local_ids:
        matches=[x for x in (mapping or {}).get('source_figure_mappings',[])
                 if isinstance(x,dict) and x.get('source_pdf_sha256')==source_pdf_sha256 and x.get('source_label')==local]
        if len(matches)>1:raise SourceIdentityError('Ambiguous source figure mapping: '+local)
        if matches:
            entry=matches[0];namespace=entry.get('canonical_namespace','')
            if not isinstance(namespace,str) or (namespace and not re.fullmatch(r'[A-Za-z0-9_.-]+',namespace)):
                raise SourceIdentityError('Invalid canonical figure namespace')
            selected_name=entry.get('analysis_json',main_path.name)
            if not isinstance(selected_name,str) or Path(selected_name).name!=selected_name:
                raise SourceIdentityError('Version reading record must be a filename beside the primary record')
            selected=safe_file(root,(main_path.parent/selected_name).relative_to(root).as_posix())
            if selected!=main_path and not namespace:
                raise SourceIdentityError('A distinct version reading record needs an explicit canonical namespace')
            if not entry.get('identity_relation'):raise SourceIdentityError('Missing authored identity relation')
            target_ids=entry.get('canonical_item_ids') or [entry.get('canonical_item_id')]
        elif source_pdf_sha256==primary.get('source',{}).get('pdf_sha256'):
            entry={};namespace='';selected=main_path;target_ids=[local]
        else:
            raise SourceIdentityError('A different source PDF requires an explicit figure identity mapping: '+local)
        if selected not in records:records[selected]=read_complete_record(root,selected,pid)
        report,items,events=records[selected]
        # Cross-version equivalence checks may have been performed after the
        # whole-paper analysis. Their new actual-view events belong to the map,
        # not to a rewritten historical reading record.
        native_events=dict(events)
        for event_id,event in visual_events(mapping or {}).items():
            if event_id in native_events and native_events[event_id]!=event:
                raise SourceIdentityError('Conflicting actual-view event identity in source map: '+str(event_id))
            native_events[event_id]=event
        if (not isinstance(target_ids,list) or not target_ids
            or any(not isinstance(x,str) or not FIGURE_ID.fullmatch(x) for x in target_ids)
            or len(target_ids)!=len(set(target_ids))):
            raise SourceIdentityError('Mapped canonical IDs must identify complete figures, without panel suffixes')
        for target in target_ids:
            if target not in items or items[target].get('kind')!='figure':
                raise SourceIdentityError('Mapped complete figure is absent from the selected reading inventory: '+target)
        source_page=entry.get('pdf_page_1based')
        if not entry:
            source_page=items[target_ids[0]].get('pdf_page_1based')
            source_event=events.get(items[target_ids[0]].get('actual_view_event'),{})
        elif entry.get('actual_view_event'):
            source_event=native_events.get(entry['actual_view_event'],{})
        else:
            candidates=[e for e in native_events.values() if e.get('source_pdf_sha256')==source_pdf_sha256
                        and e.get('pdf_page_1based')==source_page and e.get('actual_display_confirmed_by')]
            source_event=candidates[0] if candidates else {}
        if (source_event.get('source_pdf_sha256')!=source_pdf_sha256
            or source_event.get('pdf_page_1based')!=source_page
            or not source_event.get('actual_display_confirmed_by')):
            raise SourceIdentityError('Fixed source figure has no matching actual source-page view: '+local)
        selected_ref=reference(root,selected);reading_refs[selected_ref['path']]=selected_ref
        object_keys=['/'.join([pid,*([namespace] if namespace else []),target]) for target in target_ids]
        occurrences.append({'source_local_item_id':local,'source_id':entry.get('source_id',report.get('source',{}).get('source_id','main')),
            'source_pdf_sha256':source_pdf_sha256,'source_pdf_page_1based':source_page,
            'actual_source_view_event':source_event.get('event_id'),'canonical_item_ids':target_ids,
            'canonical_namespace':namespace,'scientific_object_keys':object_keys,'source_reading_record':selected_ref,
            'identity_relation':entry.get('identity_relation','Same pinned primary PDF and complete figure ID')})
        canonical.extend(target_ids);keys.extend(object_keys)
    if len(keys)!=len(set(keys)):raise SourceIdentityError('Source group repeats one canonical scientific figure')
    return {'schema_version':RESOLUTION_SCHEMA,'status':'RESOLVED','paper_id':pid,
        'source_pdf_sha256':source_pdf_sha256,'source_local_figure':str(source_figure_label),
        'source_local_item_ids':local_ids,'canonical_item_ids':canonical,'scientific_object_keys':keys,
        'source_mapping':mapping_ref,'source_reading_records':list(reading_refs.values()),'occurrences':occurrences,
        'quality_approval':False,'public_paper_count_increment':0}
