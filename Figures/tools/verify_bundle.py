#!/usr/bin/env python3
"""Check or create a SHA-256 inventory. This does not certify scientific quality."""
from pathlib import Path, PurePosixPath, PureWindowsPath
import argparse
import hashlib
import json
import sys

NAME = "sha256_manifest.json"

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()

def members(root):
    return sorted(p for p in root.rglob("*")
                  if p.is_file() and p.relative_to(root) != Path(NAME)
                  and "__pycache__" not in p.parts and p.suffix != ".pyc")

def safe_path(root, rel):
    if not isinstance(rel, str) or not rel or "\\" in rel:
        raise ValueError("Manifest paths must use relative POSIX spelling: " + str(rel))
    lexical = PurePosixPath(rel)
    windows = PureWindowsPath(rel)
    if lexical.is_absolute() or windows.drive or windows.root or lexical.as_posix() != rel:
        raise ValueError("Unsafe or noncanonical path: " + rel)
    p = root.joinpath(*lexical.parts)
    if ".." in lexical.parts or p.is_symlink():
        raise ValueError("Unsafe or symbolic path: " + str(rel))
    if not p.resolve().is_relative_to(root.resolve()):
        raise ValueError("Path outside root: " + str(rel))
    return p

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path, nargs="?", default=Path("."))
    ap.add_argument("--write-manifest", action="store_true")
    a = ap.parse_args()
    root = a.root.resolve()
    if not root.is_dir():
        ap.error("root must be an existing directory")
    for p in root.rglob("*"):
        if p.is_symlink():
            raise ValueError("Symbolic links are not permitted: " + str(p))
    if a.write_manifest:
        entries = [{"path": p.relative_to(root).as_posix(), "bytes": p.stat().st_size,
                    "sha256": digest(p)} for p in members(root)]
        (root / NAME).write_text(json.dumps({"schema_version": 1, "files": entries},
                                          ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
        print(json.dumps({"status": "MANIFEST_WRITTEN", "files": len(entries),
                          "manifest": str(root / NAME)}, ensure_ascii=False))
        return 0
    manifest = json.loads((root / NAME).read_text(encoding="utf-8"))
    errors, expected = [], set()
    for item in manifest.get("files", []):
        rel = item.get("path", "")
        if not rel or rel in expected:
            errors.append("Empty or duplicate manifest path: " + rel)
            continue
        expected.add(rel)
        try:
            p = safe_path(root, rel)
            if not p.is_file():
                errors.append("Missing: " + rel)
            elif p.stat().st_size != item.get("bytes") or digest(p) != item.get("sha256"):
                errors.append("Size/hash mismatch: " + rel)
        except ValueError as e:
            errors.append(str(e))
    actual = {p.relative_to(root).as_posix() for p in members(root)}
    errors.extend("Unlisted: " + x for x in sorted(actual - expected))
    if not expected:
        errors.append("Manifest is empty")
    print(json.dumps({"status": "PASS" if not errors else "FAIL",
                      "files_checked": len(expected), "errors": errors},
                     ensure_ascii=False, indent=2))
    return 0 if not errors else 2

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(json.dumps({"status": "FAIL", "error": str(e)}, ensure_ascii=False))
        sys.exit(2)

