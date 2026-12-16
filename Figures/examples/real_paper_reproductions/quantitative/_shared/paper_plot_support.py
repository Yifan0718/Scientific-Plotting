"""Paper-native PGF export shared by the quantitative and image-grid examples.

Numbers and geometry are computed in Python. Labels are typeset by the same
LaTeX font stack as the manuscript; captions and prose remain hand-written TeX.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import fitz
import matplotlib as mpl
import matplotlib.pyplot as plt
from tex_metric_registry import write_metric_definitions
from tex_engine import tex_command, engine_info

FONT_SOURCE = Path(__file__).with_name("paper_fonts.tex")
TYPOGRAPHY_SOURCE = Path(__file__).with_name("figure_typography.tex")


def read_typography(source: Path = TYPOGRAPHY_SOURCE, *, content: str | None = None) -> dict:
    """Read the small literal TeX interface; do not evaluate arbitrary TeX."""
    content = re.sub(r"%[^\n]*", "", source.read_text(encoding="utf-8") if content is None else content)

    def literal(name: str) -> str:
        pattern = r"\\(?:providecommand|newcommand|renewcommand)\s*\{\\" + name + r"\}\s*\{([^{}]*)\}"
        matches = re.findall(pattern, content)
        if len(matches) != 1:
            raise ValueError(f"{source}: define {name} exactly once using a literal value.")
        return matches[0].strip()

    family = literal("FigureFontFamily")
    families = {r"\rmfamily": "serif", r"\sffamily": "sans-serif", r"\normalfont": "manuscript-default"}
    if family not in families:
        raise ValueError(f"{source}: FigureFontFamily must be literal \\rmfamily or \\sffamily.")
    sizes = {}
    for role, token in {"label": "FigureLabelPt", "small": "FigureSmallPt",
                        "panel": "FigurePanelPt", "plot": "FigurePlotBasePt",
                        "symbol": "FigureSymbolPt"}.items():
        value = literal(token)
        if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", value) or not 0 < float(value) <= 72:
            raise ValueError(f"{source}: {token} must be a literal positive size in TeX points (at most 72).")
        sizes[role] = float(value)
    return {"family": families[family], "tex_family": family, "sizes_pt": sizes}


FONT_PROFILE = "paper-serif"
TEX_ENGINE = os.environ.get("PAPER_TEX_ENGINE", "pdflatex")
EFFECTIVE_FONTS = FONT_SOURCE.read_text(encoding="utf-8")
EFFECTIVE_TYPOGRAPHY = TYPOGRAPHY_SOURCE.read_text(encoding="utf-8")
TYPOGRAPHY = read_typography(content=EFFECTIVE_TYPOGRAPHY)
PREAMBLE = EFFECTIVE_FONTS + "\n" + EFFECTIVE_TYPOGRAPHY


def select_profile(profile="paper-serif", paper_fonts=None, engine=None):
    """Select the actual preamble used by both PGF measurement and compilation."""
    global FONT_PROFILE, TEX_ENGINE, EFFECTIVE_FONTS, EFFECTIVE_TYPOGRAPHY, TYPOGRAPHY, PREAMBLE
    choices=("paper-serif", "coordinated-sans", "computer-modern", "latin-modern", "manuscript")
    if profile not in choices:
        raise ValueError("Unknown font profile: " + profile)
    if profile=="manuscript" and paper_fonts is None:
        raise ValueError("The manuscript profile requires --paper-fonts.")
    FONT_PROFILE=profile
    TEX_ENGINE=engine or os.environ.get("PAPER_TEX_ENGINE", "pdflatex")
    if profile=="computer-modern":
        EFFECTIVE_FONTS=r"\usepackage{fix-cm,amsmath,amssymb}"+"\n"
    elif profile=="latin-modern":
        EFFECTIVE_FONTS=r"\usepackage[T1]{fontenc}"+"\n"+r"\usepackage{fix-cm,lmodern,amsmath,amssymb}"+"\n"
    else:
        EFFECTIVE_FONTS=Path(paper_fonts).read_text(encoding="utf-8") if paper_fonts else FONT_SOURCE.read_text(encoding="utf-8")
    EFFECTIVE_TYPOGRAPHY=TYPOGRAPHY_SOURCE.read_text(encoding="utf-8")
    family=r"\sffamily" if profile=="coordinated-sans" else r"\normalfont" if profile=="manuscript" else r"\rmfamily"
    EFFECTIVE_TYPOGRAPHY=EFFECTIVE_TYPOGRAPHY.replace(r"{\FigureFontFamily}{\rmfamily}",r"{\FigureFontFamily}{"+family+"}")
    TYPOGRAPHY=read_typography(content=EFFECTIVE_TYPOGRAPHY)
    PREAMBLE=EFFECTIVE_FONTS+"\n"+EFFECTIVE_TYPOGRAPHY


def plot_font_pt(offset: float = 0.0) -> float:
    """A plot role's point size, preserving its offset from the shared base."""
    value = TYPOGRAPHY["sizes_pt"]["plot"] + offset
    if value <= 0:
        raise ValueError("Plot font size must remain positive.")
    return round(value, 4)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def escape(text: str) -> str:
    """Escape plain scientific labels; mathematical expressions are written explicitly."""
    chars = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
             "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
             "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(chars.get(c, c) for c in text)


