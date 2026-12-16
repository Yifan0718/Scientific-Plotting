"""Export an SVG through Inkscape, keeping text in a companion TeX layer.

The input SVG may use clipPath, masks and gradients. Inkscape evaluates those
features; the paper typesets text and formulas from the emitted PDF+LaTeX file.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import mimetypes
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import fitz
from PIL import Image


SVG = 'http://www.w3.org/2000/svg'
XLINK = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', XLINK)


def render_effect_layers(source: Path, stage: Path, exe: str, dpi: int, explicit: list[str]) -> tuple[Path, list[dict]]:
    """Flatten only pure-art top-level effect layers at an actual chosen DPI.

    Inkscape 1.4 can emit 72-dpi PDF soft masks despite --export-dpi=600.
    Explicit PNG layers avoid relying on that flag for PDF mask resolution.
    Full-page transparent images retain exact placement and z-order. TeX text
    stays outside these layers. Source SVG is never changed.
    """
    tree = ET.parse(source)
    root = tree.getroot()
    viewbox = [float(x) for x in root.get('viewBox', '').replace(',', ' ').split()]
    if len(viewbox) != 4:
        raise ValueError('SVG needs an explicit four-number viewBox for reproducible PDF+TeX placement')
    # Embed linked image assets so the normalized editing intermediate is portable.
    for node in root.iter():
        if node.tag == f'{{{SVG}}}image':
            for key in ('href', f'{{{XLINK}}}href'):
                href = node.get(key)
                if href and not href.startswith(('data:', '#')):
                    if re.match(r'^[A-Za-z][A-Za-z0-9+.-]*://', href):
                        raise ValueError('Use local or embedded image assets before export: ' + href)
                    asset = (source.parent / href).resolve(strict=True)
                    mime = mimetypes.guess_type(asset.name)[0] or 'application/octet-stream'
                    node.set(key, 'data:' + mime + ';base64,' + base64.b64encode(asset.read_bytes()).decode('ascii'))
    layers = []
    for index, child in enumerate(root):
        if child.tag.rsplit('}', 1)[-1] in ('defs', 'metadata', 'namedview', 'style', 'title', 'desc'):
            continue
        effects = [n for n in child.iter() if
                   any(n.get(k, 'none') != 'none' for k in ('mask', 'filter')) or
                   re.search(r'(?:mask|filter)\s*:\s*url\(', n.get('style', ''))]
        requested = child.get('id') in explicit
        if not effects and not requested:
            continue
        if any(n.tag.rsplit('}', 1)[-1] in ('text', 'flowRoot') for n in child.iter()):
            raise ValueError('Keep TeX labels outside the effect layer before export: ' + str(child.get('id', index)))
        layer_id = child.get('id', 'paper_effect_layer_' + str(index))
        child.set('id', layer_id)
        layers.append((index, child, layer_id))
    missing = set(explicit) - {x[2] for x in layers}
    if missing:
        raise ValueError('Explicit effect ids must identify top-level SVG layers: ' + ', '.join(sorted(missing)))
    intermediate = stage / 'effect_source.svg'
    tree.write(intermediate, encoding='utf-8', xml_declaration=True)
    records = []
    for ordinal, (index, child, layer_id) in enumerate(layers):
        png = stage / ('effect_' + str(ordinal+1) + '.png')
        argv = [exe, str(intermediate), '--export-area-page', '--export-id=' + layer_id,
                '--export-id-only', '--export-type=png', '--export-dpi=' + str(dpi),
                '--export-filename=' + str(png)]
        proc = subprocess.run(argv, cwd=source.parent, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=180)
        if proc.returncode or not png.exists():
            raise RuntimeError('Effect layer render failed: ' + proc.stderr[-1500:])
        with Image.open(png) as image:
            width, height = image.size
            if image.mode != 'RGBA':
                raise RuntimeError('Effect layer must retain transparency: ' + layer_id)
        x, y, w, h = viewbox
        image_node = ET.Element(f'{{{SVG}}}image', {
            'x': str(x), 'y': str(y), 'width': str(w), 'height': str(h),
            'id': layer_id, 'preserveAspectRatio': 'none',
            f'{{{XLINK}}}href': 'data:image/png;base64,' + base64.b64encode(png.read_bytes()).decode('ascii')})
        root.remove(child)
        root.insert(index, image_node)
        records.append({'layer_id': layer_id, 'command': argv, 'pixel_dimensions': [width, height],
                        'requested_dpi': dpi, 'png_sha256': hashlib.sha256(png.read_bytes()).hexdigest()})
    normalized = stage / 'normalized.svg'
    tree.write(normalized, encoding='utf-8', xml_declaration=True)
    intermediate.unlink()
    return normalized, records


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path)
    p.add_argument('--output', type=Path, required=True, help='New output directory')
    p.add_argument('--inkscape', default='inkscape', help='Executable name or full path')
    p.add_argument('--raster-dpi', type=int, default=600, help='Resolution for renderer-rasterized effects; vectors stay vectors')
    p.add_argument('--rasterize-layer-ids', default='', help='Additional top-level pure-art layer ids, comma separated')
    args = p.parse_args()
    source = args.source.resolve(strict=True)
    output = args.output.resolve()
    if source.suffix.lower() != '.svg':
        p.error('source must be an SVG file')
    if args.raster_dpi < 300:
        p.error('Publication exports require raster-dpi >= 300')
    if output.exists():
        p.error('output already exists; choose a new directory')
    exe = shutil.which(args.inkscape)
    if not exe:
        p.error('Inkscape was not found; pass --inkscape with its executable path')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='svg_tex_', dir=output.parent) as stage_dir:
        stage = Path(stage_dir)
        normalized, effect_layers = render_effect_layers(source, stage, exe, args.raster_dpi,
                                                         [s for s in args.rasterize_layer_ids.split(',') if s])
        pdf = stage / 'artwork.pdf'
        argv = [exe, str(normalized), '--export-area-page', '--export-type=pdf',
                '--export-latex', '--export-dpi=' + str(args.raster_dpi), '--export-filename=' + str(pdf)]
        proc = subprocess.run(argv, cwd=source.parent, text=True, encoding='utf-8',
                              errors='replace', capture_output=True, timeout=180)
        (stage / 'inkscape.stdout.txt').write_text(proc.stdout, encoding='utf-8')
        (stage / 'inkscape.stderr.txt').write_text(proc.stderr, encoding='utf-8')
        if proc.returncode or not pdf.is_file() or not pdf.with_suffix('.pdf_tex').is_file():
            raise RuntimeError('Inkscape PDF+LaTeX export failed: ' + proc.stderr[-2000:])
        doc = fitz.open(pdf)
        embedded_images = []
        for xref in range(1, doc.xref_length()):
            if doc.xref_get_key(xref, 'Subtype')[1] == '/Image':
                embedded_images.append({'xref': xref,
                                        'width': int(doc.xref_get_key(xref, 'Width')[1]),
                                        'height': int(doc.xref_get_key(xref, 'Height')[1])})
        doc.close()
        for layer in effect_layers:
            if not any([im['width'], im['height']] == layer['pixel_dimensions'] for im in embedded_images):
                raise RuntimeError('PDF did not preserve the rendered effect layer resolution: ' + layer['layer_id'])
        # Record provenance automatically; no hand-maintained companion table.
        record = {'source': str(source), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                  'command': argv, 'status': 'PASS', 'renderer': subprocess.run([exe, '--version'],
                  capture_output=True, text=True, encoding='utf-8').stdout.strip(),
                  'products': ['artwork.pdf', 'artwork.pdf_tex', 'normalized.svg'],
                  'raster_effects_dpi': args.raster_dpi,
                  'effect_layers': effect_layers, 'embedded_images': embedded_images,
                  'visual_review_status': 'REQUIRES_ACTUAL_VIEW',
                  'use': r'\import{converted_asset/}{artwork.pdf_tex}'}
        (stage / 'export.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        shutil.copytree(stage, output)
    print(json.dumps({'status': 'PASS', 'output': str(output)}, ensure_ascii=False))


if __name__ == '__main__':
    main()

