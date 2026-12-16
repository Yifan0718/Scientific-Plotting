"""Read the explicit final case selection without changing candidate history."""
from __future__ import annotations
import json,re
from pathlib import Path

SCHEMA='1.5-final-case-selection-1'
RELATIVE_PATH='examples/real_paper_reproductions/FINAL_SELECTION.json'


def validate_selection(value,available_case_ids=None):
    if not isinstance(value,dict) or value.get('schema_version')!=SCHEMA:
        raise ValueError('Unsupported final-case selection schema')
    if value.get('status')!='SELECTED_FOR_FINAL_VALIDATION' or not value.get('basis'):
        raise ValueError('Final-case selection needs an explicit decision and basis')
    selected=value.get('selected_case_ids');excluded=value.get('excluded_candidates')
    if (not isinstance(selected,list) or not selected
        or any(not isinstance(cid,str) or not re.fullmatch(r'[MQV]\d{2}',cid) for cid in selected)
        or selected!=sorted(set(selected))):
        raise ValueError('Final selection must contain distinct sorted complete case IDs')
    if not isinstance(excluded,list):raise ValueError('Excluded candidates must be a list')
    excluded_ids=[]
    for row in excluded:
        if (not isinstance(row,dict) or not re.fullmatch(r'[MQV]\d{2}',str(row.get('case_id','')))
            or row.get('final_selection') is not False or row.get('maximum_benchmark_credit')!=0
            or not row.get('paper_id') or not row.get('reason')):
            raise ValueError('Every excluded candidate needs its paper, reason and explicit zero credit')
        excluded_ids.append(row['case_id'])
    if len(excluded_ids)!=len(set(excluded_ids)) or set(selected)&set(excluded_ids):
        raise ValueError('Selected and excluded case identities must be unique and disjoint')
    if available_case_ids is not None and set(available_case_ids)!=set(selected)|set(excluded_ids):
        raise ValueError('Final selection does not reconcile the complete registered candidate inventory')
    return value


def load(root,available_case_ids=None):
    path=Path(root)/RELATIVE_PATH
    if path.is_symlink():raise ValueError('Final selection must be an ordinary source file')
    return validate_selection(json.loads(path.read_text(encoding='utf-8')),available_case_ids)