def configure(preamble: str | None = None, font_pt: float | None = None) -> None:
    global TEX_ENGINE
    if preamble is None:
        preamble=PREAMBLE
    if not shutil.which(TEX_ENGINE):
        raise RuntimeError("The selected TeX engine is unavailable: " + TEX_ENGINE)
    TEX_ENGINE=str(Path(shutil.which(TEX_ENGINE)).absolute())
    engine_name=Path(TEX_ENGINE).stem.lower()
    if engine_name not in ("pdflatex", "xelatex", "lualatex"):
        raise ValueError("PGF supports pdflatex, xelatex or lualatex executable names.")
    executable=Path(TEX_ENGINE)
    if executable.parent!=Path("."):
        os.environ["PATH"]=str(executable.resolve().parent)+os.pathsep+os.environ.get("PATH", "")
    plt.switch_backend("pgf")
    if font_pt is None:
        font_pt = plot_font_pt()
    mpl.rcParams.update({
        "pgf.texsystem": engine_name, "pgf.rcfonts": False, "pgf.preamble": preamble,
        "font.family": TYPOGRAPHY["family"], "font.size": font_pt,
        "font.weight": "normal", "font.style": "normal", "font.variant": "normal",
        "axes.labelweight": "normal", "axes.titleweight": "normal",
        "axes.labelsize": font_pt, "axes.titlesize": font_pt,
        "xtick.labelsize": font_pt - 0.2, "ytick.labelsize": font_pt - 0.2,
        "axes.linewidth": 0.55, "text.color": "#1C3039", "axes.labelcolor": "#41535D",
        "xtick.color": "#41535D", "ytick.color": "#41535D", "axes.edgecolor": "#899AA3",
        "figure.facecolor": "white", "savefig.facecolor": "white",
        "axes.unicode_minus": False,
    })


