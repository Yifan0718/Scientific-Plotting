from pathlib import Path
import sys
# Optional --tex-env is consumed by render.py before PGF/LaTeX initialization.
sys.path.insert(0,str(next(p for p in Path(__file__).resolve().parents if (p/"render.py").exists())))
from render import build
build(Path(__file__).resolve().parent)
