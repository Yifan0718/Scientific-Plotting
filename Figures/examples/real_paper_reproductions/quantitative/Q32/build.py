from pathlib import Path
import sys
p=Path(__file__).resolve()
sys.path.insert(0,str(next(x for x in p.parents if (x/"render_extra.py").exists())))
from render_extra import build
build(p.parent)