def new_output(path: Path, protected: list[Path]) -> Path:
    path = path.expanduser().resolve()
    for p in protected:
        p = p.resolve()
        if path == p or p.is_relative_to(path):
            raise ValueError(f"Output would contain an input: {path}")
    if path.exists():
        raise FileExistsError(f"Output already exists: {path}. Choose a new directory.")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def compile_pgf(fig, directory: Path, *, preamble: str | None = None) -> dict:
    """Export native PGF and compile the actual standalone LaTeX figure.

    PGF image operands use PaperPlotAssetPath. A manuscript defines that path
    locally before inputting figure.pgf, so projects remain relocatable.
    """
    measured_preamble = mpl.rcParams["pgf.preamble"]
    if preamble is None:
        preamble = measured_preamble
    if preamble != measured_preamble:
        raise ValueError("PGF measurement and final compilation must use the same preamble. Call configure() first.")
    directory.mkdir(parents=True, exist_ok=False)
    pgf = directory / "figure.pgf"
    fig.savefig(pgf)
    text = pgf.read_text(encoding="utf-8")
    text = re.sub(r"\{(figure-img\d+\.png)\}", r"{\\PaperPlotAssetPath/\1}", text)
    # PGF emits bold only for focus labels. Reset the inherited manuscript state
    # inside its existing group so regular labels stay regular even in bold text.
    text = text.replace("\\begingroup%", "\\begingroup%\n\\mdseries\\upshape%", 1)
    # Keep even the fallback path within PGF's own scope; importing a plot must
    # not select the asset root for a later, unrelated figure.
    text = text.replace("\\begingroup%", "\\begingroup%\n" +
                        r"\providecommand{\PaperPlotAssetPath}{.}%", 1)
    pgf.write_text(text, encoding="utf-8")
    standalone = (r"\documentclass[border=0pt]{standalone}" + "\n" + preamble +
                  r"\usepackage{pgf}" + "\n" + r"\begin{document}%" + "\n" +
                  r"\input{figure.pgf}%" + "\n" + r"\end{document}" + "\n")
    (directory / "figure.tex").write_text(standalone, encoding="utf-8")
    (directory / "paper_fonts.tex").write_text(EFFECTIVE_FONTS, encoding="utf-8")
    (directory / "figure_typography.tex").write_text(EFFECTIVE_TYPOGRAPHY, encoding="utf-8")
    env = os.environ.copy()
    env.setdefault("SOURCE_DATE_EPOCH", "1796688000")
    env.setdefault("FORCE_SOURCE_DATE", "1")
    command=tex_command(TEX_ENGINE,"figure.tex")
    result = subprocess.run(command, cwd=directory, env=env,
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    (directory / "compile.stdout.txt").write_text(result.stdout, encoding="utf-8")
    (directory / "compile.stderr.txt").write_text(result.stderr, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"LaTeX compilation failed in {directory}:\n{result.stdout[-4000:]}")
    log = (directory / "figure.log").read_text(encoding="utf-8", errors="replace")
    if "Missing character:" in log or "Overfull \\hbox" in log or "Overfull \\vbox" in log or "LaTeX Font Warning:" in log:
        raise RuntimeError(f"LaTeX figure contains missing glyphs or overfull boxes: {directory}")
    doc = fitz.open(directory / "figure.pdf")
    if len(doc) != 1:
        raise RuntimeError("A figure must compile to one page.")
    page = doc[0]
    size_mm = [page.rect.width * 25.4 / 72, page.rect.height * 25.4 / 72]
    expected_mm = [float(v) * 25.4 for v in fig.get_size_inches()]
    if max(abs(a-b) for a,b in zip(size_mm,expected_mm)) > 0.03:
        raise RuntimeError(f"Physical figure size changed: {expected_mm} -> {size_mm}")
    for dpi in (96, 300):
        page.get_pixmap(dpi=dpi, alpha=False).save(directory / f"figure_{dpi}dpi.png")
    page.get_pixmap(dpi=96, colorspace=fitz.csGRAY, alpha=False).save(directory / "figure_96dpi_gray.png")
    spans = [s for block in page.get_text("dict")["blocks"] if "lines" in block
             for line in block["lines"] for s in line["spans"] if s["text"].strip()]
    bounds = []
    for span in spans:
        if not (page.rect + (-0.2,-0.2,0.2,0.2)).contains(fitz.Rect(span["bbox"])):
            bounds.append({"text": span["text"], "bbox": span["bbox"]})
    if bounds:
        raise RuntimeError(f"Text outside compiled figure: {bounds}")
    record = {"status": "build_success_candidate", "font_profile": FONT_PROFILE, "tex_engine": TEX_ENGINE, "engine_info": engine_info(TEX_ENGINE), "tex_command": command, "physical_size_mm": size_mm, "expected_size_mm": expected_mm,
              "labels_typeset_by": engine_info(TEX_ENGINE)["version"], "font_stack": "Defined by shared paper_fonts.tex; actual PDF fonts recorded below",
              "font_source": "paper_fonts.tex", "font_source_sha256": hashlib.sha256(EFFECTIVE_FONTS.encode("utf-8")).hexdigest(),
              "typography_source": "figure_typography.tex", "typography_source_sha256": hashlib.sha256(EFFECTIVE_TYPOGRAPHY.encode("utf-8")).hexdigest(),
              "typography": TYPOGRAPHY,
              "measurement_preamble_sha256": hashlib.sha256(preamble.encode("utf-8")).hexdigest(),
              "text_spans": len(spans), "font_sizes_pt": sorted(set(round(s["size"],3) for s in spans)),
              "font_names": sorted(set(s["font"] for s in spans)),
              "missing_glyphs": False, "overfull_boxes": False, "text_outside_figure": bounds,
              "pdf_sha256": sha256(directory / "figure.pdf"), "pgf_sha256": sha256(pgf)}
    doc.close()
    plt.close(fig)
    (directory / "build.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    for suffix in ("aux", "out"):
        (directory / f"figure.{suffix}").unlink(missing_ok=True)
    return record


def write_metrics(path: Path, values: dict[str, str]) -> None:
    """Emit numeric macros only. Scientific narrative is maintained in .tex sources."""
    write_metric_definitions(path, values)


def json_dump(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
