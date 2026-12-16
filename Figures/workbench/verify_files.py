"""Check every distributed file against the delivery manifest."""
from pathlib import Path
import json,hashlib,sys
base=Path(__file__).resolve().parents[1]
files=json.loads((base/'release_manifest.json').read_text(encoding='utf-8'))['files'];errors=[]
for rel,expected in files.items():
 p=base/rel
 if not p.resolve().is_relative_to(base) or not p.is_file() or p.stat().st_size!=expected['bytes']:errors.append(rel);continue
 with p.open('rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=expected['sha256']:errors.append(rel)
print(json.dumps(dict(checked=len(files),changed_or_missing=errors),indent=2,ensure_ascii=False))
sys.exit(int(bool(errors)))
