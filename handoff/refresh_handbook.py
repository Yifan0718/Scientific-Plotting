#!/usr/bin/env python3
"""Build a local, dependency-free HTML index of editable handbook sources."""
from pathlib import Path
import argparse, html, os
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]


def render(root: Path, out: Path) -> str:
    sections = []
    for chapter in sorted((root / "Figures/handbook").glob("*.md")):
        if not chapter.is_file():
            continue
        text = chapter.read_text(encoding="utf-8")
        title = next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), chapter.stem)
        href = quote(Path(os.path.relpath(chapter, out.parent)).as_posix())
        sections.append(f'<li><a href="{href}">{html.escape(title)}</a></li>')
    if not sections:
        raise SystemExit("Figures/handbook 中没有找到 Markdown 源文件。")
    home = quote(Path(os.path.relpath(root / "START_HERE.html", out.parent)).as_posix())
    old = quote(Path(os.path.relpath(root / "Figures/HANDBOOK.html", out.parent)).as_posix())
    body = "\n".join(sections)
    return f"""<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>绘图手册 · 可编辑源</title>
<style>body{{font:16px/1.7 system-ui,sans-serif;margin:auto;max-width:850px;padding:30px 20px;color:#152435}}a{{color:#095e59}}li{{margin:.3rem 0}}h1{{line-height:1.2}}</style>
<body><nav><a href="{home}">交接首页</a> · <a href="{old}">1217 阅读版手册</a></nav>
<main><h1>绘图手册：可编辑源</h1><p>直接编辑工作副本的 Markdown 源文件，再生成这一索引。阅读版手册保留 生成时的内容，不会随工作副本自动更新。</p>
<ol>{body}</ol></main></body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="new HTML path inside the handoff tree")
    args = parser.parse_args()
    dest = args.output.resolve()
    if not dest.is_relative_to(ROOT) or dest.suffix.lower() != ".html":
        parser.error("输出须为当前包目录内的新 HTML 文件。")
    with dest.open("x", encoding="utf-8") as f:
        f.write(render(ROOT, dest))
    print(dest)


if __name__ == "__main__":
    main()
