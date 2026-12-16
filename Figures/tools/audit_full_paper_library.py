#!/usr/bin/env python3
"""Check paper-reading provenance without creating or inferring reading events.

Public-only mode verifies recorded hashes, coverage, inventory, event links,
version-scoped material decisions and bibliographic uniqueness. With --project-root,
source PDFs and extant render files are also content-hash checked. Missing legacy
render caches are reported, never relabeled as freshly viewed pixels.
"""
from pathlib import Path
import argparse,collections,hashlib,json,re,datetime,sys

def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def walk(o,path='',inherited=None):
 if isinstance(o,dict):
  yield path,o,inherited
  h=next((o[k] for k in ['pdf_sha256','source_pdf_sha256','source_sha256','reading_pdf_sha256'] if isinstance(o.get(k),str)),inherited)
  for k,v in o.items():yield from walk(v,path+'/'+k,h)
 elif isinstance(o,list):
  for i,v in enumerate(o):yield from walk(v,path+f'/{i}',inherited)
def rebased(p,project):
 if not p or not project:return None
 q=Path(p)
 if q.is_absolute():
  if q.exists():return q
  parts=q.parts
  for tag in ['v15_work','v14_work','v13_work','v12_work','v11_work','v10_work','v15']:
   if tag in parts:return project/Path(*parts[parts.index(tag):])
  return q
 return project/q

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--library',type=Path,default=Path(__file__).resolve().parents[1]/'research/full_paper_library');ap.add_argument('--project-root',type=Path);ap.add_argument('--output',type=Path);a=ap.parse_args();lib=a.library.resolve();project=a.project_root.resolve() if a.project_root else None
 cat=json.loads((lib/'catalogue.json').read_text());scope=json.loads((lib/'formal_material_scope.json').read_text())['papers'];reg=json.loads((lib/'source_registry.json').read_text())['papers'];failures=[];paper_reports=[];source_cache={};render_cache={};seenkeys={};seenprimary={};missing_render=[]
 def fail(pid,msg):failures.append({'paper_id':pid,'issue':msg})
 for row in cat['papers']:
  pid=row['paper_id'];sc=scope.get(pid,{});eligible=row.get('strict_core_eligible') is True;report={'paper_id':pid,'title':row['title'],'strict_core_eligible':eligible,'reading_status':row['reading_status'],'formal_materials_status':sc.get('material_status'),'checks':{},'source_reads':[],'legacy_render_cache_absent':[]};paper_reports.append(report)
  for key in row.get('dedup_keys',[]):
   k=key.lower()
   if k in seenkeys and seenkeys[k]!=pid:fail(pid,'Bibliographic duplicate '+k+' with '+seenkeys[k])
   seenkeys[k]=pid
  if not eligible:
   if not sc.get('basis'):fail(pid,'Excluded paper has no specific reason')
   report['exclusion_reason']=sc.get('basis');continue
  f=lib/'papers'/pid/'analysis.json';d=json.loads(f.read_text());md=f.parent/'analysis.md';body=md.read_text();report['analysis_record_sha256']=sha(f);report['analysis_sha256']=sha(md)
  # A reader may keep complete supplementary coverage in a named JSON sidecar.
  # Expand that existing record in memory; never create or rewrite reading events.
  evidence=dict(d);linked=d.get('supplementary_reading')
  if isinstance(linked,str):
   sidecar=(f.parent/linked).resolve()
   if not sidecar.is_relative_to(f.parent.resolve()) or not sidecar.is_file():
    fail(pid,'Named supplementary reading record unavailable '+linked)
   else:
    sd=json.loads(sidecar.read_text());sh=sha(sidecar)
    evidence['_linked_reading_records']={linked:sd}
    report['linked_reading_records']=[{'file':str(sidecar.relative_to(lib)),'sha256':sh,'pdf_sha256':sd.get('pdf_sha256'),'status':sd.get('status')}]
    if not sd.get('reviewer'):fail(pid,'Supplementary reading sidecar has no named reviewer')
  if d.get('status')!='FULL_PAPER_ANALYZED':fail(pid,'Eligible paper is not FULL_PAPER_ANALYZED')
  if sha(md)!=d.get('analysis_sha256'):fail(pid,'Analysis Markdown SHA mismatch')
  if sha(f)!=sc.get('analysis_record_sha256'):fail(pid,'Material-scope decision is not bound to current analysis record')
  if len(body)<600:fail(pid,'Analysis body too short to support complete reading')
  ch=d.get('checks',{});text_flags=[v for k,v in ch.items() if k in ['complete_text_read','all_pages_actually_read','all_source_pages_read'] or re.fullmatch(r'all_\d+_pages_actually_read',k)];visual_flags=[ch[k] for k in ['every_figure_and_table_actually_displayed','all_items_actually_displayed','all_confirmed_items_actually_displayed','all_numbered_figures_and_tables_actually_displayed'] if k in ch]
  if any(v is False for v in text_flags):fail(pid,'Reader explicitly marked incomplete text coverage')
  if any(v is False for v in visual_flags):fail(pid,'Reader explicitly marked incomplete scientific-object visual coverage')
  mainhash=d['source'].get('pdf_sha256');pages=d['source'].get('pdf_pages');read=d.get('text_read_pages_1based');text_ok=(any(v is True for v in text_flags) or bool(d.get('reviewer') and read==list(range(1,pages+1))));vis_ok=any(v is True for v in visual_flags)
  # Legacy records assert reading with page lists and per-object display events,
  # rather than a redundant combined boolean. Validate those assertions below.
  if not text_ok:fail(pid,'No complete per-page reading assertion tied to a named reviewer')
  if not pages or read!=list(range(1,pages+1)):fail(pid,'Primary full-page text coverage mismatch')
  if mainhash in seenprimary:fail(pid,'Identical primary source PDF also counted under '+seenprimary[mainhash])
  seenprimary[mainhash]=pid
  sources={s['pdf_sha256']:s for s in reg.get(pid,[]) if s.get('pdf_sha256')};sids={}
  for path,node,inh in walk(evidence):
   h=node.get('pdf_sha256') or node.get('source_pdf_sha256') or node.get('source_sha256') or node.get('reading_pdf_sha256')
   if h and node.get('source_id'):sids[node['source_id']]=h
  sids.setdefault('main',mainhash)
  coverage={mainhash:read};coverage_basis={mainhash:'analysis.text_read_pages_1based'}
  events={};events_by_page=collections.defaultdict(list);items=[];auxfiles=[]
  for path,node,inh in walk(evidence,inherited=mainhash):
   h=node.get('pdf_sha256') or node.get('source_pdf_sha256') or node.get('source_sha256') or node.get('reading_pdf_sha256') or sids.get(node.get('source_id')) or inh
   rr=node.get('text_read_pages_1based') or (node.get('pages_1based') if '/text_read_coverage/' in path else None)
   if isinstance(rr,list) and rr and h in sources:
    coverage[h]=sorted(set(coverage.get(h,[])+rr));coverage_basis[h]=path
   if 'render_sha256' in node and (node.get('actual_display_confirmed_by') or node.get('complete_display_success') or node.get('actual_display')):
    # A nested event inherits its supplementary document source; source_id wins.
    h=node.get('source_pdf_sha256') or sids.get(node.get('source_id')) or inh or mainhash
    n=node.get('pdf_page_1based') or node.get('page');key=node.get('event_id') or (h,n,node['render_sha256'])
    if h not in sources:fail(pid,'Actual visual event source SHA absent in registry '+str(h))
    if key in events and events[key]!=(node,h):fail(pid,'Conflicting duplicate actual-view event '+str(key))
    events[key]=(node,h);events_by_page[(h,n)].append(key)
   if 'item_id' in node and ('kind' in node or 'pdf_page_1based' in node or 'page' in node) and '/source_occurrences/' not in path:
    items.append((path,node,h))
  for h,rr in coverage.items():
   if h not in sources:fail(pid,'Read source SHA absent in registry '+h);continue
   s=sources[h];np=s.get('pdf_pages');ok=rr==list(range(1,np+1)) if isinstance(np,int) else False
   linked_path=s.get('reading_record_path_relative_to_library');linked_hash=s.get('reading_record_sha256')
   if linked_path and linked_hash:
    linked_file=(lib/linked_path).resolve()
    if not linked_file.is_relative_to(lib) or not linked_file.is_file():fail(pid,'Registry-bound reading sidecar missing '+linked_path)
    elif sha(linked_file)!=linked_hash:fail(pid,'Registry-bound reading sidecar SHA mismatch '+linked_path)
   # A formal version can be read through a complete text diff plus explicit extra pages.
   report['source_reads'].append({'pdf_sha256':h,'pdf_pages':np,'read_pages':rr,'complete':ok,'basis':coverage_basis[h]})
   if not ok:fail(pid,'Supplement/secondary-source full text coverage incomplete '+h)
   if project:
    src=rebased(s.get('source_path_relative_to_project'),project)
    if not src or not src.is_file():fail(pid,'Source PDF unavailable '+str(src));continue
    if str(src) not in source_cache:source_cache[str(src)]=sha(src)
    if source_cache[str(src)]!=h:fail(pid,'Source PDF SHA mismatch '+str(src))
  unknown_item_events=[];itemkeys=set();object_count=0
  for path,i,h in items:
   n=i.get('pdf_page_1based') or i.get('page');sid=sids.get(i.get('source_id'));h=sid or h or mainhash;ns=n if isinstance(n,list) else [n];key=(h,i['item_id'],tuple(ns))
   if key in itemkeys:continue
   itemkeys.add(key);object_count+=1
   event=i.get('actual_view_event');eventlist=event if isinstance(event,list) else [event] if event else []
   if eventlist and not all(e in events for e in eventlist):unknown_item_events.append((i['item_id'],eventlist))
   elif not eventlist and not all(events_by_page.get((h,nn)) for nn in ns):
    # Some legacy supplementary records use confirmed displayed pages as coverage.
    parent_path=path.rsplit('/items/',1)[0];parent=next((node for pp,node,_ in walk(evidence) if pp==parent_path),{})
    shown=parent.get('actually_displayed_pages_1based',[])
    if not all(nn in shown for nn in ns):unknown_item_events.append((i['item_id'],'no matched page event'))
   heading=i.get('analysis_heading')
   # Nested supplementary analyses may be in a linked Markdown/JSON record.
   if path.startswith('/items/') and i['item_id'] not in body and (not heading or heading not in body):fail(pid,'Main item analysis marker absent: '+i['item_id'])
  if unknown_item_events:report['unresolved_item_event_links']=unknown_item_events
  if not visual_flags:vis_ok=bool(events) and not unknown_item_events
  for key,(ev,h) in events.items():
   vpath=ev.get('private_render_path');q=rebased(vpath,project)
   if project and q and q.is_file():
    if str(q) not in render_cache:render_cache[str(q)]=sha(q)
    if render_cache[str(q)]!=ev['render_sha256']:fail(pid,'Extant render SHA mismatch '+str(q))
   elif project:
    e={'event_id':str(key),'source_pdf_sha256':h,'pdf_page_1based':ev.get('pdf_page_1based'),'render_dpi':ev.get('render_dpi'),'render_sha256':ev.get('render_sha256'),'recorded_path':vpath,'scope':ev.get('display_scope'),'reason':'Original historical display record retained; raster cache absent. No new viewing is inferred.'};report['legacy_render_cache_absent'].append(e);missing_render.append({'paper_id':pid,**e})
  extra=d.get('additional_evidence',[]);extra=[extra] if isinstance(extra,dict) else extra;extra=extra+d.get('historical_reading_records',[])
  for e in extra:
   name=e.get('file') or e.get('path') or e.get('video_review');expected=e.get('sha256')
   if name and expected:
    x=f.parent/name
    if not x.exists():x=rebased(name,project)
    if not x or not x.is_file():fail(pid,'Additional evidence file missing '+name)
    elif sha(x)!=expected:fail(pid,'Additional evidence SHA mismatch '+name)
  for path,node,inh in walk(evidence):
   for pathkey,hashkey in [('private_original_path','original_file_sha256'),('reading_record','reading_record_sha256'),('analysis_file','analysis_sha256')]:
    name=node.get(pathkey);expected=node.get(hashkey)
    if not isinstance(name,str) or not isinstance(expected,str):continue
    x=f.parent/name
    if not x.is_file():x=rebased(name,project)
    if project and (not x or not x.is_file()):fail(pid,'Bound supplementary original/subrecord missing '+name)
    elif x and x.is_file() and sha(x)!=expected:fail(pid,'Bound supplementary original/subrecord SHA mismatch '+name)
  inv=d.get('confirmed_inventory',{}).get('total_items')
  if inv is not None and inv!=len(d.get('items',[])):fail(pid,'Primary inventory count differs from actual item list')
  if not events:fail(pid,'No actual visual events')
  if d.get('reproduction_count_contribution')!=0:fail(pid,'Reading record improperly contributes to reproduction count')
  report['checks']={'main_text_all_pages':read==list(range(1,pages+1)),'main_markdown_hash_matches':sha(md)==d.get('analysis_sha256'),'recorded_complete_visual_check':vis_ok is True,'primary_inventory_count':len(d.get('items',[])),'scientific_object_records_with_supplement':object_count,'visual_event_records':len(events),'unresolved_item_event_links':len(unknown_item_events),'formal_scope_explicit':bool(sc.get('basis') or sc.get('reader_scope_fields'))}
 # Unresolved event links are actionable schema/coverage gaps, not silently waived.
 for r in paper_reports:
  if r.get('unresolved_item_event_links'):fail(r['paper_id'],'Unresolved scientific object to actual-view evidence mapping')
 eligible=[r for r in paper_reports if r['strict_core_eligible']]
 report={'schema_version':'1','generated_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'audit_type':'provenance_and_complete_reading_record_integrity_not_new_reading','scope':'Complete selected paper versions and formal textual appendices/supplements; explicitly declared scientific objects and media coverage. Not every later version, all linked repositories, all raw data or all video frames.','author_fidelity':'Internal source integrity checks support faithful execution of author-approved claims; they do not automatically adjudicate or rewrite those claims.','registered_papers':len(cat['papers']),'strict_core_candidates':len(eligible),'strict_core_verified':len(eligible) if not failures else None,'excluded_papers':[r['paper_id'] for r in paper_reports if not r['strict_core_eligible']],'primary_source_pages':sum(len(json.loads((lib/'papers'/r['paper_id']/'analysis.json').read_text())['text_read_pages_1based']) for r in eligible),'primary_scientific_object_records':sum(r['checks'].get('primary_inventory_count',0) for r in eligible),'visual_event_records':sum(r['checks'].get('visual_event_records',0) for r in eligible),'source_files_hash_checked':len(source_cache),'extant_render_files_hash_checked':len(render_cache),'historical_render_caches_absent':len(missing_render),'failures':failures,'papers':paper_reports}
 if a.output:a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in report.items() if k not in ['papers','scope','author_fidelity','audit_type']},ensure_ascii=False,indent=2));return 1 if failures else 0
if __name__=='__main__':sys.exit(main())
